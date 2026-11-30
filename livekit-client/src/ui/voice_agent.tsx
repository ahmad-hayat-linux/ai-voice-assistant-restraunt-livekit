import { useEffect, useState } from "react";
import {
  StartAudio,
  useConnectionState,
  useLocalParticipant,
  useRoomContext,
  useVoiceAssistant,
} from "@livekit/components-react";
import { ConnectionState } from "livekit-client";
import {
  AgentOrb,
  AgentStatusHeader,
  AgentTranscript,
  AudioVisualizerBox,
  CallActions,
  SessionMeta,
  VoiceTips,
} from "../components/agent_ui_modules";
import { STRING_VOICE_AGENT } from "../utils/strings";
import { VoiceSessionProps } from "../utils/types";

const VoiceAgent = ({ roomName, onEndCall }: VoiceSessionProps) => {
  const room = useRoomContext();
  const connectionState = useConnectionState();
  const { state, audioTrack, agentTranscriptions } = useVoiceAssistant();
  const { isMicrophoneEnabled, localParticipant } = useLocalParticipant();
  const [elapsed, setElapsed] = useState<number>(0);

  useEffect(() => {
    const timer = window.setInterval(() => {
      setElapsed((prev) => prev + 1);
    }, 1000);
    return () => window.clearInterval(timer);
  }, []);

  const handleToggleMic = async () => {
    await localParticipant.setMicrophoneEnabled(!isMicrophoneEnabled);
  };

  const handleDisconnectClick = async () => {
    await room.disconnect();
    onEndCall();
  };

  const isWebRtcConnected = connectionState === ConnectionState.Connected;
  const latestTranscript =
    agentTranscriptions && agentTranscriptions.length > 0
      ? agentTranscriptions[agentTranscriptions.length - 1]?.text ?? null
      : null;

  return (
    <div className="voice-session">
      <SessionMeta
        roomName={roomName}
        connectionState={connectionState}
        isWebRtcConnected={isWebRtcConnected}
        elapsed={elapsed}
      />

      <StartAudio
        label={STRING_VOICE_AGENT.unlockAudioLabel}
        className="btn-secondary"
      />

      <AgentOrb state={state} />
      <AgentStatusHeader state={state} />
      <AudioVisualizerBox state={state} audioTrack={audioTrack} />
      <AgentTranscript transcript={latestTranscript} />
      <VoiceTips />

      <CallActions
        isMicrophoneEnabled={isMicrophoneEnabled}
        onToggleMic={handleToggleMic}
        onDisconnect={handleDisconnectClick}
      />
    </div>
  );
};

export default VoiceAgent;
