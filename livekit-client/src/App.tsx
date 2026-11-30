import { useEffect, useState } from "react";
import { LiveKitRoom, RoomAudioRenderer } from "@livekit/components-react";
import { fetchLiveKitToken, fetchMenu } from "./api";
import { IdleHero, TopNav } from "./components/app_components";
import MenuPanel from "./ui/menu_panel";
import VoiceAgent from "./ui/voice_agent";
import { STRING_ERRORS } from "./utils/strings";
import { CallStatus, MenuData, TokenResponse } from "./utils/types";

const App = () => {
  const [status, setStatus] = useState<CallStatus>("idle");
  const [sessionData, setSessionData] = useState<TokenResponse | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [menu, setMenu] = useState<MenuData | null>(null);
  const [menuLoading, setMenuLoading] = useState<boolean>(true);

  useEffect(() => {
    const loadMenu = async () => {
      try {
        const data = await fetchMenu();
        setMenu(data);
      } catch {
        setMenu(null);
      } finally {
        setMenuLoading(false);
      }
    };
    loadMenu();
  }, []);

  const handleStartCall = async () => {
    setStatus("connecting");
    setErrorMessage(null);
    try {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        throw new Error(STRING_ERRORS.micApiUnavailable);
      }
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      stream.getTracks().forEach((track) => track.stop());

      const tokenData = await fetchLiveKitToken();
      setSessionData(tokenData);
      setStatus("connected");
    } catch (err) {
      const message =
        err instanceof Error ? err.message : STRING_ERRORS.micOrTokenFailed;
      setErrorMessage(message);
      setStatus("error");
    }
  };

  const handleEndCall = () => {
    setSessionData(null);
    setStatus("idle");
  };

  return (
    <div className="page-shell">
      <TopNav status={status} />
      <main className="content-grid">
        <section className="assistant-card">
          {status === "connected" && sessionData ? (
            <LiveKitRoom
              serverUrl={sessionData.url}
              token={sessionData.token}
              connect={true}
              audio={true}
              video={false}
              onMediaDeviceFailure={(failure) => {
                setErrorMessage(STRING_ERRORS.mediaDeviceFailure(failure));
              }}
              onDisconnected={() => {
                handleEndCall();
              }}
              onError={(err) => {
                setErrorMessage(err.message);
                setStatus("error");
              }}
            >
              <VoiceAgent
                roomName={sessionData.room}
                onEndCall={handleEndCall}
              />
              <RoomAudioRenderer />
            </LiveKitRoom>
          ) : (
            <IdleHero
              status={status}
              errorMessage={errorMessage}
              onStartCall={handleStartCall}
            />
          )}
        </section>

        <MenuPanel menu={menu} loading={menuLoading} />
      </main>
    </div>
  );
};

export default App;
