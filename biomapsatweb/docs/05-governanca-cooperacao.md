# 05 — Governança e Cooperação Internacional

## 1. Política de soberania de dados

1. Dados `SOBERANO` (sensores, C2, inteligência): origem, trânsito, processamento e armazenamento
   exclusivamente sob jurisdição brasileira — verificação em nível de protocolo (guard) e evidência
   em log imutável (ledger).
2. Dados `RESTRITO`/`PÚBLICO`: podem transitar por parceiros soberanos conforme `allowed_transit`.
3. Metadados de rastreabilidade em todo pacote: país de origem, jurisdições atravessadas (registradas
   por cada nó), classificação e base legal LGPD.

## 2. Cooperação com a Índia (sem tutela)

- Enlaces/protocolos abertos (CCSDS, DTN BPv7, IP) — nenhuma dependência proprietária.
- Constelações de IoT/AIS parceiras: apenas dados acordados (AIS, telemetria IoT da região) entram na
  malha, marcados como `RESTRITO` com `allowed_transit: ["BR","IN"]`; jamais dados `SOBERANO` BR
  trafegam por nó indiano, nem dados soberanos indianos por nó brasileiro sem acordo explícito.
- **Regras de origem:** cada pacote carrega `origin_country`; componentes críticos do framework são
  desenvolvidos/auditados no Brasil; compra indiana limitada a capacidades acordadas com código aberto
  e direito de auditoria.
- Sem tutela: nenhuma instituição estrangeira administra chaves, roteamento ou dados BR.

## 3. Cooperação Mercosul

- Interoperabilidade com Argentina, Uruguai, Paraguai via gateways de borda nacionais; cada país mantém
  autoridade sobre seus dados (`allowed_jurisdictions` por país).
- API de auditoria internacional: parceiros verificam (via provas de Merkle e assinaturas PQC) que
  dados sensíveis não cruzam jurisdições indevidas — **sem acesso ao conteúdo**.

## 4. Governança do framework

- Conselho técnico: Defesa, AEB, Telebras, ITI (PKI), INPE, MPF/STF (observadores de auditoria).
- Ciclo de vida: proposta → avaliação de soberania/segurança → implementação → auditoria → homologação.
- Código 100% aberto, contribuições de EEDs e universidades nacionais; registro de artefatos nacional
  (espelho de imagens/pacotes) obrigatório para produção.

## 5. Conformidade internacional

- ITU/Anatel: coordenação de espectro e órbita (SGDC banda X/Ka; LEO conforme planos da AEB).
- Acordos bilaterais formalizam troca de dados; nada é operado por "padrão" sem contrato.
- Proporcionalidade e devido processo: o framework é ferramenta de comunicação/visualização; decisões
  de engajamento são humanas, registradas no ledger e supervisáveis judicialmente.
