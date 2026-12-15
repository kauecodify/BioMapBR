# 04 — Plano de Integração com Sensores e C2

## 1. Adaptadores (`biomapsatweb-edge/adapters/`)

Cada adaptador traduz o protocolo proprietário do equipamento para o pacote BSW, aplicando
marcação de soberania e classe de QoS. Todos rodam no `edge-agent` (Python/C embarcado), com fila
DTN local para janelas sem visada.

| Equipamento | Fabricante/origem | Protocolo de entrada | Classe QoS | Notas |
|---|---|---|---|---|
| SABER SENTIR-M20 (SAR banda X) | BR | Estação remota de C2 / gRPC | ALERTA | Deteccções + produto de imagem comprimido |
| OTH 0200 Skywave | IACIT (BR) | TCP/UDP proprietário → adaptador | ALERTA | Pistas/track files OTH |
| XSIS 222A (EO/IR) | Xmobots (BR) | gRPC/RTSP metadados | VIDEO | Non-ITAR; metadados de IA assinados |
| ATENA (optrônica) | ARES (BR) | Serial/Ethernet → adaptador | ALERTA | Aquisição de alvos |
| Monuv VMS | BR | API/RTSP + eventos IA | VIDEO | Geo-fencing de streams; só trânsito nacional |
| Torch-X | AEL (BR) | API C2 (gRPC) | C2 | Bidirecional: dados e comandos |
| Shelter (Xmobots) | BR | C2 tático móvel → gRPC | C2 | Sincronização via malha |
| DroneBlocker / SIMAD / ReDrone | IACIT/ADTECH/AEL | Eventos de alerta | ALERTA | Alertas de drones |
| A\SENSE (perímetro) | BR | Eventos fibra | TELEMETRIA | Violção perimetral |

## 2. Contrato comum do edge

```python
evento = {
    "sensor_id": "SABER-SENTIR-M20-01",
    "tipo": "DETECCAO",
    "lat": -3.11, "lon": -60.02,
    "ts_ns": 1767225600123456789,        # PTP sincronizado via satélite
    "payload": {...},                     # dados do sensor (comprimido)
    "classification": "SOBERANO",
    "qos": "ALERTA",
}
edge_agent.emit(evento)   # cria BSWPacket, assina (PQC), roteia via core/DTN
```

## 3. Fusão multi-sensor (`biomapsatweb-fusion`)

- Correlação espaço-temporal de pistas (radar + EO/IR + AIS) com tolerância de ±2 s e raio
  configurável; saída em `fusion.tracks` (NATS) e alertas consolidados.
- Timestamps: PTP disseminado via satélite; requisitos de sincronia < 10 ms entre sensores de um setor.
- IA de borda (detecção de desmatamento/garimpo/embarcações) roda no edge ou no fusion-svc; modelos
  treinados e versionados em registro nacional; decisão de engajamento é sempre humana e auditável.

## 4. Data Lake da AGU e bases nacionais

- `agu-adapter` consulta PostgreSQL do ambiente nacional (Data Lake AGU: RAB, CAR, inteligência
  jurídica) e publica eventos geoespaciais em `amazonia.agu.eventos`; o `amazonia-svc` agrega para o
  heatmap do portal.
- Acesso somente leitura por conta de serviço dedicada, com consultas registradas no ledger.

## 5. Testes de integração

1. **Unidade:** serialização/parse BSW, guard (violações), router (soberano nunca sai do país),
   ledger (prova de Merkle) — `tests/`.
2. **Simulação:** constelação GEO+LEO (`sim/`), rotas Manaus↔Brasília, perda de visada → DTN.
3. **Hardware-in-the-loop:** terminal Shelter + sensor real em bancada com canal RF atenuado.
4. **Ponta a ponta:** detecção SABER → pacote BSW → rota → C2 Torch-X → evento no portal em < 2 s.
5. **Auditoria:** injeção deliberada de rota estrangeira deve ser bloqueada e aparecer no ledger.
