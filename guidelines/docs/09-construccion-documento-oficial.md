# Cómo construir el documento oficial de una MGA o compañía

Guía para pasar de las imágenes de guidelines a los documentos de MongoDB (`official/`). El detalle de
cada campo está en [07-guia-de-campos.md](07-guia-de-campos.md); la historia de cada decisión, en
[10-auditoria-texto-vs-ficha.md](10-auditoria-texto-vs-ficha.md).

## 1. La idea que evita casi todos los errores

Cada guideline se guarda **dos veces**:

| Dónde | Para qué | Quién lo lee |
|---|---|---|
| `guidelineSets` | Texto original (`raw`) y su estructura | El agente, al confirmar y citar |
| `markets[].prefilter` (la "ficha") | Datos tipados para filtrar | El buscador (`buscar_mercados`) |

**El buscador solo mira la ficha.** La ficha se escribe a mano (solo `additionalContracts` se
comprueba contra los sets). Una regla que está en el texto pero no en la ficha **no existe** para el
buscador. Y funciona en los dos sentidos:

- Si falta una **restricción**, se propone un market que va a rechazar al cliente.
- Si falta algo que el market **sí toma**, el market sale como "alternativo" y el vendedor no lo ve.

Regla de trabajo: por cada frase que excluya, condicione **o acepte** algo, tiene que haber un campo de
la ficha que la represente, en **cada market al que aplica**. Si no se puede representar, va en
`reviewFlags` y se anota en la sección 12.

## 2. Leer las láminas

1. Transcribir **literal** en `raw`, con archivo, lámina y sección. Nunca corregir el texto original.
2. El **título de la sección define el alcance**. "Para Dumps" limita sus requisitos a dumps; un bloque
   "New Mexico, 1 año de cobertura previa" limita los suyos a ese estado y a ese caso.
3. Mirar el **diseño**, no solo el texto: dos columnas puestas lado a lado pueden ser en realidad una
   escalera por años (Canal: lo prohibido de `amwins_6` es solo para clientes con 1 año o menos).
4. Si dos láminas del mismo market traen **listas de estados distintas**, no se contradicen: cada una
   (estados, coberturas y reglas) rige para sus estados → `stateVariants` (NICO, `amwins_8` y `amwins_9`).
5. Cada lámina puede repetir las coberturas: son las de esa lámina, no una lista global.
6. No inventar. Lo ilegible, dudoso o contradictorio se marca (`needsReview`) y se pregunta (sección 9).

## 3. Estructura de los archivos

```
{ "organizations": [...],   // MGA y carriers (identidad, sin reglas)
  "guidelineSets": [...],   // las reglas, por capas
  "markets":       [...] }  // una vía de colocación = MGA x carrier x programa
```

Capas, de general a específica, en `markets[].guidelineSets`:

```
[ mga_general, carrier, program ]
```

`official/agencia.json` es la propia agencia: `licensedStates` son los estados donde puede vender.

## 4. Precedencia

**Regla principal:** las definiciones de la agencia son la **norma estándar del mercado** (p. ej. qué es un new
venture). Si los guidelines de una compañía aclaran algo distinto, así es como ella está dispuesta a considerarlo:
**prevalece su texto**, solo para esa compañía.

1. **Lo específico puede anteponerse a lo general**, solo si el texto del appointment, carrier o programa
   lo dice. Ejemplo: la MGA dice una cosa y la lámina de Nirvana dice otra → manda la de Nirvana.
2. **Lo que el market no menciona de las reglas generales, se hereda.** El silencio no es una excepción.
3. **Las exclusiones se suman** entre capas; las capas por estado o por paquete se suman a la general y
   solo aplican en su alcance. No son contradicciones.
4. Una lista genérica de estados no cuenta como excepción a una regla sobre una condición concreta
   ("sin AL en CA con menos de 10 unidades").
5. Una mención de **competitividad** ("somos competitivos en buses y pickups") no limita ni reemplaza nada.
6. La cadena comercial es agencia → MGA → carrier: se cotiza con un carrier porque hay appointment con la MGA.
7. Si lo general y lo específico se contradicen y no está claro cuál gana: `case_by_case` con las dos
   versiones en la nota, y preguntar.

## 5. De la frase al campo

| La guideline dice... | Va en la ficha como |
|---|---|
| "Opera en AZ, TX y NM" | `states`, `statesMode: "listed"` |
| "Todos los estados donde tenemos licencia, excepto MI y NY" | `statesMode: "all_licensed"` + `excludedStates` (los de la agencia salen de `agencia.json`) |
| "No es mercado para NJ, NY, MA" (regla de la MGA) | quitarlos en **todos** sus markets |
| Dos láminas con listas de estados distintas | `stateVariants` |
| "Mínimo 3 años" / "No new ventures" | `yearsInBusiness.min` y `newBusiness: "excluded"` |
| No dice nada sobre new ventures | `newBusiness: "not_specified"` |
| "New ventures no pueden hacer hotshot, dumps..." | `conditionalRules` con `underYears` + operaciones (solo afecta a new ventures) |
| "En FL y GA deben tener 6 años" | `conditionalRules` con `states` + `underYears` |
| "Pickups con mínimo 3 años (no hotshot ni auto hauler)" | `conditionalRules` con `underYears` + `unitTypes` + `unless` |
| "Dumps: máximo 2 unidades, loss ratio 33%" | `conditionalRules` con `operationTypes` + `unitsOver` / `lossRatioOver` |
| "Hasta 20 unidades; 40 si son completas (con trailer)" | `units.max: 20` + `units.maxWithTrailers: 40` |
| "Unidades de hasta 20 años; más de 15 las revisa el UW" | `vehicleAge.maxYears` + `reviewOverYears` |
| "Licencia mexicana en AL, AR... (TX sin cobertura)" | `drivers.mexicanStates` + `mexicanNoCoverageStates` (fuera de la lista no se acepta) |
| "En esos condados, con menos de N años no" | `geoRestrictions[].excludeUnderYears` |
| "No hace autobuses / public auto" | `operationTypes.excluded: ["PUBLIC_AUTO"]` |
| "No ofrecen MTC para auto haulers" | `conditionalRules` con `removesCoverages` |
| "Programa solo para dump" | `requiresAny` |
| "No puede haber más unidades que drivers" | `conditionalRules` con `unitsOverDrivers` |
| "Dumps: driver mínimo 25 años" | `conditionalRules` con `driverAgeUnder` + operación |
| "Pickups de máximo 6 años" / "modelo 2010 o más nuevo" | `conditionalRules` con `vehicleAgeOver` / `modelYearBefore` |
| "New ventures: máximo 1 violación mayor" | `conditionalRules` con `underYears` + `majorOver` |
| "New ventures..." sin decir años | `conditionalRules` con `underYears: 1` |
| "Sin pérdidas en los últimos 36 meses" (para una operación) | `conditionalRules` con `lossFreeYearsUnder: 3` + operación |
| "Licencia mínimo clase B" | `conditionalRules` con `licenseClassBelow: "B"` |
| "Sin lapso de cobertura" (para todo el market) | `yearsInBusiness.noLapse` |
| Lapso no aceptado solo en un estado u operación, o que se revisa | `conditionalRules` con `coverageLapse: true` |
| "Menos de 19,500 lbs" / "box trucks de 19,000 o más" | `conditionalRules` con `gvwUnder` (no `gvwLbs.min` si se revisa) |
| "Las unidades deben ser igual a los drivers" | dos reglas: `unitsOverDrivers` y `driversOverUnits` |
| "TI siempre con MTC" | `coverages.requiresWith` (queda "revisar": agregar la otra) |
| "DUI debe tener más de 5 años" | `conditionalRules` con `drugAlcoholUnderMonths: 60` |
| "Drivers de 21–22 someter a consideración" | `drivers.minAge` + `reviewUnderAge` (igual `reviewOverAge`, `reviewUnderCdlYears`) |
| "Solo NTL/APD pueden ser new venture" | `conditionalRules` con `coveragesBeyond` |
| "No es posible cotizar Monoline Trailer Interchange" | `coverages.monolineNotAllowed` |
| "Máximo 50% de drivers mexicanos" | `drivers.maxMexicanPct` (descarta aunque la regla sea caso por caso) |
| "Blanket AI solo en TX y OK" | `stateVariants` que reemplaza `additionalContracts` |
| "FL y LA exigen operación interestatal" | `conditionalRules` con `states` + `interstate: false` |
| "Case by case" / "lo ve el underwriter" / "someter a consideración" | `caseByCase` o `effect: "case_by_case"` |
| Prima mínima muy alta | `case_by_case` con la prima en la nota, para que se vea |
| "Preferiblemente..." | nota. Nunca descarta |
| "Fully Earned" | sin reembolso: `refundBasis: "fully_earned"`, aplica a toda la póliza |

Equivalencias y trampas:

- **MTC y cargo** son la misma cobertura. **Cargo van** es un vehículo, no una cobertura.
- Un **tipo de trailer** (dry van, reefer, flatbed) no es un tipo de unidad. Si el market los lista, la
  unidad que los jala (`TRACTOR`) también va en `unitTypes.accepted`.
- **Box truck y straight truck son sinónimos** (confirmado por la agencia, para todos los markets): tienen que dar
  siempre el mismo resultado. El buscador los trata como un solo vehículo (`_UNIDADES_SINONIMAS` en `matching.py`),
  así que basta anotar la palabra que use el texto. No los pongas uno en `accepted` y el otro en `excluded`: si una
  lámina dice "en este programa sí se aceptan box trucks", quita también `STRAIGHT_TRUCK` de `excluded`.
- **DSG, "dirt, sand and gravel", tierra, arena y grava son lo mismo** (confirmado por la agencia). El buscador trata
  `DSG`, `DIRT` y `SAND_GRAVEL` como una sola mercancía (`_NOMBRES_SINONIMOS`), y la operación `SAND_GRAVEL` cuenta
  como la mercancía y al revés. No pongas uno en `accepted` y otro en `excluded`.
- **Logging y lumber son cosas distintas** (confirmado por la agencia). *Logging* es cortar, extraer y transportar
  troncos en bruto desde el bosque: mercancía `TIMBER_LOGS`, que cuenta también como la operación `LOGGING`
  (`_CARGA_Y_OPERACION`). *Lumber* es madera aserrada o procesada (tablas, vigas, productos madereros): `LUMBER`.
  Un market que excluye logging sí puede llevar lumber; solo se excluye `LUMBER` si su texto lo dice
  ("Logging or Lumber Products").
- Un tope escrito bajo una operación (dumps) es de esa operación, no del market entero.

## 6. Qué descarta, qué queda para revisar y qué es "alternativo"

| Resultado | Cuándo | Se muestra al vendedor |
|---|---|---|
| `elegible` | Nada choca | Sí |
| `revisar` | Hay algo caso por caso | Sí, con la condición |
| `alternativo` | Los guidelines **no dicen** algo que podría descartar al cliente | Solo la cantidad; los nombres si los pide |
| `descartado` | El dato del cliente choca con una regla clara | Con el motivo |

| Campo | Efecto en el buscador |
|---|---|
| `states`, `excludedStates` | Descarta |
| `excluded` de una lista | Descarta |
| `requiresAny` | Descarta si el cliente declara su operación y no coincide |
| `conditionalRules` con `effect: "excluded"` | Descarta si se cumplen **todas** las condiciones |
| `caseByCase`, `effect: "case_by_case"`, `stateRules` | "revisar" |
| Valor fuera de `accepted` con `allowAny: false` | "alternativo" |
| Rasgo sensible que la ficha no menciona (aunque `allowAny: true`) | "alternativo" |
| Licencia extranjera, contrato pedido o new venture no documentados | "alternativo" |
| Market sin `coverages.offered` | "alternativo" |
| `reviewFlags` y `note` | Solo informan |
| Dato que el cliente no dio | "falta confirmar"; no descarta |

**Rasgos sensibles** (`_RASGOS` en `backend/src/mga_suggestor/matching.py`): hotshot, dumps, auto hauler,
mudanzas, hazmat y combustible, pasajeros, grúas, ganado, logging, sobredimensionada, casas móviles,
basura, oilfield, última milla, box / straight trucks, pickups, cargo vans, RVs. Para que un market sea opción
para un cliente con uno de estos rasgos, su ficha tiene que **mencionarlo** (aceptado, excluido o caso por
caso). Si el texto dice que lo toma, anótalo en `accepted`. Esto vale también cuando el guideline no menciona
**ningún** tipo de unidad.

Especificaciones por vehículo:

| Vehículo | Si el guideline no lo menciona |
|---|---|
| Tractor | El market sigue siendo opción (es la unidad normal de trucking) |
| Box truck / straight truck | "alternativo" |
| Pickup, dually, cargo van, hotshot, dump, grúa, bus | "alternativo" |

### `requiresAny`

```json
"requiresAny": { "unitTypes": ["DUMP_TRUCK"], "operationTypes": ["DUMP"], "commodities": ["SAND_GRAVEL"] }
```

### `conditionalRules`

```json
{ "states": ["FL", "LA"], "interstate": false, "effect": "excluded",
  "note": "AmWINS (general): FL y LA exigen operación interestatal" }
```

Condiciones (se unen con **Y**): `states`, `underYears`, `lossFreeYearsUnder`, `licenseClassBelow`,
`unitsUnder`, `unitsOver`, `unitsOverDrivers`, `driversOverUnits`, `coverageLapse`, `gvwUnder`,
`drugAlcoholUnderMonths`, `drugAlcoholViolation`,
`lossRatioOver`, `radiusMilesOver`, `radiusMilesUnder`, `interstate`, `limitedRadius`, `ownerDrives`,
`ownerExcluded`, `driverAgeUnder`, `cdlYearsUnder`, `minorOver`, `majorOver`, `accidentsOver`,
`vehicleAgeOver`, `modelYearBefore`, `coveragesBeyond`. Las listas `unitTypes`, `trailerTypes`,
`operationTypes` y `commodities` forman **una sola** condición: basta coincidir en una. `unless` anula la
regla si el cliente coincide. Con `removesCoverages` la regla solo quita esas coberturas. La `note`
empieza diciendo de dónde viene la regla.

### `stateVariants`

```json
{ "states": ["WA"], "note": "En WA solo aplica amwins_9",
  "notDocumented": { "unitTypes": ["PICKUP"] },
  "replace": { "drivers": { "...": "..." } } }
```

`replace` sustituye campos enteros de la ficha en esos estados; `notDocumented` lista lo que solo dice la
otra lámina (el market queda "alternativo").

## 7. Criterios de la agencia

Son decisiones tomadas sobre casos concretos. Aplicarlas igual en casos idénticos; **preguntar** antes de
extenderlas a otro carrier.

Generales:

- Si los guidelines no aclaran algo que podría descartar al cliente, no se presenta como opción.
- Una restricción escrita "para new ventures" solo afecta a new ventures.
- **New venture y nuevo negocio son sinónimos: cero años completos de experiencia.** Un cliente con meses de
  experiencia todavía es nuevo negocio. Si el perfil trae años, mandan sobre la casilla `newVenture`.
  Es la norma estándar (sección 4). **RPS** la define distinto, "menos de 2 años" (`rps_1`), y sus reglas usan
  `underYears: 2`. Igual con los rangos que Canal escribe para una regla (`amwins_6`: "1 año o menos" y "0-2 años").
- Ante un filtro dudoso, sugerir comparar con los guidelines o consultar a un Analista de QC.
- La respuesta al vendedor lleva: resumen del cliente, compañías que sí pueden cotizar, con quién empezar
  (primero quien cubre todas las coberturas pedidas y tiene menos condiciones pendientes; todavía no hay precios
  promedio en la base y no se inventan) y cuántos alternativos hay.
- La agencia solo vende en los estados de `agencia.json`.

Específicas (no generalizar sin preguntar):

| Market | Criterio |
|---|---|
| RPS general | Los new ventures se aceptan bajo revisión (`rps_13`, `rps_14`), salvo los carriers que exigen años |
| A-One | Las vans deben pesar más de 26,000 lbs (`a-one_2`; confirmado por la agencia, 2026-12-14) |
| Canal AmWINS | Con 1 año o menos no hay hotshot, auto hauler ni pickups; pickups sin esas operaciones: 3+ años |
| Canal AmWINS | Box trucks y straight trucks: no se aceptan (no tienen sección propia, como sí las pickups y dumps) |
| Canal AmWINS | Los requisitos de `amwins_7` son solo para dumps. "Arkansas (AK)" es Arkansas (AR) |
| Nirvana AmWINS | Solo flotas de 11+ unidades |
| Parkwood | "New Ventures 0–36 meses" es una regla para new ventures, no el límite del programa |
| DUEL | Solo CA y TX, 1 a 10 unidades |
| Progressive | 100 millas define a un expediter; no es requisito de flotas |
| NICO RPS TX | `rps_5` solo indica dónde es competitivo |
| NICO AmWINS | Cargo vans: solo NICO; en los demás carriers de AmWINS, "revisar" |
| NICO AmWINS | Licencias internacionales: máximo 25 % ("solo uno de 4 o 5 drivers") |
| Northland AmWINS | Dumps en OK, NM, TX y AR: sin pérdidas ni lapsos en 36 meses, drivers de 25+ y licencia mínimo clase B |
| Northland AmWINS | Dumps fuera de OK, NM, TX y AR: "revisar" (aceptado por ahora, 2026-12-14) |
| Northland small fleet RPS | Pickups en TX, WA, FL, GA y NJ: "revisar" (`rps_16` contra `rps_2`; aceptado por ahora, 2026-12-14) |

## 8. Estados

- La lista es del texto: si el market da estados, `listed`; si dice "donde tenemos licencia", `all_licensed`.
- Si el texto dice una cosa y el catálogo del mismo carrier lista menos estados (AIG, `rps_26`), los que
  faltan quedan "revisar".
- Errores de escritura evidentes ("North Carolina (CA)") se normalizan conservando el `raw`. Si cambian el
  resultado ("Arkansas (AK)"), preguntar.

## 9. Dudas, contradicciones y aclaraciones

1. Marcar `needsReview: true` en el `raw` y anotar la duda en `ambiguityNote` y `reviewNotes`.
2. Mientras no haya respuesta, elegir lo prudente: nunca presentar como segura una opción dudosa.
3. Preguntar a la agencia con las dos versiones y una propuesta.
4. Al recibir respuesta: **no tocar `rawText`**; agregar en `ambiguityNote`
   `Aclaración de la agencia (AAAA-MM-DD): ...`, quitar `needsReview` y la nota pendiente, ajustar la ficha
   en todos los markets afectados y agregar una prueba. Única excepción: si la agencia confirma que un texto
   está en la lámina **por error**, se quita del `rawText` y la `ambiguityNote` dice qué se quitó (Pegaso,
   `pegaso_6`: tabla de Auto Liability ya eliminada).

## 10. Pasos para agregar o modificar

1. Transcribir el texto a `raw` en el set que corresponde (general, carrier o programa).
2. Estructurar el set.
3. Crear la ficha de cada market leyendo **todas** sus capas.
4. Recorrer cada regla del set general y decidir, market por market: se hereda o el market dice otra cosa.
5. Buscar rasgos que el texto nombra y la ficha no (desde `backend/`), y revisar cada línea:
   ```bash
   .venv/bin/python scripts/revisar_silencios.py
   ```
6. Validar sin escribir:
   ```bash
   .venv/bin/mga-load --dry-run
   ```
7. Probar al menos un cliente que **deba pasar** y uno que **deba ser rechazado** por cada regla nueva
   (una fila por regla en `tests/test_reglas_texto.py`).
8. Cargar y probar:
   ```bash
   .venv/bin/mga-load
   ```
   ```bash
   .venv/bin/python -m pytest -q
   ```

Nunca editar Mongo a mano: la siguiente carga reemplaza los documentos con los de `official/`.
Si cambia `schema/*.js`, correr `npm run gen:schema` en `guidelines/`.

## 11. Lista de revisión de cada market

- [ ] Tiene `coverages.offered`.
- [ ] Hereda las reglas generales de su MGA y no ofrece estados que su MGA o carrier excluyan.
- [ ] Si el texto da una lista de estados, es `listed`.
- [ ] La postura sobre new ventures sale de su texto o de la regla general (`not_specified` si no hay).
- [ ] Mínimos y máximos de unidades, años, edad, CDL y antigüedad de equipo están en su campo, no en una nota.
- [ ] Los requisitos de la columna "1 año" / "new venture" están como reglas con `underYears`.
- [ ] Un rango "someter a consideración" no descarta: usa los campos `review...`.
- [ ] Una regla bajo "dumps", "pickups" u otra sección lleva esa señal, para no aplicarse a todos.
- [ ] Los requisitos por estado o por operación ("TX: más de 6 años", "dumps: 3 años") están en `conditionalRules`.
- [ ] Las coberturas que no se dan en ciertos estados u operaciones usan `removesCoverages`.
- [ ] Todo lo que el texto dice que toma está en `accepted`.
- [ ] Si es un programa de nicho, tiene `requiresAny`.
- [ ] `needsReview` y `reviewNotes` solo recogen dudas **vigentes**.

## 12. Reglas que la ficha todavía no puede expresar

- Porcentajes de exposición (p. ej. "mínimo 25% hazmat").
- Límite de responsabilidad o de cargo solicitado.
- Condiciones sobre contratos pedidos (p. ej. filings federales con menos de 500 millas).
- Datos solo del owner (edad, violaciones, experiencia), alertas CAB, ISS, inspecciones OOS.
- Aseguradora actual (NICO no cotiza si está con BHHC o Redwood).
- Ciudad "o alrededores": se marca `case_by_case` para el estado entero.
- Duración exacta de un lapso ("hasta 30 días"): el perfil solo dice si lo hubo.
- Si un DUI fue en vehículo comercial o personal: el perfil solo guarda hace cuánto fue.

Van en `reviewFlags` o en la `note` para que el agente las pregunte. Si empiezan a causar errores, hay que
ampliar el esquema y el perfil.
