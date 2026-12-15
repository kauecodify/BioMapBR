# 02 — Especificação de Protocolos (BioMapSatWeb)

## 1. Formato do pacote BSW (BSWPacket)

Camada de aplicação sobre Bundle Protocol v7. Cabeçalho binário (little-endian), seguido do payload.

```
Offset  Tamanho  Campo
0       4        magic "BSW1"
4       1        version (=1)
5       1        qos_class  (0=C2, 1=ALERTA, 2=VIDEO, 3=TELEMETRIA, 4=AUDITORIA)
6       1        flags      (bit0 soberano, bit1 criptografado, bit2 fragmentado, bit3 multicast)
7       1        ttl_hops
8       16       source_node_id  (bytes)
24      16       dest_node_id    (bytes)
40      8        timestamp_ns    (desde epoch, UTC)
48      4        payload_len
52      32       payload_hash    (SHA-256 do payload)
84      64       signature       (ML-DSA/Dilithium ou HMAC-SHA256 no modo de referência)
148     2        sovereignty_meta_len
150     N        sovereignty_meta (JSON: origem, jurisdições permitidas, classificação)
150+N   M        payload
```

Metadados de soberania (`sovereignty_meta`):

```json
{
  "classification": "SOBERANO",         // SOBERANO | RESTRITO | PUBLICO
  "origin_country": "BR",
  "allowed_jurisdictions": ["BR"],
  "allowed_transit": ["BR"],            // países por onde o pacote pode transitar
  "lgpd": {"personal_data": false, "legal_basis": "defesa_nacional"}
}
```

Implementação de referência: `core/packet.py` (serialização/parse binário + validação de integridade).

## 2. Roteamento geo-consciente (pseudocódigo)

```python
def rotear(pacote, nos, efemerides, estado_enlaces):
    if pacote.ttl_hops <= 0:
        return descartar(pacote, motivo="TTL")

    # 1. Candidatos: nós com visada/contato atual (GEO, LEO, terreno)
    candidatos = [n for n in vizinhos(pacote.node_atual, nos) if contato_ativo(n, efemerides)]

    # 2. Filtro de soberania — hard block (guard)
    if pacote.classification == "SOBERANO":
        candidatos = [n for n in candidatos
                      if n.jurisdicao in pacote.allowed_transit
                      and enlace_estritamente_nacional(pacote.node_atual, n)]

    # 3. Custo por classe de QoS
    def custo(n):
        lat = latencia_prevista(pacote.node_atual, n, efemerides)   # distância/c + fila
        w = pesos_qos[pacote.qos_class]                              # C2: latência domina
        return w.latencia * lat + w.congestionamento * estado_enlaces[n].fila + w.risco * risco_jamming(n)

    # 4. Escolha do próximo salto
    proximo = min(candidatos, key=custo)

    # 5. Registro imutável e encaminhamento (ou store-and-forward DTN)
    ledger.registrar(hash_pacote, origem, proximo, politica="geofence+qos", ts=agora())
    if contato_ativo(proximo, efemerides):
        transmitir(pacote, proximo, ttl=pacote.ttl_hops - 1)
    else:
        armazenar_em_fila_dtn(pacote, proximo)   # BPv7: entrega quando houver contato
```

Implementação de referência: `core/geo_router.py` (com fila DTN store-and-forward).

## 3. Geo-fencing (guard)

- **Polígono nacional:** malha de polígonos IBGE (território + FAIXA DE FRONTEIRA + espaço aéreo
  sob jurisdição brasileira). Referência simplificada em `core/guard.py`; produção usa shapefile IBGE
  carregado do armazenamento soberano (MinIO nacional).
- **Verificação por salto:** o guard avalia a posição prevista do nó candidato (efemérides) e a
  estação terrestre de downlink. Pacotes `SOBERANO` exigem origem, trânsito e destino dentro da
  jurisdição permitida.
- **Violação:** bloqueio imediato, evento `GUARD_VIOLATION` no ledger (origem, destino tentado,
  hash do pacote, política, operador) e alerta de alta prioridade ao C2.

## 4. Ledger imutável (Merkle append-only)

- Folha: `sha256(ts_ns | event_type | node_id | packet_hash | route | policy | operator_id)`.
- A cada N eventos ou T segundos, a raiz é **ancorada**: assinada (ML-DSA) e publicada em réplicas
  nacionais (ex.: 2 estações terrenas + ambiente de órgão de controle).
- Verificação judicial: prova de inclusão (caminho de Merkle) + assinatura da âncora; exportação
  assinada contendo bloco de eventos + prova.
- Implementação de referência: `core/ledger.py` (append, âncora, prova de inclusão, verificação).

## 5. API de integração (resumo OpenAPI)

```yaml
openapi: 3.0.3
info: {title: BioMapSatWeb API, version: 1.0.0}
paths:
  /api/v1/satellites:
    get: {summary: Lista satélites com TLE e status de visada}
  /api/v1/routes/simulate:
    post: {summary: Simula rota geo-consciente para origem/destino/QoS}
  /api/v1/audit/events:
    get: {summary: Consulta eventos de auditoria (RBAC: perfil AUDITOR)}
  /api/v1/audit/anchor/{id}/verify:
    post: {summary: Verifica âncora Merkle e assinatura PQC}
  /api/v1/sensors/{id}/commands:
    post: {summary: Envia comando a sensor/C2 (classe C2)}
  /ws/telemetry:
    get: {summary: "WebSocket: {type: positions|connections|alerts|heatmap}"}
```

Eventos WebSocket (portal):

```json
{"type": "positions",   "data": [{"id": "SGDC", "lat": 0.0, "lon": -75.0, "alt": 35786000}]}
{"type": "connections", "data": [{"from": "LEO-01", "to": "LEO-02", "latencyMs": 4.2, "distanceKm": 1260}]}
{"type": "alerts",      "data": [{"id": "a1", "lat": -3.1, "lon": -60.0, "severity": "ALTA", "fonte": "SABER"}]}
{"type": "heatmap",     "data": {"type": "FeatureCollection", "features": []}}
```

## 6. Enlace de borda (edge ↔ core)

- **Protocolos:** MQTT-SN/CoAP para IoT restrito; gRPC para C2/sensores com throughput; adaptadores
  para protocolos proprietários (doc 04).
- **Sincronização:** PTP/gPTP disseminado via satélite; timestamps em nanossegundos UTC no pacote BSW.
- **Gestão de banda:** edge adapta taxa ao SNR disponível; compressão antes da marcação de classe QoS;
  fila DTN local para janelas sem visada.
