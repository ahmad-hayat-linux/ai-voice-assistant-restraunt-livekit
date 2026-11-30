from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

OrderStatus = Literal[
    "pending",
    "inkitchen",
    "ready",
    "out_for_delivery",
    "delivered",
    "cancelled",
]


class OrderLineIn(BaseModel):
    item_id: str
    quantity: int = Field(default=1, ge=1, le=20)
    size: str | None = None
    addons: list[str] = []
    removals: list[str] = []
    notes: str | None = Field(default=None, max_length=200)


class OrderIn(BaseModel):
    customer_name: str = Field(min_length=1, max_length=80)
    phone: str = Field(min_length=7, max_length=20)
    order_type: Literal["pickup", "delivery"]
    address: str | None = Field(default=None, max_length=300)
    items: list[OrderLineIn] = Field(min_length=1, max_length=30)


class OrderUpdate(BaseModel):
    customer_name: str | None = Field(default=None, min_length=1, max_length=80)
    phone: str | None = Field(default=None, min_length=7, max_length=20)
    order_type: Literal["pickup", "delivery"] | None = None
    address: str | None = Field(default=None, max_length=300)
    items: list[OrderLineIn] | None = Field(default=None, min_length=1, max_length=30)
    status: OrderStatus | None = None


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


class OrderLineOut(BaseModel):
    model_config = {"from_attributes": True}

    item_id: str
    name: str
    unit_price: int
    quantity: int
    size: str | None
    addons: list[str]
    removals: list[str]
    notes: str | None
    line_total: int


class OrderOut(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    customer_name: str
    phone: str
    order_type: str
    address: str | None
    total: int
    status: OrderStatus
    created_at: datetime
    items: list[OrderLineOut]


class TokenOut(BaseModel):
    token: str
    url: str
    room: str
