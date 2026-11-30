import { Fragment } from "react";
import {
  AlertCircle,
  Loader2,
  PhoneCall,
  Sparkles,
  UtensilsCrossed,
} from "lucide-react";
import {
  STRING_BRAND,
  STRING_HERO,
  STRING_STATUS,
} from "../utils/strings";
import { IdleHeroProps, TopNavProps } from "../utils/types";

export const TopNav = ({ status }: TopNavProps) => (
  <header className="top-nav">
    <div className="brand">
      <div className="brand-icon">
        <UtensilsCrossed size={20} />
      </div>
      <div>
        <span className="brand-name">{STRING_BRAND.name}</span>
        <span className="brand-tagline">{STRING_BRAND.tagline}</span>
      </div>
    </div>

    <div className={`status-badge status-${status}`}>
      <span className="status-indicator" />
      <span>
        {status === "connected"
          ? STRING_STATUS.connected
          : status === "connecting"
            ? STRING_STATUS.connecting
            : STRING_STATUS.ready}
      </span>
    </div>
  </header>
);

export const IdleHero = ({
  status,
  errorMessage,
  onStartCall,
}: IdleHeroProps) => (
  <div className="idle-hero">
    <div className="hero-badge">
      <Sparkles size={15} />
      <span>{STRING_HERO.badge}</span>
    </div>

    <div className="idle-orb">
      <PhoneCall size={34} />
    </div>

    <h1>{STRING_HERO.heading}</h1>
    <p className="hero-subtitle">{STRING_HERO.subtitle}</p>

    {errorMessage && (
      <div className="error-banner">
        <AlertCircle size={18} />
        <span>{errorMessage}</span>
      </div>
    )}

    <button
      type="button"
      className="btn-primary"
      onClick={onStartCall}
      disabled={status === "connecting"}
    >
      {status === "connecting" ? (
        <>
          <Loader2 className="spin" size={20} />
          <span>{STRING_HERO.connectingButton}</span>
        </>
      ) : (
        <>
          <PhoneCall size={20} />
          <span>{STRING_HERO.startButton}</span>
        </>
      )}
    </button>

    <div className="feature-pills">
      {STRING_HERO.features.map((feature, index) => (
        <Fragment key={feature}>
          {index > 0 && <span>{STRING_HERO.featureSeparator}</span>}
          <span>{feature}</span>
        </Fragment>
      ))}
    </div>
  </div>
);
