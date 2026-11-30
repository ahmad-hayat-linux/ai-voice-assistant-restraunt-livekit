from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import Order, OrderItem, get_db
from app.menu_service import menu
from app.schemas import (
    OrderIn,
    OrderLineIn,
    OrderOut,
    OrderStatus,
    OrderStatusUpdate,
    OrderUpdate,
)
from app.security import require_agent_key

router = APIRouter(
    prefix="/orders", tags=["orders"], dependencies=[Depends(require_agent_key)]
)


def price_line(line: OrderLineIn) -> OrderItem:
    """Validate one line against the menu and compute its price. Prices never come from the client."""
    item = menu.items.get(line.item_id)
    if item is None:
        raise HTTPException(422, f"Unknown item: {line.item_id}")
    if not item["available"]:
        raise HTTPException(422, f"{item['name']} is not available right now")

    unit = item["price"]
    size = line.size
    sizes = item.get("sizes")
    if sizes:
        size = size or sizes[0]["name"]
        match = next((s for s in sizes if s["name"] == size), None)
        if match is None:
            valid = ", ".join(s["name"] for s in sizes)
            raise HTTPException(422, f"{item['name']} sizes: {valid}")
        unit = match["price"]
    elif size:
        raise HTTPException(422, f"{item['name']} has no sizes")

    addon_names = []
    for addon_id in line.addons:
        addon = menu.addons.get(addon_id)
        if addon is None:
            raise HTTPException(422, f"Unknown addon: {addon_id}")
        unit += addon["price"]
        addon_names.append(addon["name"])

    for removal in line.removals:
        if removal not in menu.removals:
            raise HTTPException(422, f"Cannot remove: {removal}")

    return OrderItem(
        item_id=item["id"],
        name=item["name"],
        unit_price=unit,
        quantity=line.quantity,
        size=size,
        addons=addon_names,
        removals=line.removals,
        notes=line.notes,
        line_total=unit * line.quantity,
    )


@router.post("", response_model=OrderOut, status_code=201)
def create_order(payload: OrderIn, db: Session = Depends(get_db)):
    if payload.order_type == "delivery" and not payload.address:
        raise HTTPException(422, "Address is required for delivery")

    lines = [price_line(line) for line in payload.items]
    order = Order(
        customer_name=payload.customer_name,
        phone=payload.phone,
        order_type=payload.order_type,
        address=payload.address,
        total=sum(line.line_total for line in lines),
        items=lines,
        status="pending",
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@router.get("", response_model=list[OrderOut])
def list_orders(status: OrderStatus | None = None, db: Session = Depends(get_db)):
    query = select(Order).options(selectinload(Order.items)).order_by(Order.id.desc())
    if status is not None:
        query = query.where(Order.status == status)
    return db.scalars(query).all()


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.scalar(
        select(Order).options(selectinload(Order.items)).where(Order.id == order_id)
    )
    if order is None:
        raise HTTPException(404, "Order not found")
    return order


@router.patch("/{order_id}", response_model=OrderOut)
def update_order(order_id: int, payload: OrderUpdate, db: Session = Depends(get_db)):
    order = db.scalar(
        select(Order).options(selectinload(Order.items)).where(Order.id == order_id)
    )
    if order is None:
        raise HTTPException(404, "Order not found")

    if order.status != "pending":
        raise HTTPException(
            400,
            f"Order #{order_id} is '{order.status}' and cannot be modified. Only pending orders can be changed.",
        )

    fields = payload.model_fields_set
    for field in ("customer_name", "phone", "order_type", "status"):
        if field in fields and getattr(payload, field) is None:
            raise HTTPException(422, f"{field} cannot be null")
    if "items" in fields and payload.items is None:
        raise HTTPException(422, "items cannot be null")

    order_type = payload.order_type if "order_type" in fields else order.order_type
    address = payload.address if "address" in fields else order.address
    if order_type == "delivery" and not address:
        raise HTTPException(422, "Address is required for delivery")

    lines = (
        [price_line(line) for line in payload.items]
        if payload.items is not None
        else None
    )
    for field in ("customer_name", "phone", "order_type", "address", "status"):
        if field in fields:
            setattr(order, field, getattr(payload, field))
    if lines is not None:
        order.items = lines
        order.total = sum(line.line_total for line in lines)

    db.commit()
    db.refresh(order)
    return order


@router.patch("/{order_id}/status", response_model=OrderOut)
def update_order_status(
    order_id: int, payload: OrderStatusUpdate, db: Session = Depends(get_db)
):
    order = db.scalar(
        select(Order).options(selectinload(Order.items)).where(Order.id == order_id)
    )
    if order is None:
        raise HTTPException(404, "Order not found")

    order.status = payload.status
    db.commit()
    db.refresh(order)
    return order


@router.post("/{order_id}/cancel", response_model=OrderOut)
def cancel_order(order_id: int, db: Session = Depends(get_db)):
    order = db.scalar(
        select(Order).options(selectinload(Order.items)).where(Order.id == order_id)
    )
    if order is None:
        raise HTTPException(404, "Order not found")

    if order.status != "pending":
        raise HTTPException(
            400,
            f"Order #{order_id} is '{order.status}' and cannot be cancelled. Only pending orders can be changed.",
        )

    order.status = "cancelled"
    db.commit()
    db.refresh(order)
    return order
