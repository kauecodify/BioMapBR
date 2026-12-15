# 03 — Plano de Segurança (BioMapSatWeb)

## 1. PKI soberana (`biomapsatweb-pki`)

- **Autoridade raiz:** operada por instituição nacional (ICP-Brasil quando aplicável; PKI dedicada
  para nós espaciais). HSM (padrão nacional/certificado ITI) em estações terrenas — Alcântara,
  Cuiabá, Santa Maria.
- **Certificados:** nó espacial, estação terrena, terminal de usuário, serviço backend, usuário web.
  Cadeia offline para a raiz; CRL/OCSP internos (sem dependência de serviços externos).
- **Rotação:** chaves de nó a cada 12 meses ou sob suspeita; revogação propagada por multicast
  seletivo da malha.

## 2. Criptografia pós-quântica

| Uso | Algoritmo primário | Fallback |
|---|---|---|
| Troca de chaves (enlaces e sessões web) | ML-KEM-768 (CRYSTALS-Kyber) | X25519 + AES-256-GCM |
| Assinatura (pacotes, âncoras do ledger, exportações) | ML-DSA-65 (CRYSTALS-Dilithium) | ECDSA P-256 |
| Integridade simétrica | AES-256-GCM | ChaCha20-Poly1305 |
| Hash (pacote, Merkle) | SHA-256 (SHA3-256 para âncoras críticas) | — |

Implementação de referência: `core/pqc.py` expõe a interface (`key_exchange`, `sign`, `verify`) com
modo de referência HMAC-SHA256 para testes sem dependências; produção usa biblioteca PQC auditada
compilada nacionalmente (liboqs ou equivalente, espelhada no registro nacional).

> **Harvest-now-decrypt-later:** dados de sensores retidos por décadas justificam PQC desde a Fase 1,
> mesmo que o desempenho PQC em enlaces de baixa taxa exija negociação e fallback controlado.

## 3. Zero-trust e autenticação mútua

- Todo enlace (ISL, satélite-terreno, edge-core, portal-BFF) exige mTLS mútuo com certificados da
  PKI soberana.
- Nenhuma confiança por rede: cada pacote `SOBERANO` é reavaliado pelo guard em cada salto.
- Contas de serviço com escopo mínimo; segredos em cofre nacional (Vault self-hosted no BRLIA).

## 4. Portal web (OWASP Top 10)

- CSP estrita sem `unsafe-inline`; nenhum CDN externo — todos os assets servidos pela infraestrutura
  nacional e versionados no repositório/registro nacional.
- Autenticação MFA (TOTP/token físico), sessões curtas, RBAC/ABAC por perfil:
  `OPERADOR_C2`, `ANALISTA`, `GESTOR`, `AUDITOR_STF_MPF`, `PARCEIRO_INTERNACIONAL` (acesso apenas a
  status/auditoria agregada).
- Trilha de auditoria por ação do usuário (login, consulta, comando, exportação) no ledger.
- APIs: rate limiting, validação de esquema,anti-CSRF, cabeçalhos de segurança (HSTS, X-Frame-Options).
- Dependências: SBOM por build; espelho de pacotes nacional; verificação de integridade (hashes).

## 5. Proteção de enlace RF

- Detecção de jamming: monitor de SNR/DER com desvio estatístico; resposta = re-rota para ISL óptico
  ou modo DTN degradado.
- Autenticação de sinal (spread spectrum + assinatura leve por burst); telemetria de enlace assinada.
- GPS spoofing: navegação de reserva (timing PTP do satélite + IMU de borda) para terminais críticos.

## 6. Intrusão e resposta a incidentes

- SIEM self-hosted (logs de nós, guard, ledger, portal) em armazenamento soberano.
- Plano de resposta: contenção (revogação multicast de certificado, quarentena de nó), erradicação,
  recuperação (re-chaveamento da malha), lições (atualização do modelo de ameaças).
- Exercícios anuais com GSI/PR e Defesa Cibernética.

## 7. Conformidade e auditoria judicial

- LGPD: minimização, finalidade (defesa/segurança), registro de operações de tratamento, portal de
  atendimento aos titulares quando aplicável.
- Supervisão STF/MPF: acesso somente leitura, evidências com prova de Merkle + assinatura PQC,
  exportação assinada com cadeia de custódia.
- Retenção: eventos de roteamento 10 anos; telemetria bruta conforme política do órgão operador.
