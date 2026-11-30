import json
from pathlib import Path

MENU_PATH = Path(__file__).resolve().parent.parent / "data" / "menu.json"


class Menu:
    def __init__(self, path: Path) -> None:
        self.data = json.loads(path.read_text(encoding="utf-8"))
        self.items = {i["id"]: i for i in self.data["items"]}
        self.addons = {a["id"]: a for a in self.data["addons"]}
        self.removals = set(self.data["allowed_removals"])


menu = Menu(MENU_PATH)
