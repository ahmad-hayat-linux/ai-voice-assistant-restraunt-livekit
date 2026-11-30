import { useState } from "react";
import {
  MenuPanelContent,
  MenuPanelLoading,
  MenuPanelUnavailable,
} from "../components/menu_states";
import { STRING_MENU, STRING_MENU_PANEL_STATES } from "../utils/strings";
import { MenuPanelProps, MenuPanelState } from "../utils/types";

const MenuPanel = ({ menu, loading }: MenuPanelProps) => {
  const [activeCategory, setActiveCategory] = useState<string>(
    STRING_MENU.allCategory,
  );

  const panelState: MenuPanelState = loading
    ? STRING_MENU_PANEL_STATES.loading
    : !menu
      ? STRING_MENU_PANEL_STATES.unavailable
      : STRING_MENU_PANEL_STATES.ready;

  switch (panelState) {
    case STRING_MENU_PANEL_STATES.loading:
      return <MenuPanelLoading />;
    case STRING_MENU_PANEL_STATES.unavailable:
      return <MenuPanelUnavailable />;
    case STRING_MENU_PANEL_STATES.ready:
      return (
        <MenuPanelContent
          menu={menu!}
          activeCategory={activeCategory}
          onSelectCategory={setActiveCategory}
        />
      );
  }
};

export default MenuPanel;
