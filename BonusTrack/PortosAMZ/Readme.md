# Portos Amazônia - Arquitetura v.1

<img width="719" height="461" alt="image" src="https://github.com/user-attachments/assets/a582e20b-4f61-46ec-adf8-689507a73bf9" />

<img width="1344" height="756" alt="image_cc394657" src="https://github.com/user-attachments/assets/262e2ac6-cfb9-40e8-8f4a-988680690522" />

<img width="1344" height="756" alt="image_844b231" src="https://github.com/user-attachments/assets/22b3cbd4-889e-4031-adab-e3d486bbf167" />

<img width="1344" height="756" alt="image_e4ab9f27" src="https://github.com/user-attachments/assets/24c5909a-55b1-40f5-a691-dcf19856a88f" />

# Arquitetura Geoespacial e Malha Logística da Amazônia (Arco Norte)

Este documento descreve a estrutura de coordenadas geográficas (**Latitude e Longitude — WGS84 / EPSG:4326**) utilizadas na aplicação para modelar o sistema integrado de logística, escoamento mineral e vigilância fronteiriça da Amazônia Legal e suas conexões marítimas internacionais.

---

## 1. Visão Geral da Topologia Geodésica

A aplicação opera sobre uma arquitetura dividida em **5 camadas georreferenciadas**, projetadas para conectar as fronteiras terrestres e fluviais do Arco Norte aos portos oceânicos de grande calado, reduzindo gargalos aduaneiros e eliminando pontos cegos de monitoramento:

| Camada | Quantidade | Função Estratégica | Padrão Espacial |
| :--- | :---: | :--- | :--- |
| **1. Hubs Oceânicos e Fluviais** | 4 | Transbordo de longo curso (*Panamax* / *Capesize*) | Pontos de calado profundo |
| **2. Corredor Negro–Guiana** | 3 | Integração interior-atlântico norte (Jurubaxi–Georgetown) | Eixo hidro-rodoviário |
| **3. Portos Artesanais Minerais** | 3 | Escoamento cooperativado e rastreabilidade mineral | Províncias minerais |
| **4. Cinturão de Fronteira** | 51 | Controle aduaneiro e passagem rápida na linha limítrofe | Polígono de borda exata |
| **5. Malha Interna (Torres)** | 300 | Telemetria, vigilância e retransmissão em rede *mesh* | Grade hexagonal (~115 km) |

---

## 2. Especificação das Coordenadas por Camada

### 2.1. Hubs Portuários Principais (Escoamento Marítimo e Defesa)
Pontos âncora responsáveis pela consolidação de cargas de *dry ports* e vigilância das principais calhas hidroviárias:

* **Vila do Conde / Barcarena (PA):** `-1.5450, -48.7475` (`1°32'42"S 48°44'51"W`) — Hub principal na foz do Tocantins / Baía de Marajó.
* **Porto de Santana (AP):** `-0.0578, -51.1806` (`0°03'28"S 51°10'50"W`) — Sentinela do canal norte do Rio Amazonas e saída para o Atlântico Norte.
* **Itacoatiara (AM):** `-3.1483, -58.4478` (`3°08'54"S 58°26'52"W`) — Gargalo central da calha amazônica (confluência Madeira/Amazonas).
* **Corumbá (MS):** `-19.0092, -57.6533` (`19°00'33"S 57°39'12"W`) — Escudo da fronteira oeste (Hidrovia Paraguai-Paraná).

---

### 2.2. Corredor Logístico Jurubaxi – Nova Esperança – Georgetown
Eixo de grande capacidade conectando o Alto/Médio Rio Negro à Região Metropolitana de Manaus e ao litoral da Guiana:

* **Grande Hub Portuário de Jurubaxi (AM):** `-0.5145, -64.8304` — Entroncamento na foz do Rio Jurubaxi com o Rio Negro (Santa Isabel do Rio Negro/Barcelos).
* **Grande Porto de Nova Esperança (AM):** `-2.7310, -60.4150` — Desembocadura do Rio Cuieiras no Baixo Rio Negro (zona rural norte de Manaus), evitando congestionamento urbano.
* **Grande Porto Marítimo de Georgetown / Guyana City (Guiana):** `6.8139, -58.1685` — Foz do Rio Demerara, porta de saída para o Atlântico Norte e Caribe.

---

### 2.3. Portos Artesanais Minerais (Base Extrativa)
Terminais modulares flutuantes posicionados conforme a ocorrência geológica de cada bacia:

* **Porto Artesanal do Rio Jamari / Alto Madeira (Ariquemes, RO):** `-9.9133, -63.0408` — Província estanífera (**cassiterita**, columbita-tantalita e ouro de aluvião).
* **Porto Artesanal do Médio Tapajós (Itaituba, PA):** `-4.2761, -55.9836` — Província Aurífera do Tapajós (**ouro** e cobre).
* **Porto Artesanal do Baixo Trombetas / Nhamundá (Oriximiná, PA):** `-1.7656, -55.8661` — Platôs da Serra do Saracá (**bauxita**, manganês e caulim).

---

### 2.4. Cinturão Contínuo de Fronteira (51 Marcos Exatos)
Coordenadas posicionadas **estritamente sobre a linha divisória internacional** (rios limítrofes, pontes binacionais e marcos secos), eliminando deslocamentos internos:

* **Arco 1 — Rondônia e Acre (Pontos 01 a 18):** De Cabixi (`-13.4958, -60.5444`) até Mâncio Lima (`-7.6142, -72.8958`), cobrindo a divisa com Bolívia e Peru.
* **Arco 2 — Amazonas (Pontos 19 a 32):** De Palmeiras do Javari (`-5.1389, -72.8111`) até Maturacá (`0.6083, -66.1250`), cobrindo Peru, Colômbia (Cabeça do Cachorro) e Venezuela.
* **Arco 3 — Roraima, Pará e Amapá (Pontos 33 a 51):** De Surucucu (`2.8333, -63.6500`) até Cabo Orange (`4.4333, -51.5333`), incluindo os 5 marcos da Serra do Tumucumaque (fronteira com o Suriname) e a linha do Rio Oiapoque (Guiana Francesa).

---

### 2.5. Malha Interna de Torres de Controle (300 Nós)
Grade hexagonal uniforme distribuída exclusivamente **dentro do polígono delimitado pelos 51 marcos de fronteira**:

* **Amplitude Latitudinal:** `+4.5000°` (Roraima) a `-12.9800°` (Sul de Rondônia / Norte de Mato Grosso).
* **Amplitude Longitudinal:** `-72.2000°` (Oeste do Acre/Amazonas) a `-48.0100°` (Leste do Pará / Arco Norte).
* **Espaçamento e Redundância:** Células triangulares com distância média de **~115 km** entre torres (`TC-001` a `TC-300`), garantindo cobertura *mesh* contínua entre os postos de borda e a calha central do Amazonas.

---

## 3. Padrão de Dados e Integração GIS

Todas as coordenadas seguem o formato decimal padrão para consumo direto em motores de renderização cartográfica (Mapbox, Google Maps API, Leaflet, Kepler.gl e QGIS):

```json
{
  "crs": "EPSG:4326",
  "format": "Decimal Degrees (DD)",
  "axis_order": ["latitude", "longitude"],
  "example": {
    "id": "HUB-JURUBAXI",
    "lat": -0.5145,
    "lng": -64.8304,
    "layer": "corredor_negro_guiana"
  }
}
```

### Convenções de Sinal
* **Latitude (`lat`):** Valores negativos (`-`) indicam o Hemisfério Sul; valores positivos (`+`) indicam o Hemisfério Norte (acima da linha do Equador, abrangendo norte do AM, RR, norte do PA, AP e Guiana).
* **Longitude (`lng`):** Todos os valores são negativos (`-`), situados no Hemisfério Ocidental (Oeste de Greenwich).

Ⓡ
