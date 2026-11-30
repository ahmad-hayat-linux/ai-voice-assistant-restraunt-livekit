import { Loader2 } from "lucide-react";
import { API_URL } from "../api";
import { STRING_CURRENCY, STRING_MENU } from "../utils/strings";
import { MenuPanelContentProps } from "../utils/types";
import { formatItemPrice } from "../utils/utils";

export const MenuPanelLoading = () => (
  <aside className="menu-card">
    <div className="menu-header">
      <h3>{STRING_MENU.liveTitle}</h3>
      <span className="menu-sub">{STRING_MENU.loadingSub}</span>
    </div>
    <div className="menu-empty">
      <Loader2 className="spin" size={22} />
      <span>{STRING_MENU.loadingBody}</span>
    </div>
  </aside>
);

export const MenuPanelUnavailable = () => (
  <aside className="menu-card">
    <div className="menu-header">
      <h3>{STRING_MENU.liveTitle}</h3>
      <span className="menu-sub">{STRING_MENU.unavailableSub}</span>
    </div>
    <div className="menu-empty">
      <span>{STRING_MENU.unavailableBody(API_URL)}</span>
    </div>
  </aside>
);

export const MenuPanelContent = ({
  menu,
  activeCategory,
  onSelectCategory,
}: MenuPanelContentProps) => {
  const categories = [STRING_MENU.allCategory, ...menu.categories];
  const visibleItems = menu.items.filter(
    (item) =>
      item.available &&
      (activeCategory === STRING_MENU.allCategory ||
        item.category === activeCategory),
  );

  return (
    <aside className="menu-card">
      <div className="menu-header">
        <div>
          <h3>{STRING_MENU.title}</h3>
          <span className="menu-sub">{STRING_MENU.subtitle}</span>
        </div>
        <span className="currency-badge">{STRING_CURRENCY.code}</span>
      </div>

      <div className="category-tabs">
        {categories.map((cat) => (
          <button
            key={cat}
            type="button"
            onClick={() => onSelectCategory(cat)}
            className={`category-tab ${activeCategory === cat ? "active" : ""}`}
          >
            {cat}
          </button>
        ))}
      </div>

      <div className="menu-list">
        {visibleItems.map((item) => (
          <div key={item.id} className="menu-item">
            <div className="menu-item-top">
              <span className="menu-item-name">{item.name}</span>
              <span className="menu-item-price">{formatItemPrice(item)}</span>
            </div>
            <p className="menu-item-desc">{item.description}</p>
          </div>
        ))}
      </div>

      <div className="menu-footer">
        <div className="extras-row">
          <strong>{STRING_MENU.extrasLabel}</strong>{" "}
          {menu.addons
            .map(
              (a) =>
                `${a.name} (${STRING_CURRENCY.formatAddonPrice(a.price)})`,
            )
            .join(STRING_MENU.separator)}
        </div>
        <div className="extras-row">
          <strong>{STRING_MENU.removalsLabel}</strong>{" "}
          {menu.allowed_removals.join(STRING_MENU.commaSeparator)}
        </div>
      </div>
    </aside>
  );
};
