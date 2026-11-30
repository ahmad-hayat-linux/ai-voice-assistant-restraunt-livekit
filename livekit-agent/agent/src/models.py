"""Data models: menu index, cart lines, cart and order state. No LiveKit/HTTP imports."""

from dataclasses import dataclass, field

from exceptions import MenuLookupError
from utility import _match, _norm


class MenuIndex:
    def __init__(self, data: dict) -> None:
        self.restaurant: str = data.get("restaurant", "Fast Foodie")
        self.categories: list[str] = data["categories"]
        self.items = [i for i in data["items"] if i.get("available", True)]
        self.unavailable = [i for i in data["items"] if not i.get("available", True)]
        self.addons: list[dict] = data["addons"]
        self.removals: list[str] = data["allowed_removals"]

    def find_item(self, name: str) -> dict:
        try:
            return _match(name, [(i["name"], i) for i in self.items], "menu item")
        except MenuLookupError:
            for item in self.unavailable:
                if _norm(item["name"]) == _norm(name):
                    raise MenuLookupError(f"{item['name']} is not available right now.")
            raise

    def find_size(self, item: dict, size: str | None) -> dict | None:
        sizes = item.get("sizes")
        if not sizes:
            return None
        names = " or ".join(s["name"] for s in sizes)
        if not size:
            raise MenuLookupError(
                f"{item['name']} comes in {names}. Ask the customer which size they want."
            )
        return _match(size, [(s["name"], s) for s in sizes], f"{item['name']} size")

    def find_addon(self, name: str) -> dict:
        return _match(name, [(a["name"], a) for a in self.addons], "extra")

    def find_removal(self, name: str) -> str:
        try:
            return _match(name, [(r, r) for r in self.removals], "ingredient")
        except MenuLookupError:
            raise MenuLookupError(
                f"'{name}' cannot be removed. Only these can be left out: {', '.join(self.removals)}."
            )

    def prompt_text(self) -> str:
        lines = []
        for category in self.categories:
            in_cat = [i for i in self.items if i["category"] == category]
            if not in_cat:
                continue
            lines.append(f"{category}:")
            for i in in_cat:
                sizes = i.get("sizes")
                price = (
                    "sizes "
                    + ", ".join(f"{s['name']} {s['price']}" for s in sizes)
                    + " rupees"
                    if sizes
                    else f"{i['price']} rupees"
                )
                lines.append(f"- {i['name']}: {price}. {i['description']}.")
        lines.append(
            "Extras: "
            + ", ".join(f"{a['name']} ({a['price']} rupees)" for a in self.addons)
        )
        lines.append("Can be left out on request: " + ", ".join(self.removals))
        return "\n".join(lines)

    def item_names(self) -> list[str]:
        return [i["name"] for i in self.items]

    def line_from_db(self, row: dict) -> "CartLine":
        """Rebuild a cart line from a stored order line (GET /orders/{id} item).

        The DB stores addon *names* and the size name; map them back to menu objects.
        Raises MenuLookupError if the item/size/addon is no longer sellable.
        """
        item = next((i for i in self.items if i["id"] == row["item_id"]), None)
        if item is None:
            raise MenuLookupError(
                f"{row.get('name', 'An item')} is not available right now."
            )

        size = None
        if item.get("sizes"):
            wanted = row.get("size") or item["sizes"][0]["name"]
            size = next((s for s in item["sizes"] if s["name"] == wanted), None)
            if size is None:
                raise MenuLookupError(
                    f"{item['name']} size {wanted} is no longer offered."
                )

        by_name = {a["name"]: a for a in self.addons}
        addons = []
        for name in row.get("addons") or []:
            if name not in by_name:
                raise MenuLookupError(f"Extra {name} is no longer offered.")
            addons.append(by_name[name])

        return CartLine(
            item=item,
            quantity=row["quantity"],
            size=size,
            addons=addons,
            removals=list(row.get("removals") or []),
            notes=row.get("notes"),
        )


@dataclass
class CartLine:
    item: dict
    quantity: int
    size: dict | None = None
    addons: list[dict] = field(default_factory=list)
    removals: list[str] = field(default_factory=list)
    notes: str | None = None

    @property
    def unit_price(self) -> int:
        base = self.size["price"] if self.size else self.item["price"]
        return base + sum(a["price"] for a in self.addons)

    @property
    def line_total(self) -> int:
        return self.unit_price * self.quantity

    def spoken(self) -> str:
        size = f"{self.size['name']} " if self.size else ""
        parts = [f"{self.quantity} {size}{self.item['name']}"]
        if self.addons:
            parts.append("with " + ", ".join(a["name"].lower() for a in self.addons))
        if self.removals:
            parts.append("without " + ", ".join(self.removals))
        if self.notes:
            parts.append(f"note: {self.notes}")
        return " ".join(parts)

    def payload(self) -> dict:
        return {
            "item_id": self.item["id"],
            "quantity": self.quantity,
            "size": self.size["name"] if self.size else None,
            "addons": [a["id"] for a in self.addons],
            "removals": self.removals,
            "notes": self.notes,
        }


@dataclass
class Cart:
    lines: list[CartLine] = field(default_factory=list)

    @property
    def total(self) -> int:
        return sum(line.line_total for line in self.lines)

    def add(self, line: CartLine) -> None:
        self.lines.append(line)

    def remove_item(self, item_id: str) -> int:
        before = len(self.lines)
        self.lines = [l for l in self.lines if l.item["id"] != item_id]
        return before - len(self.lines)

    def summary(self) -> str:
        if not self.lines:
            return "The order is empty."
        rows = [f"{l.spoken()}: {l.line_total} rupees" for l in self.lines]
        return "; ".join(rows) + f". Total: {self.total} rupees."

    def payload_items(self) -> list[dict]:
        return [l.payload() for l in self.lines]

    def clear(self) -> None:
        self.lines.clear()


@dataclass
class OrderState:
    cart: Cart = field(default_factory=Cart)
    # set when an existing (pending) order was loaded from the DB via lookup_order
    existing_order_id: int | None = None

    def load_existing(self, order_id: int, lines: list[CartLine]) -> None:
        self.cart.clear()
        self.cart.lines.extend(lines)
        self.existing_order_id = order_id

    def reset(self) -> None:
        self.cart.clear()
        self.existing_order_id = None
