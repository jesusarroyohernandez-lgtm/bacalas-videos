# Graph Report - bacalas-videos  (2027-01-02)

## Corpus Check
- Corpus is ~0 words - fits in a single context window. You may not need a graph.

## Summary
- 103 nodes · 415 edges · 7 communities
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Saga del Sella y Lucera
- Antonia de fiesta
- Nochevieja y After Real
- Lolo, cactus y festivales
- El IN y Attica
- Homenajes a Radical
- La Grieta de Manolo

## God Nodes (most connected - your core abstractions)
1. `El Jony` - 32 edges
2. `El Richi` - 30 edges
3. `La Vane` - 29 edges
4. `El Lolo` - 29 edges
5. `El Chispa` - 27 edges
6. `Lucera (la vaca)` - 20 edges
7. `Antonia` - 19 edges
8. `Gag: «¿Pones otra?»` - 16 edges
9. `Arriondas` - 12 edges
10. `Paco el barrendero` - 11 edges

## Surprising Connections (you probably didn't know these)
- `Vídeo: Tipos de bakala` --semantically_similar_to--> `Carrusel: ¿Qué bacala eres?`  [INFERRED] [semantically similar]
  tipos-de-bakala.mp4 → que-bacala-eres/1.jpg
- `El Jony` --aparece_en--> `Carrusel: ¿Qué bacala eres?`  [EXTRACTED]
  after-real.mp4 → que-bacala-eres/1.jpg
- `La Vane` --aparece_en--> `Carrusel: ¿Qué bacala eres?`  [EXTRACTED]
  after-real.mp4 → que-bacala-eres/1.jpg
- `El Richi` --aparece_en--> `Carrusel: ¿Qué bacala eres?`  [EXTRACTED]
  after-real.mp4 → que-bacala-eres/1.jpg
- `El Chispa` --aparece_en--> `Carrusel: ¿Qué bacala eres?`  [EXTRACTED]
  after-real.mp4 → que-bacala-eres/1.jpg

## Hyperedges (group relationships)
- **Homenajes a discotecas** — b_radical, b_in, b_attica [EXTRACTED 1.00]
- **Los Bacalas** — b_jony, b_vane, b_richi, b_lolo, b_chispa [EXTRACTED 1.00]
- **Saga del Sella** — v_aquasella_la_canoa, v_aquasella_el_cierre, v_terremoto, v_baila, v_pisa, v_padre_lucera [EXTRACTED 1.00]

## Communities (7 total, 0 thin omitted)

### Community 0 - "Saga del Sella y Lucera"
Cohesion: 0.36
Nodes (22): Aquasella, Arriondas, Gag: Paco quiere barrer, El garaje que no era del Richi, El Jony, Lucera (la vaca), La madre de Lucera, Paco el barrendero (+14 more)

### Community 1 - "Antonia de fiesta"
Cohesion: 0.16
Nodes (21): Antonia, Blackworks, Gag: Blas el difunto, La Cubierta de Leganés, Un señor en alto (DJ de la misa), Fabrik, Galicia, Holy Priest (+13 more)

### Community 2 - "Nochevieja y After Real"
Cohesion: 0.27
Nodes (19): Ayuso, Gag: «¿Dónde está el after?», Guardia Civil, Gag: el mando del Richi, DJ Nano, Nochevieja, Gag: «¿Pones otra?», Palacio Real (+11 more)

### Community 3 - "Lolo, cactus y festivales"
Cohesion: 0.16
Nodes (18): Gag: remar al revés, Andrés Campo, El cactus, Gag: «El cactus dice que no», Kevin, El Lolo, El dúo de la màkina, Monegros (+10 more)

### Community 4 - "El IN y Attica"
Cohesion: 0.47
Nodes (9): Attica, El Chispa, El IN (discoteca), Tema: nostalgia de las noches que no vuelven, El Richi, Vídeo: Attica: cielo e infierno, Vídeo: El IN: cultura musical, Vídeo: El IN: versión definitiva (+1 more)

### Community 5 - "Homenajes a Radical"
Cohesion: 0.39
Nodes (8): Alcántara, La pandilla de Radical, Radical, Torrijos, Vídeo: Antonia era de Radical, Vídeo: El día de las palomas, Vídeo: Hasta el sábado, Vídeo: La última noche

### Community 6 - "La Grieta de Manolo"
Cohesion: 0.73
Nodes (6): Gag: el año 1994, Gag: les crecen barbas de la espera, La Grieta, Manolo, Vídeo: El otro final: pisa, Vídeo: Parte 3: pisa

## Ambiguous Edges - Review These
- `Antonia` → `Paqui`  [AMBIGUOUS]
  aquasella-la-canoa.mp4 · relation: posible_mismo_personaje

## Knowledge Gaps
- **14 isolated node(s):** `Un señor en alto (DJ de la misa)`, `Ribadesella`, `Gag: remar al revés`, `Attica`, `El portero de Blackworks` (+9 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 14 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `El Jony` connect `Saga del Sella y Lucera` to `Antonia de fiesta`, `Nochevieja y After Real`, `Lolo, cactus y festivales`, `El IN y Attica`, `Homenajes a Radical`, `La Grieta de Manolo`?**
  _High betweenness centrality (0.165) - this node is a cross-community bridge._
- **What connects `Un señor en alto (DJ de la misa)`, `Ribadesella`, `Gag: remar al revés` to the rest of the system?**
  _14 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Why does `Antonia` connect `Antonia de fiesta` to `Saga del Sella y Lucera`, `Nochevieja y After Real`, `Lolo, cactus y festivales`, `El IN y Attica`, `Homenajes a Radical`, `La Grieta de Manolo`?**
  _High betweenness centrality (0.148) - this node is a cross-community bridge._
- **Why does `El Richi` connect `El IN y Attica` to `Saga del Sella y Lucera`, `Antonia de fiesta`, `Nochevieja y After Real`, `Lolo, cactus y festivales`, `La Grieta de Manolo`?**
  _High betweenness centrality (0.112) - this node is a cross-community bridge._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Antonia` and `Paqui`?**
  _Edge tagged AMBIGUOUS (relation: posible_mismo_personaje) - confidence is low._