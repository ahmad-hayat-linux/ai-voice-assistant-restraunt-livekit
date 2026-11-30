import {
  STRING_CURRENCY,
  STRING_MENU,
  STRING_VOICE_STATES,
} from "./strings";
import { MenuItem } from "./types";

export const formatItemPrice = (item: MenuItem): string => {
  if (item.sizes && item.sizes.length > 0) {
    return item.sizes
      .map((s) => `${s.name}: ${STRING_CURRENCY.formatPrice(s.price)}`)
      .join(STRING_MENU.separator);
  }
  return STRING_CURRENCY.formatPrice(item.price ?? 0);
};

export const formatDuration = (seconds: number): string => {
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
};

export const getAgentStateLabel = (state: string): string => {
  switch (state) {
    case "listening":
      return STRING_VOICE_STATES.listening;
    case "thinking":
      return STRING_VOICE_STATES.thinking;
    case "speaking":
      return STRING_VOICE_STATES.speaking;
    case "connecting":
      return STRING_VOICE_STATES.connecting;
    default:
      return STRING_VOICE_STATES.waiting;
  }
};
