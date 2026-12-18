import { useEffect, useState } from "react";
import { getJson } from "../api.js";

const LABELS = {
  checking: "Checking API",
  connected: "API connected",
  unreachable: "API not reachable",
};

// Asks GET /api/health once on mount (BR2.2). The dot is decoration; the text is the signal.
export default function ApiBadge() {
  const [state, setState] = useState("checking");

  useEffect(() => {
    let active = true;
    getJson("/api/health")
      .then((body) => body?.status === "ok")
      .catch(() => false)
      .then((isConnected) => {
        if (active) setState(isConnected ? "connected" : "unreachable");
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <span className={`badge badge-${state}`} role="status" data-testid="api-badge">
      <span className="badge-dot" aria-hidden="true" />
      {LABELS[state]}
    </span>
  );
}
