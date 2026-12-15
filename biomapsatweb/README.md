# BioMapSatWeb — Framework Soberano de Conexão e Roteamento Satelital Brasileiro

> Módulo do projeto [BioMapBR](https://github.com/kauecodify/BioMapBR). Espinha dorsal de comunicação,
> roteamento, governança de dados e visualização entre satélites **brasileiros** (e parceiros soberanos)
> e os sensores/C2 do ecossistema BioMapBR.

## Sumário Executivo

O **BioMapSatWeb** interconecta satélites nacionais (SGDC/SGDC-2 em GEO; constelações LEO nacionais e de
parceria soberana, como CBERS), estações terrenas (Alcântara, Cuiabá, Santa Maria), sensores de borda
(SABER SENTIR-M20, OTH 0200 Skywave, XSIS 222A, ATENA, Monuv VMS) e sistemas C2/ISR (AEL Torch-X,
Xmobots Shelter) em uma malha única, com:

1. **Roteamento multi-órbita geo-consciente** (GEO↔LEO↔terreno) sobre DTN/Bundle Protocol v7, tolerante
   a desconexões — essencial na Amazônia e em LEO.
2. **Geo-fencing de dados em nível de protocolo**: pacotes marcados como soberanos jamais transitam por
   jurisdição estrangeira; violações são bloqueadas e registradas em log imutável.
3. **Logs imutáveis (Merkle append-only)** para supervisão judicial (STF/MPF), com hash do payload,
   rota, política aplicada e identidade do nó — sem expor conteúdo.
4. **Criptografia pós-quântica** (ML-KEM/Kyber para chaves, ML-DSA/Dilithium para assinaturas) com
   fallback AES-256-GCM, sob PKI soberana (ICP-Brasil ou PKI dedicada nacional).
5. **Portal web (COP)**: globo 3D com satélites, enlaces ISL e latência visualizada em tempo real,
   mapa de calor da Amazônia, camadas de soberania e auditoria, dashboards e interface de supervisão
   judicial — hospedável 100% em infraestrutura nacional.
6. **Backend de microsserviços isolados** sobre NATS, comunicando-se apenas por contratos de mensagem,
   implantáveis no **BRLIA-Sovereign-Cloud** (PostgreSQL, Redis, MinIO/Ceph, Kubernetes).

### Princípio de soberania (sem dependência de outros países)

- **Dados**: nenhum dado sensível é armazenado ou roteado fora do território nacional (verificado pelo
  `biomapsatweb-guard` e auditável pelo `biomapsatweb-ledger`).
- **Software**: 100% código aberto, espelhado em registro de artefatos nacional (sem pull direto de
  CDNs/registries estrangeiros em produção); o portal usa tiles e terreno **self-hosted** — nenhum token
  ou serviço de nuvem estrangeiro (ex.: nenhum "Ion token"; nenhuma chamada a CDNs em runtime).
- **Chaves e identidade**: PKI nacional (ICP-Brasil ou PKI dedicada), HSM em estações terrenas nacionais.
- **Operação**: framework auditável e operável por instituições brasileiras (Defesa, AEB, Telebras,
  órgãos de controle), com fornecedores diversificados (EEDs nacionais, Índia/Mercosul como parceiros —
  sem tutela).

## Estrutura do módulo

```
biomapsatweb/
├── docs/            # Arquitetura, protocolos, segurança, integração, governança, roadmap
├── core/            # Pacote BSW, roteador geo-consciente, guard, ledger, PQC
├── edge/            # Agentes de borda + adaptadores de sensores/C2
├── services/        # satellite-svc, connection-svc, fusion-svc, api-gateway (BFF)
├── sim/             # Simulador de constelação GEO+LEO (posições, latência, visada)
├── portal/          # Frontend React/TypeScript (COP, globo 3D, dashboards)
├── deploy/          # docker-compose e notas de Kubernetes (BRLIA)
└── tests/           # Testes unitários do core (stdlib puro, sem dependências)
```

## Início rápido (simulação local)

```bash
cd biomapsatweb
python3 -m unittest discover -s tests -v          # core, guard, ledger, simulador
python3 -m sim.demo                                # simulação GEO+LEO com rotas e latências
# API gateway (requer fastapi + uvicorn + nats-py):
pip install -r requirements.txt
uvicorn services.api_gateway:app --port 8000
# Portal:
cd portal && npm install && npm run dev
```

## Documentação

1. [Arquitetura de Referência](docs/01-arquitetura.md)
2. [Especificação de Protocolos](docs/02-protocolos.md)
3. [Plano de Segurança](docs/03-seguranca.md)
4. [Plano de Integração com Sensores e C2](docs/04-integracao-sensores-c2.md)
5. [Governança e Cooperação Internacional](docs/05-governanca-cooperacao.md)
6. [Roadmap e Riscos](docs/06-roadmap-riscos.md)

## Componentes

| Componente | Responsabilidade |
|---|---|
| `biomapsatweb-core` | Pacote BSW, roteamento DTN multi-órbita geo-consciente, QoS |
| `biomapsatweb-edge` | Agentes de borda: coleta, pré-processamento, marcação de soberania |
| `biomapsatweb-guard` | Geo-fencing e verificação de jurisdição por salto |
| `biomapsatweb-ledger` | Logs imutáveis (Merkle append-only) para auditoria judicial |
| `biomapsatweb-pki` | PKI soberana e gestão de chaves PQC |
| `biomapsatweb-fusion` | Fusão multi-sensor (radar + EO/IR + AIS) com timestamps sincronizados |
| `biomapsatweb-api` | APIs REST/gRPC/WebSocket para C2, sensores e portal |
| `biomapsatweb-portal` | Portal web: COP, dashboards, auditoria STF/MPF |
| `biomapsatweb-sim` | Simulador de rede orbital GEO+LEO para testes e planejamento |

## Conformidade

LGPD (Lei 13.709/2018), Marco Legal de CT& Espacial (Lei 8.854/1994 e atualizações / AEB),
regulamentações ITU/Anatel para espectro, diretrizes da END e GSI/PR, WCAG 2.1 AA no portal.
