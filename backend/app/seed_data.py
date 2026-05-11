import csv
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any, Callable

from sqlalchemy import func, select
from sqlalchemy.orm import Session

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.database import Base, SessionLocal, engine
from app.models import (
    Customer,
    Inventory,
    Order,
    ProcurementRecommendation,
    Product,
    Shipment,
    Supplier,
)


DATA_DIR = Path(__file__).resolve().parent / "data"


def parse_datetime(value: str) -> datetime:
    return datetime.fromisoformat(value.strip())


def parse_date(value: str) -> date:
    return date.fromisoformat(value.strip())


def parse_bool(value: str) -> bool:
    return value.strip() in {"1", "true", "True", "evet", "Evet"}


def read_csv(filename: str) -> list[dict[str, str]]:
    csv_path = DATA_DIR / filename
    if not csv_path.exists():
        raise FileNotFoundError(f"{csv_path} bulunamadı")

    with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def table_count(db: Session, model: type) -> int:
    return db.scalar(select(func.count()).select_from(model)) or 0


def convert_row(
    row: dict[str, str],
    converters: dict[str, Callable[[str], Any]],
) -> dict[str, Any]:
    converted: dict[str, Any] = {}
    for key, value in row.items():
        converter = converters.get(key, lambda item: item)
        converted[key] = converter(value)
    return converted


SEED_TABLES = [
    (
        "suppliers.csv",
        Supplier,
        {
            "supplier_id": int,
            "average_lead_time_days": int,
            "minimum_order_quantity": int,
        },
    ),
    (
        "customers.csv",
        Customer,
        {
            "customer_id": int,
            "created_at": parse_datetime,
        },
    ),
    (
        "products.csv",
        Product,
        {
            "product_id": int,
            "supplier_id": int,
            "price_try": float,
            "active": parse_bool,
        },
    ),
    (
        "inventory.csv",
        Inventory,
        {
            "inventory_id": int,
            "product_id": int,
            "stock_quantity": int,
            "critical_threshold": int,
            "reorder_quantity": int,
            "updated_at": parse_datetime,
        },
    ),
    (
        "orders.csv",
        Order,
        {
            "order_id": int,
            "customer_id": int,
            "product_id": int,
            "quantity": int,
            "order_date": parse_datetime,
            "total_amount_try": float,
        },
    ),
    (
        "shipments.csv",
        Shipment,
        {
            "shipment_id": int,
            "order_id": int,
            "estimated_delivery_date": parse_date,
            "delay_risk": parse_bool,
            "last_update": parse_datetime,
        },
    ),
    (
        "procurement_recommendations.csv",
        ProcurementRecommendation,
        {
            "recommendation_id": int,
            "product_id": int,
            "supplier_id": int,
            "current_stock": int,
            "critical_threshold": int,
            "recommended_quantity": int,
            "created_at": parse_datetime,
        },
    ),
]


def seed_database() -> None:
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        csv_rows = {
            filename: read_csv(filename)
            for filename, _, _ in SEED_TABLES
        }
        expected_counts = {
            filename: len(rows)
            for filename, rows in csv_rows.items()
        }
        current_counts = {
            filename: table_count(db, model)
            for filename, model, _ in SEED_TABLES
        }

        if all(current_counts[filename] == expected_counts[filename] for filename in expected_counts):
            print("Veritabanı zaten dolu, seed atlandı")
            return

        for filename, model, converters in SEED_TABLES:
            current_count = current_counts[filename]
            expected_count = expected_counts[filename]

            if current_count == expected_count:
                print(f"{filename} zaten dolu, atlandı")
                continue
            if current_count > 0:
                raise RuntimeError(
                    f"{filename} tablosunda {current_count}/{expected_count} kayıt var. "
                    "Veritabanı kısmi veya CSV ile uyumsuz. Demo verisini temiz kurmak için "
                    "backend/kobipilot.db dosyasını silip seed_data.py komutunu tekrar çalıştırın."
                )

            rows = csv_rows[filename]
            records = [model(**convert_row(row, converters)) for row in rows]
            db.add_all(records)
            db.commit()
            print(f"{filename} aktarıldı ({len(records)} kayıt)")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
