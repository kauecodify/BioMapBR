# 01 — Arquitetura de Referência (BioMapSatWeb)

## 1. Diagrama de blocos

```mermaid
flowchart TB
    subgraph Portal["CAMADA DE APLICAÇÃO WEB — biomapsatweb-portal"]
        COP[Painel COP: globo 3D + mapa Amazônia]
        DASH[Dashboards KPI]
        AUD[Auditoria STF/MPF]
        PARC[API parceiros — somente status/auditoria]
    end
    subgraph API["CAMADA DE SERVIÇOS — biomapsatweb-api"]
        BFF[API Gateway BFF — REST/gRPC/WS]
        FUS[biomapsatweb-fusion]
        ALRT[Serviço de alertas]
    end
    subgraph CORE["CAMADA DE ROTEAMENTO E TRANSPORTE — biomapsatweb-core"]
        RT[DTN BPv7 + roteador geo-consciente + QoS + multicast]
    end
    subgraph SEC["CAMADA DE SEGURANÇA E SOBERANIA"]
        GUARD[biomapsatweb-guard]
        LEDGER[biomapsatweb-ledger]
        PKI[biomapsatweb-pki — PQC]
    end
    subgraph LINK["CAMADA DE ENLACE (física)"]
        GEO[SGDC / SGDC-2 — GEO banda X/Ka]
        LEO[LEO nacional / CBERS / parceiros soberanos]
        ISL[ISL óptico/RF]
        GS[Estações terrenas: Alcântara, Cuiabá, Santa Maria]
        EDGE[biomapsatweb-edge: SABER, OTH, XSIS, ATENA, Monuv, Shelter]
    end

    Portal -->|WS/SSE + REST| API
    API <-->|NATS| CORE
    CORE --> GUARD
    CORE --> LEDGER
    SEC <-->|mTLS + PQC| Portal
    EDGE <--> LEO
    EDGE <--> GEO
    GEO <--> ISL <--> LEO
    LEO <--> GS
    GEO <--> GS
    GS <--> CORE
```

## 2. Camadas

### 2.1 Enlace físico
- **GEO:** SGDC (75°W, bandas X/Ka) operado por Telebras/Defesa; SGDC-2 com foco em Ka sobre a Amazônia.
- **LEO:** satélites nacionais de observação (programa AEB de pequeno porte) e CBERS (parceria China com
  estação nacional de recepção — os dados são recebidos em solo brasileiro, INPE Cuiabá, sem trânsito
  estrangeiro).
- **ISL:** enlaces ópticos (< 5 ms) e RF entre satélites nacionais; parceria com constelações de IoT/AIS
  de parceiros soberanos (Índia/Mercosul) sob regras de origem (ver doc 05).
- **Terreno:** estações AEB/Defesa conectadas ao core por backbone nacional (RNP/Telebras).

### 2.2 Roteamento e transporte (`biomapsatweb-core`)
- Bundle Protocol v7 (CCSDS 734.20-B-1 / RFC 9171) para tolerância a atraso e desconexão.
- Roteamento geo-consciente: cada decisão de próximo salto valida jurisdição (guard), latência
  prevista por efemérides e classe de QoS. Detalhes e pseudocódigo em [doc 02](02-protocolos.md).
- Classes de QoS: `C2` (prioridade máxima, < 100 ms GEO / < 20 ms LEO), `ALERTA`, `VIDEO`, `TELEMETRIA`,
  `AUDITORIA` (entrega garantida, log imutável).

### 2.3 Segurança e soberania
- `biomapsatweb-guard`: avaliação de cada salto contra o geo-fence nacional; bloqueio + registro de
  violações.
- `biomapsatweb-ledger`: Merkle append-only; folhas = hashes de eventos de roteamento/auditoria;
  âncoras periódicas assinadas (PQC) e publicadas para verificação judicial.
- `biomapsatweb-pki`: emissão de certificados para nós, terminais e usuários web; troca de chaves
  ML-KEM com fallback ECC/AES-256-GCM. Zero-trust: mTLS em todo enlace, RBAC/ABAC no portal.

### 2.4 Serviços (`biomapsatweb-api`, `biomapsatweb-fusion`)
Microsserviços isolados que se comunicam **apenas por NATS** (contratos de mensagem, sem acoplamento):

| Serviço | Assinaturas NATS | Função |
|---|---|---|
| `satellite-svc` | `telemetry.positions` | Propagação orbital (TLE/SGP4) a 1 Hz |
| `connection-svc` | `telemetry.connections` | Latência/distância entre pares com visada |
| `agu-adapter` | `amazonia.agu.eventos` | Consulta ao Data Lake da AGU (PostgreSQL nacional) |
| `amazonia-svc` | `amazonia.heatmap` | Agregação geoespacial / mapa de calor |
| `fusion-svc` | `fusion.tracks` | Correlação radar + EO/IR + AIS com timestamps PTP |
| `api-gateway` | WS `/ws/telemetry`, REST `/api/*` | BFF do portal |

### 2.5 Portal (`biomapsatweb-portal`)
React + TypeScript; visualização 3D (globo com satélites, ISL coloridos por latência e pulsos animados);
camadas: orbital, sensores, alertas, soberania (rotas/geo-fences/logs) e auditoria. Tiles/terreno
self-hosted (sem Ion token, sem CDN estrangeira). Interface de auditoria judicial com exportação
assinada (PQC). Modo somente leitura de fallback. Detalhes em `portal/README.md`.

## 3. Fluxos de dados

1. **C2:** Operador (Torch-X/Shelter) → edge → pacote BSW classe `C2` → roteador (GEO ou LEO conforme
   visada/latência) → guard → destino → ledger registra rota e política.
2. **Sensores:** SABER/XSIS/ATENA/Monuv → edge (compressão + detecção de evento + marcação) → DTN →
   fusion-svc → alertas → portal (WS).
3. **Vídeo:** Monuv → stream com geo-fencing; cache regional; entrega tolerante a atraso moderado.
4. **Auditoria:** eventos do guard/roteador → ledger → portal de auditoria STF/MPF (leitura +
   exportação assinada).
5. **Web:** portal ↔ BFF (WebSocket/SSE) ↔ NATS; fallback REST polling quando WS indisponível.

## 4. Modelo de ameaças (resumo)

| Ameaça | Vetor | Contramedida |
|---|---|---|
| Interceptação de enlace | RF aberto | PQC (ML-KEM) ponta-a-ponta + autenticação de sinal |
| Spoofing de nó/terminal | Identidade falsa | mTLS mútuo, PKI soberana, zero-trust |
| Jamming | Enlace RF negado | Detecção de anomalia SNR, fallback ISL óptico, DTN |
| Exfiltração por rota estrangeira | Roteamento malicioso/bug | Guard bloqueia salto; ledger registra tentativa |
| Comprometimento do portal | OWASP Top 10 | CSP estrita, MFA, sessões curtas, sem CDN externa |
| Tampering de logs | Alteração de auditoria | Merkle append-only + âncoras assinadas PQC replicadas |
| Ameaça quântica (harvest-now-decrypt-later) | Captura futura | PQC desde a Fase 1 |

Modelo completo e plano de resposta a incidentes em [doc 03](03-seguranca.md).

## 5. Implantação faseada

- **Fase 1 (0–6 meses) — Piloto:** SGDC + 1 sensor (SABER) + 1 C2 (Torch-X) + guard + ledger + portal
  MVP (COP básico) no BRLIA-Sovereign-Cloud.
- **Fase 2 (6–18 meses) — Expansão:** LEO nacional/CBERS, todos os sensores, fusão multi-sensor,
  cooperação Índia (IoT/AIS), portal completo com auditoria STF.
- **Fase 3 (18–36 meses) — Operação plena:** interoperabilidade Mercosul, API pública de parceiros,
  ISL óptico em produção, certificação e auditoria contínua.

Critérios de aceitação por fase: latência alvo por classe QoS, disponibilidade (99,9% C2), zero
violções de geo-fence não detectadas, auditoria judicial validada por órgão de controle.
