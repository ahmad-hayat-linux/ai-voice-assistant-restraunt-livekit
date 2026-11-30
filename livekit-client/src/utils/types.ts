
import {
  AgentState,
  TrackReferenceOrPlaceholder,
} from "@livekit/components-react";
import { ConnectionState } from "livekit-client";
import { STRING_MENU_PANEL_STATES } from "./strings";

export type CallStatus = "idle" | "connecting" | "connected" | "error";

export interface TokenResponse {
  token: string;
  url: string;
  room: string;
}

export interface MenuSize {
  name: string;
  price: number;
}

export interface MenuItem {
  id: string;
  name: string;
  category: string;
  price?: number;
  sizes?: MenuSize[];
  description: string;
  available: boolean;
}

export interface MenuAddon {
  id: string;
  name: string;
  price: number;
}

export interface MenuData {
  restaurant: string;
  currency: string;
  categories: string[];
  items: MenuItem[];
  addons: MenuAddon[];
  allowed_removals: string[];
}

export interface VoiceSessionProps {
  roomName: string;
  onEndCall: () => void;
}

export interface MenuPanelProps {
  menu: MenuData | null;
  loading: boolean;
}

export type MenuPanelState =
  (typeof STRING_MENU_PANEL_STATES)[keyof typeof STRING_MENU_PANEL_STATES];

export interface MenuPanelContentProps {
  menu: MenuData;
  activeCategory: string;
  onSelectCategory: (category: string) => void;
}

export interface SessionMetaProps {
  roomName: string;
  connectionState: ConnectionState;
  isWebRtcConnected: boolean;
  elapsed: number;
}

export interface AgentStateProps {
  state: AgentState;
}

export interface AudioVisualizerBoxProps {
  state: AgentState;
  audioTrack?: TrackReferenceOrPlaceholder;
}

export interface AgentTranscriptProps {
  transcript: string | null;
}

export interface CallActionsProps {
  isMicrophoneEnabled: boolean;
  onToggleMic: () => void;
  onDisconnect: () => void;
}

export interface TopNavProps {
  status: CallStatus;
}

export interface IdleHeroProps {
  status: CallStatus;
  errorMessage: string | null;
  onStartCall: () => void;
}
