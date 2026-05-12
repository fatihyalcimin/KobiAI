import re
import unicodedata
from datetime import date
from difflib import SequenceMatcher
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
MAX_CONTEXT_RESULTS = 20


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


def text_words(value: str) -> list[str]:
    return [
        word
        for word in re.findall(r"[a-z0-9]+", normalize_text(value))
        if len(word) > 1 and not word.isdigit()
    ]


def token_matches(term: str, token: str, min_ratio: float = 0.84) -> bool:
    if term == token:
        return True
    if min(len(term), len(token)) < 4:
        return False
    if term in token or token in term:
        return True
    return SequenceMatcher(None, term, token).ratio() >= min_ratio


def terms_match_message(
    terms: list[str],
    message_words: list[str],
    min_ratio: float = 0.84,
) -> bool:
    return bool(terms) and all(
        any(token_matches(term, word, min_ratio) for word in message_words)
        for term in terms
    )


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
    message_words = text_words(message)
    customers = db.scalars(select(Customer)).all()

    for customer in sorted(customers, key=lambda item: len(item.full_name), reverse=True):
        customer_normalized = normalize_text(customer.full_name)
        name_words = text_words(customer.full_name)

        if customer_normalized in message_normalized:
            return customer
        if len(name_words) >= 2 and all(word in message_normalized for word in name_words):
            return customer
        if len(name_words) >= 2 and terms_match_message(name_words, message_words, min_ratio=0.82):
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


def get_orders_for_customer_and_product(
    db: Session,
    customer_id: int,
    product_id: int,
) -> list[dict[str, Any]]:
    orders = db.scalars(
        select(Order)
        .options(
            joinedload(Order.customer),
            joinedload(Order.product),
            joinedload(Order.shipment),
        )
        .where(Order.customer_id == customer_id, Order.product_id == product_id)
        .order_by(Order.order_date.desc())
    ).all()
    return [order_to_detail(order) for order in orders if order_to_detail(order)]


def get_orders_for_supplier(db: Session, supplier_id: int) -> list[dict[str, Any]]:
    orders = db.scalars(
        select(Order)
        .join(Product, Product.product_id == Order.product_id)
        .options(
            joinedload(Order.customer),
            joinedload(Order.product),
            joinedload(Order.shipment),
        )
        .where(Product.supplier_id == supplier_id)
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
        .order_by(Order.order_date.desc())
    ).all()
    normalized_status = normalize_text(status)
    return [
        order_to_detail(order)
        for order in orders
        if normalized_status in normalize_text(order.order_status) and order_to_detail(order)
    ]


def find_product_by_message(db: Session, message: str) -> Product | None:
    message_normalized = normalize_text(message)
    message_words = text_words(message)
    products = db.scalars(select(Product).options(joinedload(Product.supplier))).all()

    for product in sorted(products, key=lambda item: len(item.name), reverse=True):
        product_normalized = normalize_text(product.name)
        significant_words = text_words(product.name)

        if product_normalized in message_normalized:
            return product
        if len(significant_words) >= 2 and all(word in message_normalized for word in significant_words[:2]):
            return product
        if len(significant_words) >= 2 and terms_match_message(
            significant_words[:2],
            message_words,
            min_ratio=0.82,
        ):
            return product
    return None


def find_supplier_by_message(db: Session, message: str) -> Supplier | None:
    message_normalized = normalize_text(message)
    message_words = text_words(message)
    suppliers = db.scalars(select(Supplier)).all()

    for supplier in sorted(suppliers, key=lambda item: len(item.name), reverse=True):
        searchable_values = [
            supplier.name,
            supplier.contact_person,
            supplier.contact_email,
            supplier.phone,
            supplier.city,
            supplier.product_group,
        ]
        searchable_text = " ".join(searchable_values)
        supplier_normalized = normalize_text(searchable_text)
        group_normalized = normalize_text(supplier.product_group)
        supplier_words = [word for word in text_words(supplier.name) if len(word) > 2]
        contact_words = [word for word in text_words(supplier.contact_person) if len(word) > 2]

        if supplier_normalized and supplier_normalized in message_normalized:
            return supplier
        if group_normalized and group_normalized in message_normalized:
            return supplier
        if len(supplier_words) >= 2 and all(word in message_normalized for word in supplier_words[:2]):
            return supplier
        if len(supplier_words) >= 2 and terms_match_message(
            supplier_words[:2],
            message_words,
            min_ratio=0.82,
        ):
            return supplier
        if len(contact_words) >= 2 and terms_match_message(
            contact_words[:2],
            message_words,
            min_ratio=0.82,
        ):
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
        "iptal edildi": ["iptal", "iptal edilen", "iptal edildi"],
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
    has_order_word = any(
        word in normalized
        for word in ["siparis", "siparisler", "siparisi", "numara", "numaralari", "listele"]
    )
    has_order_context = any(
        word in normalized
        for word in [
            "siparis",
            "siparisler",
            "siparisi",
            "numara",
            "numaralari",
            "listele",
            "kargo",
            "teslim",
            "durum",
            "urun",
            "urunu",
            "musteri",
            "kim",
            "kimin",
        ]
    )
    contact_words = ["mail", "eposta", "e-posta", "e posta", "telefon", "iletisim"]
    procurement_words = ["tedarik", "satinalma", "satin alma", "oneri", "onerisi"]
    draft_words = ["taslak", "mail taslagi", "eposta taslagi", "e-posta taslagi"]

    if any(word in normalized for word in ["operasyon", "ozet", "yonetici", "dashboard", "panel"]):
        return "yönetici operasyon özeti"
    if customer is not None and any(word in normalized for word in contact_words):
        return "müşteri sorgulama"
    if (
        any(word in normalized for word in ["tedarikci", "tedarikciler"])
        and not any(word in normalized for word in ["oneri", "onerisi", "mail", "eposta", "taslak"])
    ):
        return "tedarikçi sorgulama"
    if supplier is not None and any(word in normalized for word in procurement_words + draft_words):
        return "tedarik önerisi"
    if supplier is not None and any(word in normalized for word in contact_words):
        return "tedarikçi sorgulama"
    if (
        any(word in normalized for word in procurement_words)
        or (product is not None and any(word in normalized for word in contact_words + draft_words))
    ):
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
    if product is not None and has_order_word:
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


def wants_order_results(message: str) -> bool:
    normalized = normalize_text(message)
    return any(
        word in normalized
        for word in [
            "siparis",
            "siparisler",
            "siparisi",
            "numara",
            "numaralari",
            "listele",
            "kimin",
            "kim aldi",
            "hangi musteri",
            "hangi urun",
        ]
    )


def format_order_result(order: dict[str, Any], include_customer: bool = True) -> str:
    customer = order.get("customer") or {}
    product = order.get("product") or {}
    shipment = order.get("shipment") or {}
    customer_text = f"{customer.get('full_name')} - " if include_customer and customer else ""
    shipment_text = ""
    if shipment:
        shipment_text = f", {shipment.get('cargo_company')} {shipment.get('shipment_status')}"
    return (
        f"#{order['order_id']} {customer_text}{product.get('name')}, "
        f"{order.get('order_status')}, {order.get('quantity')} adet, "
        f"{order.get('total_amount_try')} TL{shipment_text}"
    )


def fallback_answer(
    message: str,
    intent: str,
    related_data: dict[str, Any],
    suggested_action: str | None,
) -> str:
    if not related_data:
        return NO_DATA_MESSAGE

    normalized = normalize_text(message)

    if related_data.get("matching_orders"):
        orders = related_data["matching_orders"]
        order_text = "; ".join(format_order_result(order) for order in orders[:MAX_CONTEXT_RESULTS])
        return f"Sorguyla eşleşen siparişler: {order_text}."

    if related_data.get("customer_orders") and wants_order_results(message):
        customer = related_data.get("customer") or {}
        orders = related_data["customer_orders"]
        if not orders:
            return f"{customer.get('full_name', 'Bu müşteri')} adına demo verilerinde sipariş bulunamadı."
        order_text = "; ".join(
            format_order_result(order, include_customer=False)
            for order in orders[:MAX_CONTEXT_RESULTS]
        )
        return f"{customer['full_name']} adına bulunan siparişler: {order_text}."

    if related_data.get("product_orders") and wants_order_results(message):
        product = related_data.get("product") or related_data.get("product_context", {}).get("product") or {}
        orders = related_data["product_orders"]
        if not orders:
            return f"{product.get('name', 'Bu ürün')} için demo verilerinde sipariş bulunamadı."
        order_text = "; ".join(format_order_result(order) for order in orders[:MAX_CONTEXT_RESULTS])
        return f"{product['name']} için bulunan siparişler: {order_text}."

    if intent in {"sipariş sorgulama", "kargo sorgulama"} and related_data.get("order"):
        order = related_data["order"]
        shipment = order.get("shipment")
        product_name = order.get("product", {}).get("name")
        customer_name = order.get("customer", {}).get("full_name")
        order_text = (
            f"{order['order_id']} numaralı sipariş {order['order_status']} durumunda. "
            f"Müşteri: {customer_name}"
            f" ({order['customer']['email']}, {order['customer']['phone']}, {order['customer']['city']}). "
            f"Ürün: {product_name}, adet: {order['quantity']}. "
            f"Ödeme: {order['payment_status']}. Kanal: {order['channel']}. "
            f"Tutar: {order['total_amount_try']} TL. Sipariş tarihi: {order['order_date']}."
        )
        if shipment:
            risk_text = "gecikme riski var" if shipment["delay_risk"] else "gecikme riski yok"
            return (
                f"{order_text} Kargo: {shipment['cargo_company']} - {shipment['shipment_status']}. "
                f"Takip no: {shipment['tracking_no']}. Tahmini teslim: "
                f"{shipment['estimated_delivery_date']}. Teslim şehri: {shipment['delivery_city']}. "
                f"Son güncelleme: {shipment['last_update']}. {risk_text.capitalize()}."
            )
        return (
            f"{order_text} Bu sipariş için kargo kaydı demo verilerinde bulunamadı."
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
        shipment_text = "; ".join(
            f"#{item['order_id']} {item['cargo_company']} - {item['shipment_status']}, "
            f"takip {item['tracking_no']}, tahmini teslim {item['estimated_delivery_date']}"
            for item in shipments[:6]
        )
        return f"Gecikme riski olan kargolar: {shipment_text}."

    if intent == "kargo sorgulama" and related_data.get("shipments"):
        shipments = related_data["shipments"]
        shipment_text = "; ".join(
            f"#{item['order_id']} {item['cargo_company']} - {item['shipment_status']}, "
            f"takip {item['tracking_no']}, gecikme riski {'var' if item['delay_risk'] else 'yok'}"
            for item in shipments[:8]
        )
        return f"Demo verilerindeki kargolardan bazıları: {shipment_text}."

    if intent == "kargo sorgulama" and related_data.get("shipment"):
        shipment = related_data["shipment"]
        order = shipment.get("order")
        risk_text = "gecikme riski var" if shipment["delay_risk"] else "gecikme riski yok"
        product_text = f" Ürün: {order['product']['name']}." if order else ""
        return (
            f"{shipment['tracking_no']} takip numaralı kargo {shipment['cargo_company']} ile "
            f"{shipment['shipment_status']} durumunda.{product_text} Teslim şehri: "
            f"{shipment['delivery_city']}. Tahmini teslim: {shipment['estimated_delivery_date']}. "
            f"Son güncelleme: {shipment['last_update']}. {risk_text.capitalize()}."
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
            f"Kritik eşik {inventory['critical_threshold']}; stok {status}. "
            f"Yeniden sipariş miktarı {inventory['reorder_quantity']} {product['unit']}. "
            f"Depo lokasyonu: {inventory['warehouse_location']}. "
            f"Son güncelleme: {inventory['updated_at']}."
        )

    if intent == "stok sorgulama" and related_data.get("inventory_items"):
        items = related_data["inventory_items"]
        item_text = "; ".join(
            f"{item['product']['name']}: {item['stock_quantity']} {item['product']['unit']}, "
            f"eşik {item['critical_threshold']}, depo {item['warehouse_location']}"
            for item in items[:10]
        )
        return f"Demo stok kayıtlarından bazıları: {item_text}."

    if intent == "kritik stok sorgulama" and "critical_inventory" in related_data:
        items = related_data["critical_inventory"]
        if not items:
            return "Demo verilerinde kritik stokta ürün bulunmuyor."
        names = ", ".join(
            f"{item['product']['name']} ({item['stock_quantity']}/{item['critical_threshold']}, "
            f"depo {item['warehouse_location']})"
            for item in items[:6]
        )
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
                f"Mevcut stok {recommendation['current_stock']} {product['unit']}, "
                f"kritik eşik {recommendation['critical_threshold']}. "
                f"Önerilen miktar {recommendation['recommended_quantity']} {product['unit']}; "
                f"aciliyet {recommendation['urgency']}. Gerekçe: {recommendation['reason']}. "
                f"Tedarikçi {supplier['name']} ({supplier['contact_person']}, "
                f"{supplier['contact_email']}, {supplier['phone']})."
            )
        recommendations = related_data.get("procurement_recommendations", [])
        if recommendations:
            names = ", ".join(
                f"{item['product']['name']} ({item['current_stock']}/{item['critical_threshold']}, "
                f"{item['supplier']['name']}, {item['urgency']})"
                for item in recommendations[:6]
            )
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
            f"Telefon: {supplier['phone']}. Ürün grubu: {supplier['product_group']}. "
            f"Ortalama termin {supplier['average_lead_time_days']} gün, minimum sipariş "
            f"{supplier['minimum_order_quantity']}. Ürünler: {products}. "
            f"{recommendation_count} tedarik önerisi bulunuyor."
        )

    if intent == "tedarikçi sorgulama" and related_data.get("suppliers"):
        suppliers = related_data["suppliers"]
        names = "; ".join(
            f"{supplier['name']} ({supplier['city']}, {supplier['product_group']}, "
            f"{supplier['contact_email']})"
            for supplier in suppliers[:8]
        )
        return f"Demo verilerindeki tedarikçiler: {names}."

    if intent == "ürün sorgulama" and related_data.get("product_context"):
        context = related_data["product_context"]
        product = context["product"]
        inventory = context.get("inventory")
        supplier = context.get("supplier")
        stock_text = ""
        if inventory:
            stock_status = "kritik" if inventory["is_critical"] else "yeterli"
            stock_text = (
                f" Stok: {inventory['stock_quantity']} {product['unit']} ({stock_status}), "
                f"kritik eşik {inventory['critical_threshold']}, yeniden sipariş "
                f"{inventory['reorder_quantity']} {product['unit']}, depo "
                f"{inventory['warehouse_location']}, güncelleme {inventory['updated_at']}."
            )
        supplier_text = (
            f" Tedarikçi: {supplier['name']} ({supplier['contact_person']}, "
            f"{supplier['contact_email']}, {supplier['phone']})."
            if supplier
            else ""
        )
        return (
            f"{product['name']} ürünü {product['category']} kategorisinde. "
            f"Fiyatı {product['price_try']} TL, SKU: {product['sku']}, birim: {product['unit']}. "
            f"Aktiflik durumu: {'aktif' if product['active'] else 'pasif'}.{stock_text}{supplier_text}"
        )

    if intent == "ürün sorgulama" and related_data.get("products"):
        products = related_data["products"]
        names = "; ".join(
            f"{product['name']} ({product['category']}, {product['price_try']} TL, "
            f"{'aktif' if product['active'] else 'pasif'})"
            for product in products[:10]
        )
        return f"Demo verilerindeki ürünlerden bazıları: {names}."

    if intent == "müşteri sorgulama" and related_data.get("customer"):
        customer = related_data["customer"]
        order_count = len(related_data.get("customer_orders", []))
        return (
            f"{customer['full_name']} {customer['city']} şehrinden, segmenti {customer['segment']}. "
            f"E-posta: {customer['email']}. Telefon: {customer['phone']}. "
            f"Kayıt tarihi: {customer['created_at']}. "
            f"Demo verilerinde {order_count} siparişi bulunuyor."
        )

    if intent == "müşteri sorgulama" and related_data.get("customers"):
        customers = related_data["customers"]
        names = "; ".join(
            f"{customer['full_name']} ({customer['city']}, {customer['segment']}, {customer['email']})"
            for customer in customers[:10]
        )
        return f"Demo verilerindeki müşterilerden bazıları: {names}."

    if intent == "sipariş sorgulama" and related_data.get("orders"):
        orders = related_data["orders"]
        order_text = "; ".join(
            f"#{order['order_id']} {order['customer']['full_name']} - {order['product']['name']}, "
            f"{order['order_status']}, {order['total_amount_try']} TL"
            for order in orders[:10]
        )
        return f"Demo siparişlerinden bazıları: {order_text}."

    if intent == "sipariş sorgulama" and related_data.get("orders_by_status"):
        status = related_data["order_status"]
        orders = related_data["orders_by_status"]
        if not orders:
            return f"{status} durumunda sipariş demo verilerinde bulunamadı."
        order_text = "; ".join(
            f"#{order['order_id']} {order['customer']['full_name']} - {order['product']['name']} "
            f"({order['channel']}, {order['total_amount_try']} TL)"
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


def has_lookup_entity(db: Session, message: str) -> bool:
    return any(
        [
            extract_order_id(db, message),
            find_customer_by_message(db, message),
            find_product_by_message(db, message),
            find_supplier_by_message(db, message),
            find_shipment_by_tracking(db, message),
            find_cargo_company_in_message(db, message),
        ]
    )


def resolve_contextual_message(
    db: Session,
    message: str,
    history: list[dict[str, str]] | None,
) -> str:
    if has_lookup_entity(db, message):
        return message

    normalized = normalize_text(message)
    contextual_words = [
        "hangi",
        "nerede",
        "ne durumda",
        "durumu",
        "kac",
        "adet",
        "teslim",
        "mail",
        "telefon",
    ]
    if not any(word in normalized for word in contextual_words):
        return message

    for item in reversed(history or []):
        if item.get("role") != "user":
            continue
        previous_message = (item.get("content") or "").strip()
        if previous_message and has_lookup_entity(db, previous_message):
            return f"{previous_message} {message}"
    return message


def build_answer_focus(message: str, intent: str, related_data: dict[str, Any]) -> str:
    normalized = normalize_text(message)

    if not related_data:
        return "Eşleşen demo verisi yoksa yalnızca bulunamadı mesajı ver."
    if any(word in normalized for word in ["hangi kargo", "kargoda", "kargo nerede", "takip"]):
        return "Kargo şirketi, kargo durumu, takip numarası ve gecikme riskini tek kısa cevapta ver."
    if wants_order_results(message):
        return "İlgili sipariş numaralarını, ürünleri, durumları ve gerekliyse kargo bilgisini listele."
    if any(word in normalized for word in ["kac", "adet", "stokta", "stok"]):
        return "Stok miktarı, birim ve kritik/yeterli durumunu söyle; fiyat ve tedarikçi detayı ekleme."
    if "sehir" in normalized or "city" in normalized:
        return "Yalnızca ilgili şehir bilgisini kısa cevapla."
    if "fiyat" in normalized or "tutar" in normalized:
        return "Yalnızca sorulan fiyat veya tutar bilgisini kısa cevapla."
    if any(word in normalized for word in ["mail", "eposta", "e-posta"]):
        return "Yalnızca ilgili e-posta veya mail taslağı bilgisini ver."
    if "telefon" in normalized:
        return "Yalnızca ilgili telefon bilgisini ver."
    if "teslim" in normalized:
        return "Teslim durumunu ve doğrudan ilgili sipariş/ürünü kısa cevapla."
    if intent == "yönetici operasyon özeti":
        return "Operasyon özetinin ana metriklerini kısa maddesiz cümlelerle ver."
    return "Sadece kullanıcının sorduğu alanı cevapla; bağlamdaki diğer alanları listeleme."


def build_chat_context(
    db: Session,
    message: str,
    history: list[dict[str, str]] | None = None,
) -> tuple[str, dict[str, Any], str | None, str, str]:
    resolved_message = resolve_contextual_message(db, message, history)
    intent = classify_intent(db, resolved_message)
    normalized = normalize_text(resolved_message)
    order_id = extract_order_id(db, resolved_message)
    product = find_product_by_message(db, resolved_message)
    customer = find_customer_by_message(db, resolved_message)
    supplier = find_supplier_by_message(db, resolved_message)
    shipment = find_shipment_by_tracking(db, resolved_message)
    cargo_company = find_cargo_company_in_message(db, resolved_message)
    order_status = detect_order_status(resolved_message)
    related_data: dict[str, Any] = {}
    suggested_action: str | None = None

    if order_id:
        order = get_order_detail(db, order_id)
        if order:
            related_data["order"] = order
            order_shipment = order.get("shipment") or {}
            if order_shipment.get("delay_risk"):
                suggested_action = "Kargo firması ile gecikme riski için takip güncellemesi alın."
            elif order_shipment:
                suggested_action = "Müşteriye mevcut kargo durumunu paylaş."

    if shipment:
        related_data["shipment"] = {
            **shipment_to_dict(shipment),
            "order": order_to_detail(shipment.order),
        }
        suggested_action = suggested_action or "Takip numarasına göre kargo durumunu müşteriye ilet."

    if customer:
        customer_orders = get_orders_for_customer(db, customer.customer_id)
        related_data["customer"] = customer_to_dict(customer)
        related_data["customer_orders"] = customer_orders
        if any((order.get("shipment") or {}).get("delay_risk") for order in customer_orders):
            suggested_action = suggested_action or "Gecikme riski olan müşteri siparişini öncelikli takip et."
        else:
            suggested_action = suggested_action or "Müşteriye sipariş durumlarını özetle."

    if product:
        product_context = get_product_context(db, product.product_id)
        if product_context:
            related_data["product"] = product_context["product"]
            related_data["product_context"] = product_context
            related_data["product_orders"] = get_orders_for_product(db, product.product_id)
            if product_context.get("inventory"):
                related_data["inventory"] = product_context["inventory"]
            if product_context.get("procurement_recommendation"):
                related_data["recommendation"] = product_context["procurement_recommendation"]
            suggested_action = suggested_action or "Ürün için sipariş, stok ve tedarik durumunu birlikte değerlendir."

    if customer and product:
        matching_orders = get_orders_for_customer_and_product(
            db,
            customer.customer_id,
            product.product_id,
        )
        if matching_orders:
            related_data["matching_orders"] = matching_orders
            suggested_action = "Müşteri ve ürün eşleşen siparişleri üzerinden yanıt ver."

    if supplier:
        supplier_context = get_supplier_context(db, supplier.supplier_id)
        if supplier_context:
            related_data["supplier_context"] = supplier_context
            related_data["supplier_orders"] = get_orders_for_supplier(db, supplier.supplier_id)
            suggested_action = suggested_action or "Tedarikçi ürünleri, siparişleri ve önerileri üzerinden aksiyon seç."

    if cargo_company:
        related_data["cargo_company"] = cargo_company
        related_data["shipments_by_cargo_company"] = get_shipments_by_cargo_company(db, cargo_company)
        suggested_action = suggested_action or "Firma bazlı riskli kargoları önceliklendir."

    if order_status and intent == "sipariş sorgulama":
        related_data["order_status"] = order_status
        related_data["orders_by_status"] = get_orders_by_status(db, order_status)
        suggested_action = suggested_action or "Bu durumdaki siparişleri operasyon önceliğine göre takip et."

    has_specific_context = any(
        key in related_data
        for key in [
            "order",
            "shipment",
            "customer",
            "product_context",
            "supplier_context",
            "shipments_by_cargo_company",
            "orders_by_status",
        ]
    )

    if intent == "kargo sorgulama" and not has_specific_context:
        if "gecikme" in normalized or "risk" in normalized:
            related_data["delayed_shipments"] = get_delayed_shipments(db)
            suggested_action = "Riskli kargoların son durumunu kargo firmalarından teyit et."
        else:
            related_data["shipments"] = get_shipments(db)
            suggested_action = "Kargo durumlarını müşterilere güncel bilgiyle paylaş."

    if intent == "stok sorgulama" and product and related_data.get("inventory", {}).get("is_critical"):
        suggested_action = suggested_action or "Tedarik önerisini kontrol et."

    if intent == "stok sorgulama" and not product:
        related_data["inventory_items"] = get_inventory(db)
        suggested_action = "Kritik eşiğe yaklaşan ürünleri tedarik önerileriyle birlikte kontrol et."

    if intent == "kritik stok sorgulama":
        related_data["critical_inventory"] = get_critical_inventory(db)
        suggested_action = "Kritik ürünler için tedarik önerilerini gözden geçir."

    if intent == "tedarik önerisi" and not any(
        key in related_data for key in ["recommendation", "supplier_context"]
    ):
        related_data["procurement_recommendations"] = get_procurement_recommendations(db)
        suggested_action = "Önceliği yüksek ürünlerden tedarik sürecini başlat."

    if intent == "tedarikçi sorgulama" and "supplier_context" not in related_data:
        related_data["suppliers"] = get_suppliers(db)
        suggested_action = "Ürün grubuna göre uygun tedarikçiyi seç."

    if intent == "ürün sorgulama" and not product:
        related_data["products"] = get_products(db)
        suggested_action = "Ürün adıyla daha net sorgu sorulabilir."

    if intent == "müşteri sorgulama" and not customer:
        related_data["customers"] = get_customers(db)
        suggested_action = "Müşteri adıyla sipariş geçmişi sorgulanabilir."

    if intent == "sipariş sorgulama" and not any(
        key in related_data
        for key in ["order", "customer_orders", "product_orders", "supplier_orders", "orders_by_status"]
    ):
        related_data["orders"] = get_orders(db)
        suggested_action = "Son siparişleri durum ve kargo bilgisine göre takip et."

    if intent == "yönetici operasyon özeti":
        related_data["summary"] = get_dashboard_summary(db)
        suggested_action = "Önce gecikme riski ve kritik stok aksiyonlarını kapat."

    if intent == "genel yardım" and not related_data:
        related_data["supported_topics"] = [
            "sipariş sorgulama",
            "kargo sorgulama",
            "stok sorgulama",
            "kritik stok sorgulama",
            "tedarik önerisi",
            "yönetici operasyon özeti",
        ]

    computed_answer = fallback_answer(resolved_message, intent, related_data, suggested_action)
    if computed_answer != NO_DATA_MESSAGE:
        related_data["computed_answer"] = computed_answer

    answer_focus = build_answer_focus(resolved_message, intent, related_data)
    return intent, related_data, suggested_action, answer_focus, resolved_message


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
