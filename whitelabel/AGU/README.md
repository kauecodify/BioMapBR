# Whitelabel AGU — BioMapSatWeb para a Advocacia-Geral da União

> Instância **whitelabel** do framework [BioMapSatWeb](../../biomapsatweb/README.md) configurada,
> marcada e governada para a **AGU (Advocacia-Geral da União)**, integrada ao **Data Lake da AGU**
> (PostgreSQL nacional) e ao perfil de **auditoria institucional** (consultoria jurídica do Estado,
> apoio ao STF/MPF conforme o memorando técnico).

## O que esta instância adiciona ao framework base

| Aspecto | Framework base (`biomapsatweb/`) | Instância AGU (`whitelabel/AGU/`) |
|---|---|---|
| Marca/portal | BioMapSatWeb (neutro) | Identidade AGU (azul institucional #0B3C5D / dourado #D4A017) |
| Fonte de dados | NATS (sensores/C2) | + `agu-adapter`: Data Lake AGU (RAB, CAR, processos) |
| Perfis de acesso | OPERADOR_C2, ANALISTA, GESTOR, AUDITOR_STF_MPF, PARCEIRO | + `CONSULTOR_JURIDICO_AGU` (consulta à base jurídica georreferenciada) |
| Auditoria | Ledger Merkle PQC | Exportações de evidência endereçadas à AGU/Procuradorias, assinadas PQC |
| Provisionamento | Genérico | `docker-compose.agu.yml` + `config/agu.yaml` |

## Estrutura

```
whitelabel/AGU/
├── README.md                 # este arquivo
├── config/
│   └── agu.yaml              # configuração da instância (marca, soberania, fontes)
├── portal-theme/
│   ├── agu-brand.ts          # tema AGU consumido pelo biomapsatweb-portal
│   └── AGU-logo.svg          # marca (placeholder institucional)
└── deploy/
    └── docker-compose.agu.yml # stack AGU no BRLIA-Sovereign-Cloud
```

## Como executar (ambientes de homologação/produção nacionais)

```bash
cd whitelabel/AGU/deploy
docker compose -f docker-compose.agu.yml up -d   # API + NATS + PostgreSQL (BRLIA)
```

Portal: aponte `VITE_BRAND_CONFIG=/config/agu.yaml` no `biomapsatweb-portal` para carregar o tema
e os perfis da AGU (nenhum asset é carregado de CDN externa).

## Integração com o Data Lake da AGU

- Serviço `agu-adapter` (do framework base) configurado via `config/agu.yaml`:
  conexão **somente leitura** ao PostgreSQL do Data Lake AGU, consultas registradas no ledger.
- Tabelas esperadas (ajustar ao schema real após inspeção do ambiente AGU):
  `eventos_geo(id, latitude, longitude, tipo, descricao, data_evento)` — publicados em
  `amazonia.agu.eventos` (NATS) → `amazonia-svc` → heatmap do portal.
- **LGPD:** acesso por conta de serviço dedicada, minimização de dados pessoais
  (`personal_data: false` por padrão), finalidade registrada, trilha completa no ledger.

## Soberania desta instância

- Execução exclusiva em infraestrutura nacional (BRLIA-Sovereign-Cloud / datacenters da AGU).
- Certificados emitidos pela PKI do framework (âncora AGU); nenhuma CA estrangeira.
- Exportações de auditoria assinadas (PQC) com prova de Merkle para uso judicial.
- Nenhum dado do Data Lake AGU sai da jurisdição brasileira — garantido por `biomapsatweb-guard`
  e verificável por qualquer órgão de controle via provas do `biomapsatweb-ledger`.
