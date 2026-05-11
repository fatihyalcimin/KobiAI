import re
import unicodedata
from datetime import date
from typing import Any

from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session, joinedload

from .models import (
    Customer,
    Inventory,
    Order,
    ProcurementRecommendation,
    Product,
    Shipment,
    Supplier,
)


NO_DATA_MESSAGE = "Bu bilgi mevcut demo verilerinde bulunamadı."


def normalize_text(value: str) -> str:
    translation = str.maketrans(
        {
            "ı": "i",
            "İ": "i",
            "ğ": "g",
            "Ğ": "g",
            "ü": "u",
            "Ü": "u",
            "ş": "s",
            "Ş": "s",
            "ö": "o",
            "Ö": "o",
            "ç": "c",
            "Ç": "c",
        }
    )
    normalized = value.translate(translation).casefold()
    normalized = unicodedata.normalize("NFKD", normalized)
    return "".join(char for char in normalized if not unicodedata.combining(char))


def serialize_date(value: Any) -> Any:
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return value


def customer_to_dict(customer: Customer | None) -> dict[str, Any] | None:
    if customer is None:
        return None
    return {
        "customer_id": customer.customer_id,
        "full_name": customer.full_name,
        "email": customer.email,
        "phone": customer.phone,
        "city": customer.city,
        "segment": customer.segment,
        "created_at": serialize_date(customer.created_at),
    }


def supplier_to_dict(supplier: Supplier | None) -> dict[str, Any] | None:
    if supplier is None:
        return None
    return {
        "supplier_id": supplier.supplier_id,
        "name": supplier.name,
        "contact_person": supplier.contact_person,
        "contact_email": supplier.contact_email,
        "phone": supplier.phone,
        "city": supplier.city,
        "product_group": supplier.product_group,
        "average_lead_time_days": supplier.average_lead_time_days,
        "minimum_order_quantity": supplier.minimum_order_quantity,
    }


def product_to_dict(product: Product | None) -> dict[str, Any] | None:
    if product is None:
        return None
    return {
        "product_id": product.product_id,
        "supplier_id": product.supplier_id,
        "name": product.name,
        "category": product.category,
        "sku": product.sku,
        "unit": product.unit,
        "price_try": product.price_try,
        "active": product.active,
    }


def inventory_to_dict(inventory: Inventory | None) -> dict[str, Any] | None:
    if inventory is None:
        return None
    product = inventory.product
    is_critical = inventory.stock_quantity <= inventory.critical_threshold
    return {
        "inventory_id": inventory.inventory_id,
        "product": product_to_dict(product),
        "stock_quantity": inventory.stock_quantity,
        "critical_threshold": inventory.critical_threshold,
        "reorder_quantity": inventory.reorder_quantity,
        "warehouse_location": inventory.warehouse_location,
        "updated_at": serialize_date(inventory.updated_at),
        "is_critical": is_critical,
    }


def shipment_to_dict(shipment: Shipment | None) -> dict[str, Any] | None:
    if shipment is None:
        return None
    return {
        "shipment_id": shipment.shipment_id,
        "order_id": shipment.order_id,
        "cargo_company": shipment.cargo_company,
        "tracking_no": shipment.tracking_no,
        "shipment_status": shipment.shipment_status,
        "estimated_delivery_date": serialize_date(shipment.estimated_delivery_date),
        "delay_risk": shipment.delay_risk,
        "last_update": serialize_date(shipment.last_update),
        "delivery_city": shipment.delivery_city,
    }


def recommendation_to_dict(
    recommendation: ProcurementRecommendation | None,
) -> dict[str, Any] | None:
    if recommendation is None:
        return None
    return {
        "recommendation_id": recommendation.recommendation_id,
        "product": product_to_dict(recommendation.product),
        "supplier": supplier_to_dict(recommendation.supplier),
        "current_stock": recommendation.current_stock,
        "critical_threshold": recommendation.critical_threshold,
        "recommended_quantity": recommendation.recommended_quantity,
        "urgency": recommendation.urgency,
        "reason": recommendation.reason,
        "draft_email_subject": recommendation.draft_email_subject,
        "draft_email_body": recommendation.draft_email_body,
        "created_at": serialize_date(recommendation.created_at),
    }


def order_to_detail(order: Order | None) -> dict[str, Any] | None:
    if order is None:
        return None
    return {
        "order_id": order.order_id,
        "customer": customer_to_dict(order.customer),
        "product": product_to_dict(order.product),
        "shipment": shipment_to_dict(order.shipment),
        "quantity": order.quantity,
        "order_status": order.order_status,
        "payment_status": order.payment_status,
        "order_date": serialize_date(order.order_date),
        "channel": order.channel,
        "total_amount_try": order.total_amount_try,
    }


def extract_order_id(db: Session, message: str) -> int | None:
    for match in re.findall(r"\b\d{2,6}\b", message):
        order_id = int(match)
        exists = db.scalar(select(Order.order_id).where(Order.order_id == order_id))
        if exists:
            return order_id
    return None


def get_order_detail(db: Session, order_id: int) -> dict[str, Any] | None:
    order = db.scalar(
        select(Order)
        .options(
            joinedload(Order.customer),
            joinedload(Order.product),
            joinedload(Order.shipment),
        )
        .where(Order.order_id == order_id)
    )
    return order_to_detail(order)


def get_orders(db: Session) -> list[dict[str, Any]]:
    orders = db.scalars(
        select(Order)
        .options(
            joinedload(Order.customer),
            joinedload(Order.product),
            joinedload(Order.shipment),
        )
        .order_by(Order.order_date.desc())
    ).all()
    return [order_to_detail(order) for order in orders if order_to_detail(order)]


def find_customer_by_message(db: Session, message: str) -> Customer | None:
    message_normalized = normalize_text(message)
    customers = db.scalars(select(Customer)).all()

    for customer in sorted(customers, key=lambda item: len(item.full_name), reverse=True):
        customer_normalized = normalize_text(customer.full_name)
        name_words = [
            word
            for word in re.findall(r"[a-z0-9]+", customer_normalized)
            if len(word) > 1 and not word.isdigit()
        ]

        if customer_normalized in message_normalized:
            return customer
        if len(name_words) >= 2 and all(word in message_normalized for word in name_words):
            return customer
    return None


def get_orders_for_customer(db: Session, customer_id: int) -> list[dict[str, Any]]:
    orders = db.scalars(
        select(Order)
        .options(
            joinedload(Order.customer),
            joinedload(Order.product),
            joinedload(Order.shipment),
        )
        .where(Order.customer_id == customer_id)
        .order_by(Order.order_date.desc())
    ).all()
    return [order_to_detail(order) for order in orders if order_to_detail(order)]


def get_orders_for_product(db: Session, product_id: int) -> list[dict[str, Any]]:
    orders = db.scalars(
        select(Order)
        .options(
            joinedload(Order.customer),
            joinedload(Order.product),
            joinedload(Order.shipment),
        )
        .where(Order.product_id == product_id)
        .order_by(Order.order_date.desc())
    ).all()
    return [order_to_detail(order) for order in orders if order_to_detail(order)]


def get_orders_by_status(db: Session, status: str) -> list[dict[str, Any]]:
    orders = db.scalars(
        select(Order)
        .options(
            joinedload(Order.customer),
            joinedload(Order.product),
            joinedload(Order.shipment),
        )
        .where(func.lower(Order.order_status).like(f"%{status.lower()}%"))
        .order_by(Order.order_date.desc())
    ).all()
    return [order_to_detail(order) for order in orders if order_to_detail(order)]


def find_product_by_message(db: Session, message: str) -> Product | None:
    message_normalized = normalize_text(message)
    products = db.scalars(select(Product).options(joinedload(Product.supplier))).all()

    for product in sorted(products, key=lambda item: len(item.name), reverse=True):
        product_normalized = normalize_text(product.name)
        significant_words = [
            word
            for word in re.findall(r"[a-z0-9]+", product_normalized)
            if len(word) > 1 and not word.isdigit()
        ]

        if product_normalized in message_normalized:
            return product
        if len(significant_words) >= 2 and all(word in message_normalized for word in significant_words[:2]):
            return product
    return None


def find_supplier_by_message(db: Session, message: str) -> Supplier | None:
    message_normalized = normalize_text(message)
    suppliers = db.scalars(select(Supplier)).all()

    for supplier in sorted(suppliers, key=lambda item: len(item.name), reverse=True):
        supplier_normalized = normalize_text(supplier.name)
        group_normalized = normalize_text(supplier.product_group)
        supplier_words = [
            word
            for word in re.findall(r"[a-z0-9]+", supplier_normalized)
            if len(word) > 2 and not word.isdigit()
        ]

        if supplier_normalized in message_normalized or group_normalized in message_normalized:
            return supplier
        if len(supplier_words) >= 2 and all(word in message_normalized for word in supplier_words[:2]):
            return supplier
    return None


def find_shipment_by_tracking(db: Session, message: str) -> Shipment | None:
    compact_message = re.sub(r"[^a-z0-9]", "", normalize_text(message))
    shipments = db.scalars(
        select(Shipment)
        .options(
            joinedload(Shipment.order).joinedload(Order.customer),
            joinedload(Shipment.order).joinedload(Order.product),
        )
    ).all()

    for shipment in shipments:
        compact_tracking = re.sub(r"[^a-z0-9]", "", normalize_text(shipment.tracking_no))
        if compact_tracking and compact_tracking in compact_message:
            return shipment
    return None


def find_cargo_company_in_message(db: Session, message: str) -> str | None:
    message_normalized = normalize_text(message)
    cargo_companies = db.scalars(select(Shipment.cargo_company).distinct()).all()
    for company in sorted(cargo_companies, key=len, reverse=True):
        if normalize_text(company) in message_normalized:
            return company
    return None


def detect_order_status(message: str) -> str | None:
    normalized = normalize_text(message)
    status_map = {
        "teslim edildi": ["teslim edildi", "teslim olan", "teslim edilen"],
        "kargoda": ["kargoda"],
        "hazırlanıyor": ["hazirlaniyor", "hazirlanan", "hazirlik"],
        "iptal edildi": ["iptal"],
    }
    for status, aliases in status_map.items():
        if any(alias in normalized for alias in aliases):
            return status
    return None


def get_inventory_for_product(db: Session, product_id: int) -> dict[str, Any] | None:
    inventory = db.scalar(
        select(Inventory)
        .options(joinedload(Inventory.product))
        .where(Inventory.product_id == product_id)
    )
    return inventory_to_dict(inventory)


def get_inventory(db: Session) -> list[dict[str, Any]]:
    items = db.scalars(select(Inventory).options(joinedload(Inventory.product))).all()
    serialized = [inventory_to_dict(item) for item in items if inventory_to_dict(item)]
    return sorted(
        serialized,
        key=lambda item: (not item["is_critical"], item["product"]["name"]),
    )


def get_critical_inventory(db: Session) -> list[dict[str, Any]]:
    items = db.scalars(
        select(Inventory)
        .options(joinedload(Inventory.product))
        .where(Inventory.stock_quantity <= Inventory.critical_threshold)
        .order_by(Inventory.stock_quantity.asc())
    ).all()
    return [inventory_to_dict(item) for item in items if inventory_to_dict(item)]


def get_delayed_shipments(db: Session) -> list[dict[str, Any]]:
    shipments = db.scalars(
        select(Shipment)
        .options(
            joinedload(Shipment.order).joinedload(Order.customer),
            joinedload(Shipment.order).joinedload(Order.product),
        )
        .where(Shipment.delay_risk.is_(True))
        .order_by(Shipment.estimated_delivery_date.asc())
    ).all()

    return [
        {
            **shipment_to_dict(shipment),
            "order": order_to_detail(shipment.order),
        }
        for shipment in shipments
    ]


def get_shipments(db: Session) -> list[dict[str, Any]]:
    shipments = db.scalars(
        select(Shipment)
        .options(
            joinedload(Shipment.order).joinedload(Order.customer),
            joinedload(Shipment.order).joinedload(Order.product),
        )
        .order_by(Shipment.last_update.desc())
    ).all()

    serialized = [
        {
            **shipment_to_dict(shipment),
            "order": order_to_detail(shipment.order),
        }
        for shipment in shipments
    ]
    return sorted(serialized, key=lambda item: (not item["delay_risk"], item["order_id"]))


def get_procurement_recommendations(db: Session) -> list[dict[str, Any]]:
    recommendations = db.scalars(
        select(ProcurementRecommendation)
        .options(
            joinedload(ProcurementRecommendation.product),
            joinedload(ProcurementRecommendation.supplier),
        )
        .order_by(ProcurementRecommendation.urgency.desc(), ProcurementRecommendation.current_stock.asc())
    ).all()
    return [
        recommendation_to_dict(recommendation)
        for recommendation in recommendations
        if recommendation_to_dict(recommendation)
    ]


def get_procurement_for_product(
    db: Session,
    product_id: int,
) -> dict[str, Any] | None:
    recommendation = db.scalar(
        select(ProcurementRecommendation)
        .options(
            joinedload(ProcurementRecommendation.product),
            joinedload(ProcurementRecommendation.supplier),
        )
        .where(ProcurementRecommendation.product_id == product_id)
    )
    return recommendation_to_dict(recommendation)


def get_recommendations_for_supplier(db: Session, supplier_id: int) -> list[dict[str, Any]]:
    recommendations = db.scalars(
        select(ProcurementRecommendation)
        .options(
            joinedload(ProcurementRecommendation.product),
            joinedload(ProcurementRecommendation.supplier),
        )
        .where(ProcurementRecommendation.supplier_id == supplier_id)
        .order_by(ProcurementRecommendation.current_stock.asc())
    ).all()
    return [
        recommendation_to_dict(recommendation)
        for recommendation in recommendations
        if recommendation_to_dict(recommendation)
    ]


def get_supplier_context(db: Session, supplier_id: int) -> dict[str, Any] | None:
    supplier = (
        db.execute(
            select(Supplier)
            .options(joinedload(Supplier.products))
            .where(Supplier.supplier_id == supplier_id)
        )
        .unique()
        .scalar_one_or_none()
    )
    if supplier is None:
        return None

    return {
        "supplier": supplier_to_dict(supplier),
        "products": [product_to_dict(product) for product in supplier.products],
        "procurement_recommendations": get_recommendations_for_supplier(db, supplier_id),
    }


def get_product_context(db: Session, product_id: int) -> dict[str, Any] | None:
    product = db.scalar(
        select(Product)
        .options(
            joinedload(Product.supplier),
            joinedload(Product.inventory),
        )
        .where(Product.product_id == product_id)
    )
    if product is None:
        return None

    return {
        "product": product_to_dict(product),
        "supplier": supplier_to_dict(product.supplier),
        "inventory": inventory_to_dict(product.inventory),
        "procurement_recommendation": get_procurement_for_product(db, product_id),
        "recent_orders": get_orders_for_product(db, product_id)[:5],
    }


def get_shipments_by_cargo_company(db: Session, cargo_company: str) -> list[dict[str, Any]]:
    shipments = db.scalars(
        select(Shipment)
        .options(
            joinedload(Shipment.order).joinedload(Order.customer),
            joinedload(Shipment.order).joinedload(Order.product),
        )
        .where(Shipment.cargo_company == cargo_company)
        .order_by(Shipment.last_update.desc())
    ).all()
    return [
        {
            **shipment_to_dict(shipment),
            "order": order_to_detail(shipment.order),
        }
        for shipment in shipments
    ]


def get_suppliers(db: Session) -> list[dict[str, Any]]:
    suppliers = (
        db.execute(
            select(Supplier)
            .options(
                joinedload(Supplier.products),
                joinedload(Supplier.procurement_recommendations),
            )
            .order_by(Supplier.name.asc())
        )
        .unique()
        .scalars()
        .all()
    )

    return [
        {
            **supplier_to_dict(supplier),
            "product_count": len(supplier.products),
            "recommendation_count": len(supplier.procurement_recommendations),
        }
        for supplier in suppliers
    ]


def get_customers(db: Session) -> list[dict[str, Any]]:
    customers = db.scalars(select(Customer).order_by(Customer.full_name.asc())).all()
    return [customer_to_dict(customer) for customer in customers if customer_to_dict(customer)]


def get_products(db: Session) -> list[dict[str, Any]]:
    products = db.scalars(select(Product).order_by(Product.name.asc())).all()
    return [product_to_dict(product) for product in products if product_to_dict(product)]


def get_dashboard_summary(db: Session) -> dict[str, Any]:
    today = date.today()
    total_orders = db.scalar(select(func.count()).select_from(Order)) or 0
    today_orders = (
        db.scalar(select(func.count()).select_from(Order).where(func.date(Order.order_date) == today.isoformat()))
        or 0
    )
    delayed_shipments = (
        db.scalar(select(func.count()).select_from(Shipment).where(Shipment.delay_risk.is_(True)))
        or 0
    )
    critical_inventory = (
        db.scalar(
            select(func.count())
            .select_from(Inventory)
            .where(Inventory.stock_quantity <= Inventory.critical_threshold)
        )
        or 0
    )

    top_rows = db.execute(
        select(
            Product.product_id,
            Product.name,
            func.sum(Order.quantity).label("ordered_quantity"),
            func.count(Order.order_id).label("order_count"),
        )
        .join(Order, Order.product_id == Product.product_id)
        .group_by(Product.product_id, Product.name)
        .order_by(desc("ordered_quantity"))
        .limit(5)
    ).all()

    return {
        "total_orders": total_orders,
        "today_orders": today_orders,
        "delayed_shipments": delayed_shipments,
        "critical_inventory": critical_inventory,
        "procurement_recommendations": get_procurement_recommendations(db),
        "top_ordered_products": [
            {
                "product_id": row.product_id,
                "name": row.name,
                "ordered_quantity": int(row.ordered_quantity or 0),
                "order_count": int(row.order_count or 0),
            }
            for row in top_rows
        ],
    }


def classify_intent(db: Session, message: str) -> str:
    normalized = normalize_text(message)
    order_id = extract_order_id(db, message)
    customer = find_customer_by_message(db, message)
    product = find_product_by_message(db, message)
    supplier = find_supplier_by_message(db, message)
    tracking = find_shipment_by_tracking(db, message)
    order_status = detect_order_status(message)
    has_stock_word = any(word in normalized for word in ["stok", "stogu", "envanter"])
    has_order_context = any(
        word in normalized
        for word in ["siparis", "kargo", "teslim", "durum", "urun", "urunu", "musteri"]
    )

    if any(word in normalized for word in ["operasyon", "ozet", "yonetici", "dashboard", "panel"]):
        return "yönetici operasyon özeti"
    if (
        any(word in normalized for word in ["tedarikci", "tedarikciler"])
        and not any(word in normalized for word in ["oneri", "onerisi", "mail", "eposta", "taslak"])
    ):
        return "tedarikçi sorgulama"
    if any(word in normalized for word in ["tedarik", "satinalma", "satin alma", "oneri", "onerisi", "mail", "eposta", "taslak"]):
        return "tedarik önerisi"
    if "kritik" in normalized and has_stock_word:
        return "kritik stok sorgulama"
    if order_status and "siparis" in normalized:
        return "sipariş sorgulama"
    if tracking is not None or "gecikme" in normalized or "kargo" in normalized or "teslimat" in normalized or "teslim" in normalized or "dagitim" in normalized:
        return "kargo sorgulama"
    if has_stock_word:
        return "stok sorgulama"
    if customer is not None and has_order_context:
        return "sipariş sorgulama"
    if customer is not None:
        return "müşteri sorgulama"
    if supplier is not None or "tedarikci" in normalized or "tedarikciler" in normalized:
        return "tedarikçi sorgulama"
    if product is not None or any(word in normalized for word in ["fiyat", "urunler", "urun bilgisi"]):
        return "ürün sorgulama"
    if "musteri" in normalized or "musteriler" in normalized:
        return "müşteri sorgulama"
    if "siparis" in normalized or order_id is not None:
        return "sipariş sorgulama"
    return "genel yardım"


def fallback_answer(
    message: str,
    intent: str,
    related_data: dict[str, Any],
    suggested_action: str | None,
) -> str:
    if not related_data:
        return NO_DATA_MESSAGE

    normalized = normalize_text(message)

    if intent in {"sipariş sorgulama", "kargo sorgulama"} and related_data.get("order"):
        order = related_data["order"]
        shipment = order.get("shipment")
        product_name = order.get("product", {}).get("name")
        if shipment:
            risk_text = "gecikme riski var" if shipment["delay_risk"] else "gecikme riski yok"
            return (
                f"{order['order_id']} numaralı sipariş {order['order_status']} durumunda. "
                f"Ürün: {product_name}. Kargo: {shipment['cargo_company']} - "
                f"{shipment['shipment_status']}. {risk_text.capitalize()}."
            )
        return (
            f"{order['order_id']} numaralı sipariş {order['order_status']} durumunda. "
            "Bu sipariş için kargo kaydı demo verilerinde bulunamadı."
        )

    if intent in {"sipariş sorgulama", "kargo sorgulama"} and related_data.get("customer_orders"):
        customer = related_data["customer"]
        orders = related_data["customer_orders"]
        if not orders:
            return f"{customer['full_name']} adına demo verilerinde sipariş bulunamadı."

        delivered_orders = [
            order
            for order in orders
            if "teslim edildi" in normalize_text(order["order_status"])
            or (
                order.get("shipment")
                and "teslim edildi" in normalize_text(order["shipment"]["shipment_status"])
            )
        ]

        if "teslim" in normalized:
            if delivered_orders:
                delivered_text = ", ".join(
                    f"#{order['order_id']} {order['product']['name']}" for order in delivered_orders
                )
                open_orders = [order for order in orders if order not in delivered_orders]
                if open_orders:
                    open_text = "; ".join(
                        f"#{order['order_id']} {order['product']['name']} {order['order_status']}"
                        for order in open_orders
                    )
                    return (
                        f"{customer['full_name']} için teslim edilen sipariş: {delivered_text}. "
                        f"Diğer siparişler: {open_text}."
                    )
                return f"{customer['full_name']} için teslim edilen sipariş: {delivered_text}."
            return f"{customer['full_name']} adına teslim edilmiş sipariş demo verilerinde bulunamadı."

        order_text = "; ".join(
            f"#{order['order_id']} {order['product']['name']} - {order['order_status']}"
            for order in orders[:5]
        )
        return f"{customer['full_name']} adına bulunan siparişler: {order_text}."

    if intent == "kargo sorgulama" and "delayed_shipments" in related_data:
        shipments = related_data["delayed_shipments"]
        if not shipments:
            return "Demo verilerinde gecikme riski olan kargo bulunmuyor."
        order_ids = ", ".join(str(item["order_id"]) for item in shipments)
        return f"Gecikme riski olan kargolar: {order_ids}. Detayları operasyon panelinden takip edebilirsiniz."

    if intent == "kargo sorgulama" and related_data.get("shipment"):
        shipment = related_data["shipment"]
        order = shipment.get("order")
        risk_text = "gecikme riski var" if shipment["delay_risk"] else "gecikme riski yok"
        product_text = f" Ürün: {order['product']['name']}." if order else ""
        return (
            f"{shipment['tracking_no']} takip numaralı kargo {shipment['cargo_company']} ile "
            f"{shipment['shipment_status']} durumunda.{product_text} {risk_text.capitalize()}."
        )

    if intent == "kargo sorgulama" and related_data.get("shipments_by_cargo_company"):
        company = related_data["cargo_company"]
        shipments = related_data["shipments_by_cargo_company"]
        sample = "; ".join(
            f"#{shipment['order_id']} {shipment['shipment_status']}"
            for shipment in shipments[:6]
        )
        return f"{company} için bulunan kargolar: {sample}."

    if intent == "stok sorgulama" and related_data.get("inventory"):
        inventory = related_data["inventory"]
        product = inventory["product"]
        status = "kritik seviyede" if inventory["is_critical"] else "yeterli seviyede"
        return (
            f"{product['name']} stoğu {inventory['stock_quantity']} {product['unit']}. "
            f"Kritik eşik {inventory['critical_threshold']}; stok {status}."
        )

    if intent == "kritik stok sorgulama" and "critical_inventory" in related_data:
        items = related_data["critical_inventory"]
        if not items:
            return "Demo verilerinde kritik stokta ürün bulunmuyor."
        names = ", ".join(f"{item['product']['name']} ({item['stock_quantity']})" for item in items[:6])
        return f"Kritik stoktaki ürünler: {names}."

    if intent == "tedarik önerisi":
        recommendation = related_data.get("recommendation")
        if recommendation:
            product = recommendation["product"]
            supplier = recommendation["supplier"]
            if any(word in normalized for word in ["mail", "eposta", "taslak"]):
                return (
                    f"{product['name']} için mail taslağı hazır.\n"
                    f"Konu: {recommendation['draft_email_subject']}\n"
                    f"Alıcı: {supplier['contact_email']}\n"
                    f"Mesaj: {recommendation['draft_email_body']}"
                )
            return (
                f"{product['name']} için tedarik önerisi var. "
                f"Önerilen miktar {recommendation['recommended_quantity']} {product['unit']}; "
                f"tedarikçi {supplier['name']}."
            )
        recommendations = related_data.get("procurement_recommendations", [])
        if recommendations:
            names = ", ".join(item["product"]["name"] for item in recommendations[:6])
            return f"Tedarik önerisi olan ürünler: {names}."
        supplier_context = related_data.get("supplier_context")
        if supplier_context:
            supplier = supplier_context["supplier"]
            recommendations = supplier_context["procurement_recommendations"]
            if recommendations:
                names = ", ".join(item["product"]["name"] for item in recommendations[:6])
                return f"{supplier['name']} için tedarik önerisi olan ürünler: {names}."
            return f"{supplier['name']} için demo verilerinde aktif tedarik önerisi bulunamadı."
        return NO_DATA_MESSAGE

    if intent == "tedarikçi sorgulama" and related_data.get("supplier_context"):
        context = related_data["supplier_context"]
        supplier = context["supplier"]
        products = ", ".join(product["name"] for product in context["products"][:5])
        recommendation_count = len(context["procurement_recommendations"])
        return (
            f"{supplier['name']} {supplier['city']} merkezli tedarikçidir. "
            f"Yetkili: {supplier['contact_person']}, e-posta: {supplier['contact_email']}. "
            f"Ortalama termin {supplier['average_lead_time_days']} gün, minimum sipariş "
            f"{supplier['minimum_order_quantity']}. Ürünler: {products}. "
            f"{recommendation_count} tedarik önerisi bulunuyor."
        )

    if intent == "tedarikçi sorgulama" and related_data.get("suppliers"):
        suppliers = related_data["suppliers"]
        names = ", ".join(supplier["name"] for supplier in suppliers[:8])
        return f"Demo verilerindeki tedarikçiler: {names}."

    if intent == "ürün sorgulama" and related_data.get("product_context"):
        context = related_data["product_context"]
        product = context["product"]
        inventory = context.get("inventory")
        supplier = context.get("supplier")
        stock_text = ""
        if inventory:
            stock_status = "kritik" if inventory["is_critical"] else "yeterli"
            stock_text = f" Stok: {inventory['stock_quantity']} {product['unit']} ({stock_status})."
        supplier_text = f" Tedarikçi: {supplier['name']}." if supplier else ""
        return (
            f"{product['name']} ürünü {product['category']} kategorisinde. "
            f"Fiyatı {product['price_try']} TL, SKU: {product['sku']}.{stock_text}{supplier_text}"
        )

    if intent == "ürün sorgulama" and related_data.get("products"):
        products = related_data["products"]
        names = ", ".join(product["name"] for product in products[:10])
        return f"Demo verilerindeki ürünlerden bazıları: {names}."

    if intent == "müşteri sorgulama" and related_data.get("customer"):
        customer = related_data["customer"]
        order_count = len(related_data.get("customer_orders", []))
        return (
            f"{customer['full_name']} {customer['city']} şehrinden, segmenti {customer['segment']}. "
            f"Demo verilerinde {order_count} siparişi bulunuyor."
        )

    if intent == "müşteri sorgulama" and related_data.get("customers"):
        customers = related_data["customers"]
        names = ", ".join(customer["full_name"] for customer in customers[:10])
        return f"Demo verilerindeki müşterilerden bazıları: {names}."

    if intent == "sipariş sorgulama" and related_data.get("orders_by_status"):
        status = related_data["order_status"]
        orders = related_data["orders_by_status"]
        if not orders:
            return f"{status} durumunda sipariş demo verilerinde bulunamadı."
        order_text = "; ".join(
            f"#{order['order_id']} {order['customer']['full_name']} - {order['product']['name']}"
            for order in orders[:8]
        )
        return f"{status} durumundaki siparişler: {order_text}."

    if intent == "yönetici operasyon özeti" and related_data.get("summary"):
        summary = related_data["summary"]
        return (
            f"Bugün {summary['today_orders']} sipariş var. "
            f"{summary['delayed_shipments']} kargoda gecikme riski, "
            f"{summary['critical_inventory']} üründe kritik stok bulunuyor. "
            f"{len(summary['procurement_recommendations'])} ürün için tedarik önerisi var."
        )

    if intent == "genel yardım":
        return (
            "Sipariş, stok, kargo, kritik stok ve tedarik önerileri hakkında soru sorabilirsiniz. "
            "Örneğin: '130 numaralı siparişte gecikme var mı?'"
        )

    return NO_DATA_MESSAGE


def build_chat_context(db: Session, message: str) -> tuple[str, dict[str, Any], str | None, str]:
    intent = classify_intent(db, message)
    order_id = extract_order_id(db, message)
    product = find_product_by_message(db, message)
    customer = find_customer_by_message(db, message)
    supplier = find_supplier_by_message(db, message)
    shipment = find_shipment_by_tracking(db, message)
    cargo_company = find_cargo_company_in_message(db, message)
    order_status = detect_order_status(message)
    related_data: dict[str, Any] = {}
    suggested_action: str | None = None

    if intent in {"sipariş sorgulama", "kargo sorgulama"} and order_id:
        order = get_order_detail(db, order_id)
        if order:
            related_data["order"] = order
            if order.get("shipment", {}).get("delay_risk"):
                suggested_action = "Kargo firması ile gecikme riski için takip güncellemesi alın."
            elif order.get("shipment"):
                suggested_action = "Müşteriye mevcut kargo durumunu paylaş."

    elif intent == "kargo sorgulama" and shipment:
        related_data["shipment"] = {
            **shipment_to_dict(shipment),
            "order": order_to_detail(shipment.order),
        }
        suggested_action = "Takip numarasına göre kargo durumunu müşteriye ilet."

    elif intent in {"sipariş sorgulama", "kargo sorgulama"} and customer:
        customer_orders = get_orders_for_customer(db, customer.customer_id)
        related_data["customer"] = customer_to_dict(customer)
        related_data["customer_orders"] = customer_orders
        if any(order.get("shipment", {}).get("delay_risk") for order in customer_orders):
            suggested_action = "Gecikme riski olan müşteri siparişini öncelikli takip et."
        else:
            suggested_action = "Müşteriye sipariş durumlarını özetle."

    elif intent == "kargo sorgulama" and cargo_company:
        related_data["cargo_company"] = cargo_company
        related_data["shipments_by_cargo_company"] = get_shipments_by_cargo_company(db, cargo_company)
        suggested_action = "Firma bazlı riskli kargoları önceliklendir."

    elif intent == "kargo sorgulama":
        related_data["delayed_shipments"] = get_delayed_shipments(db)
        suggested_action = "Riskli kargoların son durumunu kargo firmalarından teyit et."

    elif intent == "stok sorgulama" and product:
        inventory = get_inventory_for_product(db, product.product_id)
        if inventory:
            related_data["inventory"] = inventory
            if inventory["is_critical"]:
                suggested_action = "Tedarik önerisini kontrol et."

    elif intent == "kritik stok sorgulama":
        related_data["critical_inventory"] = get_critical_inventory(db)
        suggested_action = "Kritik ürünler için tedarik önerilerini gözden geçir."

    elif intent == "tedarik önerisi":
        if product:
            recommendation = get_procurement_for_product(db, product.product_id)
            if recommendation:
                related_data["recommendation"] = recommendation
                suggested_action = "Tedarikçiye mail taslağı hazırlanabilir."
        elif supplier:
            supplier_context = get_supplier_context(db, supplier.supplier_id)
            if supplier_context:
                related_data["supplier_context"] = supplier_context
                suggested_action = "Tedarikçi ürünleri ve önerileri üzerinden aksiyon seç."
        else:
            related_data["procurement_recommendations"] = get_procurement_recommendations(db)
            suggested_action = "Önceliği yüksek ürünlerden tedarik sürecini başlat."

    elif intent == "tedarikçi sorgulama":
        if supplier:
            supplier_context = get_supplier_context(db, supplier.supplier_id)
            if supplier_context:
                related_data["supplier_context"] = supplier_context
                suggested_action = "Tedarikçiyle termin ve minimum sipariş bilgisine göre iletişime geç."
        else:
            related_data["suppliers"] = get_suppliers(db)
            suggested_action = "Ürün grubuna göre uygun tedarikçiyi seç."

    elif intent == "ürün sorgulama":
        if product:
            product_context = get_product_context(db, product.product_id)
            if product_context:
                related_data["product_context"] = product_context
                suggested_action = "Ürün için stok, fiyat ve tedarik durumunu birlikte değerlendir."
        else:
            related_data["products"] = get_products(db)
            suggested_action = "Ürün adıyla daha net sorgu sorulabilir."

    elif intent == "müşteri sorgulama":
        if customer:
            related_data["customer"] = customer_to_dict(customer)
            related_data["customer_orders"] = get_orders_for_customer(db, customer.customer_id)
            suggested_action = "Müşterinin açık siparişlerini kontrol et."
        else:
            related_data["customers"] = get_customers(db)
            suggested_action = "Müşteri adıyla sipariş geçmişi sorgulanabilir."

    elif intent == "sipariş sorgulama" and order_status:
        related_data["order_status"] = order_status
        related_data["orders_by_status"] = get_orders_by_status(db, order_status)
        suggested_action = "Bu durumdaki siparişleri operasyon önceliğine göre takip et."

    elif intent == "yönetici operasyon özeti":
        related_data["summary"] = get_dashboard_summary(db)
        suggested_action = "Önce gecikme riski ve kritik stok aksiyonlarını kapat."

    elif intent == "genel yardım":
        related_data["supported_topics"] = [
            "sipariş sorgulama",
            "kargo sorgulama",
            "stok sorgulama",
            "kritik stok sorgulama",
            "tedarik önerisi",
            "yönetici operasyon özeti",
        ]

    answer = fallback_answer(message, intent, related_data, suggested_action)
    return intent, related_data, suggested_action, answer


def build_supplier_email_context(
    db: Session,
    product_id: int | None = None,
    product_name: str | None = None,
) -> dict[str, Any] | None:
    product = None
    if product_id is not None:
        product = db.scalar(select(Product).where(Product.product_id == product_id))
    elif product_name:
        product = find_product_by_message(db, product_name)

    if product is None:
        return None

    recommendation = get_procurement_for_product(db, product.product_id)
    if not recommendation:
        return None

    return {
        "product": recommendation["product"],
        "supplier": recommendation["supplier"],
        "subject": recommendation["draft_email_subject"],
        "body": recommendation["draft_email_body"],
    }
