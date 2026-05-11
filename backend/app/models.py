from sqlalchemy import Boolean, Column, Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .database import Base


class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(160), nullable=False)
    email = Column(String(160), nullable=False)
    phone = Column(String(40), nullable=False)
    city = Column(String(80), nullable=False)
    segment = Column(String(80), nullable=False)
    created_at = Column(DateTime, nullable=False)

    orders = relationship("Order", back_populates="customer")


class Supplier(Base):
    __tablename__ = "suppliers"

    supplier_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(180), nullable=False)
    contact_person = Column(String(120), nullable=False)
    contact_email = Column(String(160), nullable=False)
    phone = Column(String(40), nullable=False)
    city = Column(String(80), nullable=False)
    product_group = Column(String(160), nullable=False)
    average_lead_time_days = Column(Integer, nullable=False)
    minimum_order_quantity = Column(Integer, nullable=False)

    products = relationship("Product", back_populates="supplier")
    procurement_recommendations = relationship(
        "ProcurementRecommendation", back_populates="supplier"
    )


class Product(Base):
    __tablename__ = "products"

    product_id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.supplier_id"), nullable=False)
    name = Column(String(180), nullable=False, index=True)
    category = Column(String(100), nullable=False)
    sku = Column(String(80), nullable=False, unique=True)
    unit = Column(String(40), nullable=False)
    price_try = Column(Float, nullable=False)
    active = Column(Boolean, nullable=False, default=True)

    supplier = relationship("Supplier", back_populates="products")
    inventory = relationship("Inventory", back_populates="product", uselist=False)
    orders = relationship("Order", back_populates="product")
    procurement_recommendations = relationship(
        "ProcurementRecommendation", back_populates="product"
    )


class Inventory(Base):
    __tablename__ = "inventory"

    inventory_id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.product_id"), nullable=False, unique=True)
    stock_quantity = Column(Integer, nullable=False)
    critical_threshold = Column(Integer, nullable=False)
    reorder_quantity = Column(Integer, nullable=False)
    warehouse_location = Column(String(40), nullable=False)
    updated_at = Column(DateTime, nullable=False)

    product = relationship("Product", back_populates="inventory")


class Order(Base):
    __tablename__ = "orders"

    order_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.customer_id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.product_id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    order_status = Column(String(80), nullable=False)
    payment_status = Column(String(80), nullable=False)
    order_date = Column(DateTime, nullable=False, index=True)
    channel = Column(String(80), nullable=False)
    total_amount_try = Column(Float, nullable=False)

    customer = relationship("Customer", back_populates="orders")
    product = relationship("Product", back_populates="orders")
    shipment = relationship("Shipment", back_populates="order", uselist=False)


class Shipment(Base):
    __tablename__ = "shipments"

    shipment_id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"), nullable=False, unique=True)
    cargo_company = Column(String(100), nullable=False)
    tracking_no = Column(String(80), nullable=False)
    shipment_status = Column(String(120), nullable=False)
    estimated_delivery_date = Column(Date, nullable=False)
    delay_risk = Column(Boolean, nullable=False, default=False)
    last_update = Column(DateTime, nullable=False)
    delivery_city = Column(String(80), nullable=False)

    order = relationship("Order", back_populates="shipment")


class ProcurementRecommendation(Base):
    __tablename__ = "procurement_recommendations"

    recommendation_id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.product_id"), nullable=False)
    supplier_id = Column(Integer, ForeignKey("suppliers.supplier_id"), nullable=False)
    current_stock = Column(Integer, nullable=False)
    critical_threshold = Column(Integer, nullable=False)
    recommended_quantity = Column(Integer, nullable=False)
    urgency = Column(String(40), nullable=False)
    reason = Column(Text, nullable=False)
    draft_email_subject = Column(String(220), nullable=False)
    draft_email_body = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False)

    product = relationship("Product", back_populates="procurement_recommendations")
    supplier = relationship("Supplier", back_populates="procurement_recommendations")
