from datetime import UTC, datetime

from sqlalchemy import JSON, ForeignKey, create_engine
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
    sessionmaker,
)

from app.config import settings

connect_args = (
    {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
)
engine = create_engine(settings.database_url, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    customer_name: Mapped[str]
    phone: Mapped[str]
    order_type: Mapped[str]
    address: Mapped[str | None]
    total: Mapped[int]
    status: Mapped[str] = mapped_column(default="pending")
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC))
    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order", cascade="all, delete-orphan"
    )


class OrderItem(Base):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
    item_id: Mapped[str]
    name: Mapped[str]
    unit_price: Mapped[int]
    quantity: Mapped[int]
    size: Mapped[str | None]
    addons: Mapped[list] = mapped_column(JSON, default=list)
    removals: Mapped[list] = mapped_column(JSON, default=list)
    notes: Mapped[str | None]
    line_total: Mapped[int]
    order: Mapped[Order] = relationship(back_populates="items")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
