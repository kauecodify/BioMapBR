# biomapsatweb-portal

Portal web do BioMapSatWeb (React + TypeScript + Vite + CesiumJS). Instância whitelabel AGU em
`whitelabel/AGU/` (tema, perfis e configuração).

## Execução (desenvolvimento)

```bash
npm install
npm run dev            # servidor Vite local
```

Em produção: build `npm run build` servido por infraestrutura nacional (BRLIA), com **tiles
self-hosted** em `/tiles/brasil/` — nenhum token de nuvem estrangeiro (ex.: Ion), nenhum CDN externo.

## Camadas do COP

- `orbital` — satélites e enlaces ISL coloridos por latência (< 20 ms verde, < 100 ms âmbar, ≥ vermelho)
- `sensores` — SABER, OTH, XSIS, ATENA, Monuv, AIS/IoT
- `alertas` — drones, embarcações, garimpo, incêndios
- `soberania` — rotas permitidas, geo-fences, status do guard
- `auditoria` — trilha de decisões e acessos (perfil AUDITOR_STF_MPF / CONSULTOR_JURIDICO_AGU)

## Acessibilidade e i18n

WCAG 2.1 AA; idiomas pt-BR (padrão), en, es via `brand.locale_default`.
