from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ChatHistoryItem(BaseModel):
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1, max_length=1000)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    history: list[ChatHistoryItem] = Field(default_factory=list, max_length=10)


class ChatResponse(BaseModel):
    answer: str
    intent: str
    related_data: dict[str, Any]
    suggested_action: str | None = None
    answer_source: str = "openai"
    model: str


class SupplierEmailRequest(BaseModel):
    product_id: int | None = None
    product_name: str | None = None


class SupplierEmailResponse(BaseModel):
    product: dict[str, Any]
    supplier: dict[str, Any]
    subject: str
    body: str


class DashboardSummary(BaseModel):
    total_orders: int
    today_orders: int
    delayed_shipments: int
    critical_inventory: int
    procurement_recommendations: list[dict[str, Any]]
    top_ordered_products: list[dict[str, Any]]


class OrderDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    order_id: int
    customer: dict[str, Any]
    product: dict[str, Any]
    shipment: dict[str, Any] | None
    quantity: int
    order_status: str
    payment_status: str
    order_date: str
    channel: str
    total_amount_try: float
