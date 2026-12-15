# 06 — Roadmap e Riscos

## 1. Roadmap

### Fase 1 — Piloto (0–6 meses)
- Guard + ledger + PKI de referência; core com roteamento geo-consciente sobre DTN (referência Python).
- Piloto: SGDC + 1 sensor (SABER) + 1 C2 (Torch-X) + portal MVP (COP básico, WS).
- Simulador GEO+LEO validando rotas Manaus↔Brasília e bloqueio de rotas estrangeiras.
- **Marcos:** pacote BSW v1 congelado; primeira âncora Merkle verificada por auditor externo.

### Fase 2 — Expansão (6–18 meses)
- LEO nacional/CBERS; todos os sensores (doc 04); fusion-svc em produção; cooperação Índia (IoT/AIS).
- Portal completo: dashboards KPI, auditoria STF/MPF, exportação assinada PQC.
- Core de alta performance (Rust) para nós de roteamento; edge embarcado (C/Python).
- **Marcos:** 10.000 nós simulados; disponibilidade 99,9% no C2; auditoria judicial em operação.

### Fase 3 — Operação plena (18–36 meses)
- ISL óptico em produção; Mercosul; API pública de parceiros; certificação e auditoria contínua.
- **Marcos:** operação 24/7 por instituições brasileiras; zero dependência operacional estrangeira.

## 2. Matriz de riscos

| # | Risco | Prob. | Impacto | Mitigação |
|---|---|---|---|---|
| 1 | Atraso na constelação LEO nacional | Alta | Médio | Piloto GEO-first (SGDC); simulador prepara roteamento LEO; parcerias soberanas (Índia/Mercosul) |
| 2 | Desempenho PQC em enlaces de baixa taxa | Média | Médio | Negociação de cifradores; fallback ECC/AES com janela temporal definida; aceleração por hardware |
| 3 | Tentativa real de exfiltração por rota estrangeira | Média | Alto | Guard hard-block por salto; ledger com evidência; resposta a incidentes (doc 03) |
| 4 | Jamming em região de fronteira | Média | Alto | Detecção de anomalia; fallback ISL óptico/DTN; diversificação de bandas |
| 5 | Dependência de fornecedor único (sensores) | Média | Médio | Diversificação de EEDs; adaptadores por contrato comum; código aberto |
| 6 | Custos de infraestrutura soberana | Média | Médio | Reuso BRLIA (NATS/Postgres/K8s); open source; fases incrementais |
| 7 | Complexidade jurídica (LGPD/auditoria) | Média | Alto | Governança com MPF/STF desde a Fase 1; privacy by design; logs imutáveis |
| 8 | Migração quântica quebrando compatibilidade | Baixa | Médio | Versionamento do pacote BSW; dual-stack PQC+clássico durante transição |
| 9 | Vulnerabilidades em dependências | Alta | Alto | SBOM; espelho nacional; atualização controlada; multicast seletivo de patches |
| 10 | Perda de estação terrena (desastre/sabotagem) | Baixa | Alto | Rédundância (Alcântara/Cuiabá/Santa Maria); âncoras Merkle replicadas; DTN |

## 3. Critérios de sucesso (programa)

- Latência Manaus↔Brasília < 15 ms (LEO ISL) e < 100 ms (GEO) para classe C2.
- Zero violações de geo-fence não detectadas em auditorias trimestrais.
- 100% das decisões de roteamento reconstituíveis a partir do ledger.
- Portal WCAG 2.1 AA em pt-BR/en/es, sem recursos carregados de infraestrutura estrangeira.
