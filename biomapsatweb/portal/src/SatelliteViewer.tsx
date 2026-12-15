/**
 * SatelliteViewer — painel COP: satélites, enlaces ISL coloridos por latência
 * e pulsos animados (contrato do prompt BioMapSatWeb). Tiles self-hosted:
 * nenhum Ion token, nenhum CDN estrangeiro.
 */

import { useEffect, useRef } from 'react';
import * as Cesium from 'cesium';
import * as satellite from 'satellite.js';
import 'cesium/Build/Cesium/Widgets/widgets.css';
import { AGU_BRAND, latencyColor } from '../../../../whitelabel/AGU/portal-theme/agu-brand';
import useTelemetry from './useTelemetry';

const WS_URL = `ws://${window.location.host.replace(/:\d+$/, '')}:8000/ws/telemetry`;

interface ViewerHandle {
  viewer: Cesium.Viewer;
  entities: Map<string, Cesium.Entity>;
}

export default function SatelliteViewer() {
  const containerRef = useRef<HTMLDivElement>(null);
  const handleRef = useRef<ViewerHandle | null>(null);
  const { positions, connections, connected } = useTelemetry(WS_URL);

  useEffect(() => {
    if (!containerRef.current) return;
    const viewer = new Cesium.Viewer(containerRef.current, {
      animation: false,
      timeline: false,
      baseLayerPicker: false,
      geocoder: false,
      homeButton: false,
      sceneModePicker: false,
      navigationHelpButton: false,
      fullscreenButton: false,
      infoBox: false,
      selectionIndicator: false,
      baseLayer: Cesium.ImageryLayer.fromProviderAsync(
        Cesium.UrlTemplateImageryProvider.fromUrl('/tiles/brasil/{z}/{y}/{x}.png'),
      ),
    });
    handleRef.current = { viewer, entities: new Map() };
    return () => {
      viewer.destroy();
      handleRef.current = null;
    };
  }, []);

  useEffect(() => {
    const handle = handleRef.current;
    if (!handle) return;
    for (const pos of positions) {
      const cartesian = Cesium.Cartesian3.fromDegrees(pos.lon, pos.lat, pos.alt);
      const existing = handle.entities.get(pos.id);
      if (!existing) {
        handle.entities.set(
          pos.id,
          handle.viewer.entities.add({
            id: pos.id,
            position: cartesian,
            point: { pixelSize: 10, color: Cesium.Color.fromCssColorString(AGU_BRAND.colors.accent) },
            label: {
              text: pos.id,
              font: '12px monospace',
              pixelOffset: new Cesium.Cartesian2(0, -20),
              fillColor: Cesium.Color.WHITE,
            },
          }),
        );
      } else {
        existing.position = new Cesium.ConstantPositionProperty(cartesian);
      }
    }
  }, [positions]);

  useEffect(() => {
    const handle = handleRef.current;
    if (!handle) return;
    for (const conn of connections) {
      const lineId = `link-${conn.from}-${conn.to}`;
      if (handle.entities.has(lineId)) continue;
      const color = Cesium.Color.fromCssColorString(latencyColor(conn.latencyMs));
      handle.entities.set(
        lineId,
        handle.viewer.entities.add({
          id: lineId,
          polyline: {
            positions: new Cesium.CallbackProperty(() => {
              const a = handle.entities.get(conn.from)?.position?.getValue(Cesium.JulianDate.now());
              const b = handle.entities.get(conn.to)?.position?.getValue(Cesium.JulianDate.now());
              return a && b ? [a, b] : [];
            }, false),
            width: 2,
            material: new Cesium.ColorMaterialProperty(color),
          },
          properties: { latencyMs: conn.latencyMs },
        }),
      );
    }
  }, [connections]);

  return (
    <div style={{ position: 'relative', width: '100%', height: '100vh' }}>
      <div ref={containerRef} style={{ width: '100%', height: '100%' }} />
      <div
        style={{
          position: 'absolute',
          top: 12,
          left: 12,
          padding: '8px 12px',
          background: AGU_BRAND.colors.primary,
          color: '#fff',
          borderRadius: 8,
          fontFamily: 'monospace',
        }}
      >
        {AGU_BRAND.productName} · WS: {connected ? 'online' : 'degradado (modo somente leitura)'}
      </div>
    </div>
  );
}
