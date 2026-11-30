import { BarVisualizer } from "@livekit/components-react";
import { Mic, MicOff, PhoneOff, Volume2 } from "lucide-react";
import { STRING_MENU, STRING_VOICE_AGENT } from "../utils/strings";
import {
  AgentStateProps,
  AgentTranscriptProps,
  AudioVisualizerBoxProps,
  CallActionsProps,
  SessionMetaProps,
} from "../utils/types";
import { formatDuration, getAgentStateLabel } from "../utils/utils";

export const SessionMeta = ({
  roomName,
  connectionState,
  isWebRtcConnected,
  elapsed,
}: SessionMetaProps) => (
  <div className="session-meta">
    <span className="room-chip">
      {STRING_VOICE_AGENT.roomPrefix} {roomName}
      {STRING_MENU.separator}
      {isWebRtcConnected
        ? STRING_VOICE_AGENT.webRtcConnected
        : connectionState}
    </span>
    <span className="timer-chip">{formatDuration(elapsed)}</span>
  </div>
);

export const AgentOrb = ({ state }: AgentStateProps) => (
  <div className={`orb-wrapper state-${state}`}>
    <div className="orb-ring" />
    <div className="orb-core">
      <Volume2 className="orb-icon" size={34} />
    </div>
  </div>
);

export const AgentStatusHeader = ({ state }: AgentStateProps) => (
  <div className="agent-title-block">
    <h2>{STRING_VOICE_AGENT.title}</h2>
    <p className="agent-state-pill">
      <span className={`state-dot dot-${state}`} />
      {getAgentStateLabel(state)}
    </p>
  </div>
);

export const AudioVisualizerBox = ({
  state,
  audioTrack,
}: AudioVisualizerBoxProps) => (
  <div className="visualizer-box">
    <BarVisualizer
      state={state}
      barCount={7}
      trackRef={audioTrack}
      className="lk-bar-visualizer"
      options={{ minHeight: 14 }}
    />
  </div>
);

export const AgentTranscript = ({ transcript }: AgentTranscriptProps) => {
  if (!transcript) {
    return null;
  }

  return (
    <div className="transcript-box">
      <p>"{transcript}"</p>
    </div>
  );
};

export const VoiceTips = () => (
  <div className="voice-tips">
    <span>{STRING_VOICE_AGENT.trySayingLabel}</span>
    <div className="tip-chips">
      {STRING_VOICE_AGENT.tips.map((tip) => (
        <span key={tip}>{tip}</span>
      ))}
    </div>
  </div>
);

export const CallActions = ({
  isMicrophoneEnabled,
  onToggleMic,
  onDisconnect,
}: CallActionsProps) => (
  <div className="call-actions">
    <button
      type="button"
      onClick={onToggleMic}
      className={`btn-secondary ${!isMicrophoneEnabled ? "is-muted" : ""}`}
    >
      {isMicrophoneEnabled ? <Mic size={19} /> : <MicOff size={19} />}
      <span>
        {isMicrophoneEnabled
          ? STRING_VOICE_AGENT.muteMic
          : STRING_VOICE_AGENT.unmuteMic}
      </span>
    </button>

    <button type="button" onClick={onDisconnect} className="btn-danger">
      <PhoneOff size={19} />
      <span>{STRING_VOICE_AGENT.endCall}</span>
    </button>
  </div>
);
