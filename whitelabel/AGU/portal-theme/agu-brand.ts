/**
 * Tema AGU para o biomapsatweb-portal (instância whitelabel).
 * Consumido pelo portal via VITE_BRAND_CONFIG — nenhum asset de CDN externa.
 */

export const AGU_BRAND = {
  org: 'Advocacia-Geral da União',
  orgShort: 'AGU',
  productName: 'BioMapSatWeb — AGU',
  colors: {
    primary: '#0B3C5D',
    secondary: '#1D5B8C',
    accent: '#D4A017',
    background: '#F5F7FA',
    alertHigh: '#C0392B',
    alertMedium: '#E67E22',
    linkOk: '#27AE60',
  },
  latencyScale: [
    { max: 20, color: '#27AE60', label: '< 20 ms (LEO ISL)' },
    { max: 100, color: '#E67E22', label: '< 100 ms (GEO)' },
    { max: Infinity, color: '#C0392B', label: '≥ 100 ms' },
  ],
  profiles: [
    'OPERADOR_C2',
    'ANALISTA',
    'GESTOR',
    'CONSULTOR_JURIDICO_AGU',
    'AUDITOR_STF_MPF',
    'PARCEIRO_INTERNACIONAL',
  ],
  footer:
    'Instância whitelabel AGU · BioMapSatWeb · Execução e dados exclusivamente sob jurisdição brasileira',
} as const;

export type AguBrand = typeof AGU_BRAND;

export function latencyColor(latencyMs: number): string {
  const entry = AGU_BRAND.latencyScale.find((s) => latencyMs < s.max);
  return entry ? entry.color : AGU_BRAND.colors.alertHigh;
}
