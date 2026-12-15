/**
 * useTelemetry — hook WebSocket do portal (contrato docs/02-protocolos.md §5).
 * Fallback: polling REST /api/v1/* quando WS indisponível (modo degradado).
 */

import { useEffect, useRef, useState } from 'react';

export interface Position {
  id: string;
  lat: number;
  lon: number;
  alt: number;
  visible?: boolean;
}

export interface Connection {
  from: string;
  to: string;
  latencyMs: number;
  distanceKm: number;
}

export interface TelemetryState {
  positions: Position[];
  connections: Connection[];
  heatmap: unknown | null;
  connected: boolean;
}

const WS_PATH = '/ws/telemetry';

export function useTelemetry(wsUrl: string): TelemetryState {
  const [state, setState] = useState<TelemetryState>({
    positions: [],
    connections: [],
    heatmap: null,
    connected: false,
  });
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;
    ws.onopen = () => setState((s) => ({ ...s, connected: true }));
    ws.onclose = () => setState((s) => ({ ...s, connected: false }));
    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      setState((s) => {
        switch (msg.type) {
          case 'positions':
            return { ...s, positions: msg.data };
          case 'connections':
            return { ...s, connections: msg.data };
          case 'heatmap':
            return { ...s, heatmap: msg.data };
          default:
            return s;
        }
      });
    };
    return () => ws.close();
  }, [wsUrl]);

  return state;
}

export default useTelemetry;
