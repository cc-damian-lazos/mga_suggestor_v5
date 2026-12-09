# Fase 2 — Esquema MongoDB propuesto (visión y justificación)

Definición completa en código Mongoose:
- `schema/common.js` — enums + sub-esquemas reutilizables (disposition, rangos, listas, estados, tiers, geografía, violaciones, dinero, fuente).
- `schema/organizations.js` — colección `organizations`.
- `schema/guidelineSets.js` — colección `guidelineSets` (contenido categorizado + raw).
- `schema/markets.js` — colección `markets` (unidad de evaluación + `prefilter` denormalizado + índices).

Ejemplos poblados: `examples/01-amwins-multi-carrier.json`, `examples/02-progressive-direct.json`, `examples/03-rps-nico-tx.json`.
Consultas: `docs/03-consultas-ejemplo.md`. Validación por imagen: `docs/05-validacion-por-imagen.md`.

## Por qué Mongoose (y no JSON Schema)

- El repo es una app Node con agente + tools; Mongoose co-ubica **tipos, enums, defaults, validación e índices** en un solo lugar y se integra con el runtime que consumirá el pre-filtrado.
- JSON Schema describiría documentos pero dejaría índices, defaults y refs fuera; habría que mantenerlos aparte. Mongoose evita esa duplicación.
- Los sub-esquemas embebidos (`_id:false`) dan estructura reutilizable sin costo de colecciones extra.
- Se mantiene compatibilidad: cada schema Mongoose puede exportar a JSON Schema si se necesita validar fuera de Node.

## Las 3 colecciones y por qué

### `organizations` (identidad)
Carriers, MGAs, brokers, equipos. Rating AM Best, admitted status, aliases (RPS=LSR), `sameEntityAs`, licensedStates (footprint para "todos donde tenemos licencia"), agencyCodes, contactos. **No** contiene guidelines.

### `guidelineSets` (contenido)
Un documento por conjunto de guidelines con `scope`:
- `mga_general`: guidelines propios de la MGA, invariables entre carriers.
- `carrier`: guidelines de un carrier vía una MGA (o directo).
- `program`: variante (Canal Test Drive, Northland Small Fleet, NICO Texas…).
- `coverage_line`: coberturas adicionales a nivel MGA (Excess, WC, Pollution, GL instalaciones…).

Contiene las **11 categorías base** (`accessStates, coverages, businessExperience, commodities, operationRadius, vehicles, drivers, operationTypes, bor, additionalAuthorities, others`) **más extensiones detectadas** (`lossHistory, submission, pricing, financing, service, technology, endorsements, additionalContracts, crossMarketRules, referrals`, y `classCodes` dentro de `coverages`). Cada categoría tiene `notes[]` (texto libre) y `raw[]` (SourceRef con `rawText` del slide) → **no se pierde ningún dato**.

### `markets` (unidad de evaluación / resultado)
Un documento = una vía de colocación real `(MGA | directo) × carrier × programa`. Es lo que devuelve el suggestor ("NICO vía AmWINS", "NICO vía RPS TX", "Progressive directo").
- Referencia `guidelineSets` en orden de precedencia + `mgaGeneralSet`.
- **`prefilter` denormalizado y tipado** = proyección del merge, lo único que consultan los filtros deterministas.
- Metadatos de display/operativa y vigencia.

## Embeber vs referenciar (decisión clave)

**Hallazgo determinante:** el mismo carrier accedido por dos MGAs tiene guidelines y estados **distintos** (NICO, Canal, Northland, Crum & Forster, IAT aparecen en AmWINS y en RPS con reglas diferentes). Además un carrier tiene **programas** con reglas propias y **overrides por estado**. Por tanto **NO** sirve un único documento global por carrier ni embeber todo en la MGA.

Decisión:
- **Referenciar** `organizations` y `guidelineSets` desde `markets` (normalización de identidad y contenido; evita duplicar el mismo texto de guideline en N markets y permite versionar/actualizar un set una vez).
- **Embeber** en `markets` solo el `prefilter` (denormalizado a propósito) porque el pre-filtrado debe ser una consulta indexada de una sola colección, sin `$lookup` en el camino caliente.
- **Embeber** las categorías y sub-reglas dentro de `guidelineSets` (son jerarquía natural, se leen juntas, no se consultan transversalmente).
- MGA general = un `guidelineSet` con `scope:'mga_general'` referenciado por todos los markets de esa MGA → modela "MGA → guidelines generales + por carrier" sin duplicación.

Costo aceptado: al actualizar un set hay que recalcular el `prefilter` de los markets que lo referencian (job de write, `prefilterVersion++`). A cambio, lecturas de suggestor = 1 colección indexada.

## Representar unlimited / no-aplica / case-by-case sin romper filtros

- **unlimited**: booleano explícito (`operationRadius.unlimitedAllowed`, `NumericRule.unlimited`), nunca un string dentro de un número.
- **no aplica / sin requisito**: `null` en min/max + `notApplicable:true`; los queries tratan `null` como "sin restricción" con `$or`.
- **case-by-case / submit / refer / UW**: enum `DISPOSITION.case_by_case` y listas `caseByCase[]`. **No** elimina el candidato en etapa 1; lo marca (`reviewFlags`) para la etapa AI.
- **accepted_without_coverage** (Progressive TX licencia MX) y **suspended** (AOR MD): disposiciones propias para no perder el matiz.
- **preferred** (soft): no filtra duro.

## Listas de inclusión / exclusión

`ListRule { mode: allow_list|exclude_list|all|all_except, accepted[], excluded[], caseByCase[] }`.
En `prefilter` se proyecta a `{ allowAny, accepted[], excluded[], caseByCase[] }` para queries simples:
- exclusión: `excluded $nin clientValues`
- inclusión: `$or [ allowAny:true, accepted $all clientValues ]`

## Rangos, enums y tiers

- Rangos: `NumericRule {min,max,unlimited,notApplicable,unit}` para años, millas, unidades, edad, GVW, millas/año, loss ratio, %, ISS, alertas, violaciones por ventana.
- Enums cerrados: `COVERAGE_TYPES, OPERATION_TYPES, COMMODITIES, VEHICLE_TYPES, US_STATES, ENTITY_TYPES, ADMITTED_STATUS, DISPOSITION…` con `OTHER` + `otherLabels` para lo abierto.
- **Tiers condicionales** (`TierSchema when→then`) para años→units/edad/límite/premium y estado×entidad×units→límite (Progressive NM). `overridesPrevious` modela "nada de lo anterior aplica" (Canal 2 años).
- **StateRule** para overrides por grupo de estados (Northland Universal, Empire WC, NICO TX).
- **GeoRestriction** para condado/ciudad/ZIP/% millaje/garaging distance (Harris, Cameron, Hidalgo, Starr, Brazoria…; LA ≤25%; FL <50% local; garaging 15 mi).

## Índices sugeridos (en `markets`)

- `{status:1, 'prefilter.states':1}` — estado + activo (multikey).
- `{status:1, 'prefilter.yearsInBusiness.min':1}` — experiencia.
- `{status:1, 'prefilter.units.max':1}` — tamaño.
- `{status:1, 'prefilter.operationRadius.maxMiles':1}` — radio.
- `{status:1, 'prefilter.commodities.excluded':1}` — exclusiones.
- `{status:1, 'prefilter.coverages.offered':1}` — cobertura (multikey).
- `{status:1, 'prefilter.drivers.mexican':1}` — drivers MX.
- `{mga:1, carrier:1, 'program.name':1}` — vía de acceso / dedup.
- `{carrier:1, status:1}` — listar mercados de un carrier.
- `{ 'prefilter.stateRules.states':1 }` — overrides por estado.
- `guidelineSets`: `{ownerOrg:1, carrierOrg:1, scope:1}`, `{program.name:1}`.
- `organizations`: `{type:1, active:1}`, `{aliases:1}`, `slug` único.

## Pensando en futuras tools (sin rediseños mayores)

- `pricing.rateTable` + `premiumByState` + `fees` + `triaPct` → tool de **estimación de prima** (tabla GL de RPS, override NJ).
- `coverages.limits/limitTiers/deductible` → tool de **validación de límites/deducibles**.
- `submission` (forms, apps, excelColumns, questionnaire, estimates) → tool de **checklist de submission** y generación de paquetes.
- `bor` + `additionalAuthorities` → tool de **BOR/AOR y binding**.
- `discounts`, `financing` → tool de **optimización de costo/pago**.
- `service.contacts`, `referrals` → tool de **contacto/routing** (Property → Parker Cumbo).
- `crossMarketRules` + `technology.usdotMatch` → tool de **elegibilidad externa** (USDOT/Safer/CAB).
- `raw.rawText` en cada categoría → el agente siempre puede razonar sobre el matiz no estructurado original.
- Nuevas líneas/categorías se agregan como sub-esquemas opcionales en `guidelineSets` sin tocar `markets` ni el pre-filtrado existente.