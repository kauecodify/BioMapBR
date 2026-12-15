import { useState } from 'react';
import SatelliteViewer from './SatelliteViewer';
import { AGU_BRAND } from '../../../../whitelabel/AGU/portal-theme/agu-brand';

type Layer = 'orbital' | 'sensores' | 'alertas' | 'soberania' | 'auditoria';

const LAYERS: Layer[] = ['orbital', 'sensores', 'alertas', 'soberania', 'auditoria'];

export default function App() {
  const [activeLayers, setActiveLayers] = useState<Set<Layer>>(new Set(['orbital']));

  const toggle = (layer: Layer) => {
    setActiveLayers((prev) => {
      const next = new Set(prev);
      if (next.has(layer)) next.delete(layer);
      else next.add(layer);
      return next;
    });
  };

  return (
    <div style={{ display: 'flex', height: '100vh' }}>
      <nav
        style={{
          width: 240,
          background: AGU_BRAND.colors.primary,
          color: '#fff',
          padding: 16,
          fontFamily: 'sans-serif',
        }}
      >
        <h2 style={{ fontSize: 16 }}>{AGU_BRAND.productName}</h2>
        <ul style={{ listStyle: 'none', padding: 0 }}>
          {LAYERS.map((layer) => (
            <li key={layer} style={{ margin: '8px 0' }}>
              <label>
                <input
                  type="checkbox"
                  checked={activeLayers.has(layer)}
                  onChange={() => toggle(layer)}
                />{' '}
                Camada {layer}
              </label>
            </li>
          ))}
        </ul>
        <footer style={{ marginTop: 24, fontSize: 11, color: AGU_BRAND.colors.accent }}>
          {AGU_BRAND.footer}
        </footer>
      </nav>
      <main style={{ flex: 1 }}>
        <SatelliteViewer />
      </main>
    </div>
  );
}
