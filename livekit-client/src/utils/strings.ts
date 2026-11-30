export const agent_name = "AI Agent";

export const STRING_BRAND = {
  name: "Fast Foodie",
  tagline: "AI Voice Drive-Thru",
} as const;

export const STRING_CURRENCY = {
  code: "PKR",
  formatPrice: (price: number): string => `PKR ${price}`,
  formatAddonPrice: (price: number): string => `+PKR ${price}`,
} as const;

export const STRING_STATUS = {
  connected: `Live with ${agent_name}`,
  connecting: "Connecting...",
  ready: "Assistant Ready",
} as const;

export const STRING_HERO = {
  badge: "Instant Voice Ordering",
  heading: `Talk to ${agent_name} to place or modify your order`,
  subtitle:
    "Order fresh burgers, wraps, crispy sides, or update an existing pending order number — all in a natural voice call.",
  connectingButton: `Connecting to ${agent_name}...`,
  startButton: "Start Voice Order",
  features: [
    "New Pickup & Delivery Orders",
    "Modify Existing Order #",
    "Custom Extras & Removals",
  ],
  featureSeparator: "•",
} as const;

export const STRING_VOICE_AGENT = {
  title: `${agent_name} — AI Order Taker`,
  roomPrefix: "Room:",
  webRtcConnected: "WebRTC Connected",
  unlockAudioLabel: "Click to unlock speaker audio",
  trySayingLabel: "Try saying:",
  tips: [
    '"One Zinger Burger and a large Fries"',
    '"I want to modify my existing order"',
  ],
  muteMic: "Mute Mic",
  unmuteMic: "Unmute Mic",
  endCall: "End Call",
} as const;

export const STRING_VOICE_STATES = {
  listening: `${agent_name} is listening to you...`,
  thinking: `${agent_name} is checking the menu...`,
  speaking: `${agent_name} is speaking...`,
  connecting: `Connecting to ${agent_name}...`,
  waiting: `Waiting for ${agent_name} to join...`,
} as const;

export const STRING_MENU_PANEL_STATES = {
  loading: "loading",
  unavailable: "unavailable",
  ready: "ready",
} as const;

export const STRING_MENU = {
  allCategory: "All",
  liveTitle: "Live Menu",
  title: "Fast Foodie Menu",
  subtitle: `Ask ${agent_name} for any item, size, or extra`,
  loadingSub: "Loading items...",
  loadingBody: "Fetching menu from kitchen...",
  unavailableSub: "Unavailable",
  unavailableBody: (apiUrl: string): string =>
    `Start backend on ${apiUrl} to view the menu.`,
  extrasLabel: "Extras:",
  removalsLabel: "Can remove:",
  separator: " · ",
  commaSeparator: ", ",
} as const;

export const STRING_ERRORS = {
  micApiUnavailable:
    "Microphone API is not available. Open the app on http://localhost:5173 or HTTPS.",
  micOrTokenFailed: "Microphone permission or token request failed.",
  mediaDeviceFailure: (failure?: string): string =>
    `Microphone error (${failure ?? "permission denied"}). Please allow microphone access.`,
  tokenFetchFailed: (status: number): string =>
    `Failed to fetch LiveKit JWT token (${status})`,
  invalidTokenPayload: "Invalid token payload returned from backend",
  menuFetchFailed: (status: number): string =>
    `Failed to fetch menu (${status})`,
  missingApiUrl: "VITE_API_URL is not configured in .env",
} as const;

export const STRING_API = {
  tokenEndpoint: "/token",
  menuEndpoint: "/menu",
  acceptJson: "application/json",
} as const;
