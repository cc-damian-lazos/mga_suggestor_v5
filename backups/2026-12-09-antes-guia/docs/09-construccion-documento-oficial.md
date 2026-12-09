# Cómo construir el documento oficial de una MGA o compañía

Guía para crear o modificar un archivo de `official/`. El detalle de cada campo está en
[07-guia-de-campos.md](07-guia-de-campos.md).

## 1. La idea que evita casi todos los errores

Cada guideline se guarda **dos veces**:

| Dónde | Para qué | Quién lo lee |
|---|---|---|
| `guidelineSets` | Texto original (`raw`) y su estructura | El agente, al confirmar y citar |
| `markets[].prefilter` (la "ficha") | Datos tipados para filtrar | El buscador (`buscar_mercados`) |

**El buscador solo mira la ficha.** La ficha se escribe a mano (solo `additionalContracts` se
comprueba contra los sets). Una regla que está en el texto pero no en la ficha **no existe**
para el buscador, y propondrá un market que va a rechazar al cliente.

Regla de trabajo: por cada frase que excluya o condicione a un cliente, tiene que haber un campo
de la ficha que la represente, en **cada market al que aplica**. Si no se puede representar,
va en `reviewFlags` y se anota en la sección 8.

## 2. Estructura del archivo

```
{ "organizations": [...],   // MGA y carriers (identidad, sin reglas)
  "guidelineSets": [...],   // las reglas, por capas
  "markets":       [...] }  // una vía de colocación = MGA x carrier x programa
```

Capas, de general a específica, en `markets[].guidelineSets`:

```
[ mga_general, carrier, program ]
```

## 3. Precedencia

1. **Lo específico puede anteponerse a lo general.** Si el texto del market o del carrier dice algo
   distinto a la regla general de la MGA o de la compañía, gana lo específico, en su alcance.
2. **Lo que el market no menciona, se hereda.** El silencio no es una excepción.
   Ejemplo: RPS no acepta new ventures salvo que el carrier diga que sí. Un carrier de RPS que no
   habla de new ventures los excluye (`newBusiness: "excluded"`, `min: 2`), no "caso por caso".
3. **Las exclusiones se suman** entre capas.
4. **Las capas por estado se suman** a la regla general y solo aplican en esos estados.
5. Una lista genérica de estados no cuenta como excepción a una regla que habla de una condición
   concreta ("sin AL en CA con menos de 10 unidades"). Para ser excepción, el texto del market
   tiene que hablar de esa condición (Canal: "California solo flotas de 1–10").
6. Si lo general y lo específico se contradicen y no está claro cuál gana: `case_by_case` con las
   dos versiones en la nota, y preguntar.

## 4. De la frase al campo

| La guideline dice... | Va en la ficha como |
|---|---|
| "Opera en AZ, TX y NM" | `states`, `statesMode: "listed"` |
| "Todos los estados donde hay licencia, excepto MI y NY" | `statesMode: "all_licensed"` + `excludedStates` |
| "No es mercado para NJ, NY, MA" (regla de la MGA) | quitarlos de `states` o ponerlos en `excludedStates` en **todos** sus markets |
| "Mínimo 3 años" / "No new ventures" | `yearsInBusiness.min` y `newBusiness: "excluded"` |
| "No hace autobuses / public auto" | `operationTypes.excluded: ["PUBLIC_AUTO"]` (cubre bus, charter, school y NEMT) |
| "Programa solo para dump" | `requiresAny` |
| "FL y LA exigen operación interestatal" | `conditionalRules` con `states` + `interstate: false` |
| "New venture no puede hacer hotshot" | `conditionalRules` con `underYears` + `operationTypes` |
| "Sin AL en CA con menos de 10 unidades" | `conditionalRules` con `states` + `unitsUnder` + `removesCoverages` |
| "Radio local no aceptado" | `operationRadius` (`localAllowed`, `intrastateAllowed`) |
| "Case by case" / "lo ve el underwriter" | `caseByCase` o `effect: "case_by_case"` |
| "Preferiblemente..." | `preferred...` o nota. Nunca descarta |

## 5. Qué descarta y qué no

Esto decide qué campo usar. Elegir el campo equivocado deja la regla sin efecto.

| Campo | Efecto en el buscador |
|---|---|
| `states`, `excludedStates` | Descarta |
| `excluded` de una lista | Descarta |
| `requiresAny` | Descarta si el cliente declara su operación y no coincide |
| `conditionalRules` con `effect: "excluded"` | Descarta si se cumplen **todas** las condiciones |
| `accepted` con `allowAny: false` | **No descarta**: deja "revisar" |
| `stateRules` | **No descarta**: solo notas y "revisar" |
| Market sin `coverages.offered` | No se propone: aparece aparte en `sinInformacion` |
| `reviewFlags` y `note` | **No descarta**: solo informan |
| Dato que el cliente no dio | **No descarta**: "falta confirmar" |

### `requiresAny`

El cliente debe coincidir en al menos una señal:

```json
"requiresAny": { "unitTypes": ["DUMP_TRUCK"], "operationTypes": ["DUMP"], "commodities": ["SAND_GRAVEL"] }
```

### `conditionalRules`

```json
{ "states": ["FL", "LA"], "interstate": false, "effect": "excluded",
  "note": "AmWINS (general): FL y LA exigen operación interestatal" }
```

Condiciones disponibles (se unen con **Y**): `states`, `underYears` (new venture o menos de N
años), `unitsUnder`, `interstate`, `limitedRadius`, `ownerDrives`. Las listas `unitTypes`,
`trailerTypes`, `operationTypes` y `commodities` forman **una sola** condición: basta coincidir en
una. Con `removesCoverages` la regla solo quita esas coberturas.

La `note` empieza diciendo de dónde viene la regla, por ejemplo `RPS (general): ...`.

## 6. Pasos para agregar o modificar

1. Transcribir el texto a `raw` en el set que corresponde (general, carrier o programa).
2. Estructurar el set. Lo dudoso o contradictorio: `needsReview: true`, sin adivinar.
3. Crear la ficha de cada market leyendo **todas** sus capas.
4. Recorrer cada regla del set general y decidir, market por market: se hereda o el market dice
   otra cosa.
5. Validar sin escribir (desde `backend/`):
   ```bash
   .venv/bin/mga-load --dry-run
   ```
6. Probar al menos un cliente que **deba pasar** y uno que **deba ser rechazado** por cada regla
   nueva. Añadirlos a `pruebas/casos.py`.
7. Cargar y medir:
   ```bash
   .venv/bin/mga-load
   ```
   ```bash
   .venv/bin/python -m pytest -q
   ```
   ```bash
   .venv/bin/python ../pruebas/casos.py
   ```

Nunca editar Mongo a mano: la siguiente carga reemplaza los documentos con los de `official/`.
Si cambia `schema/*.js`, correr `npm run gen:schema` en `guidelines/`.

## 7. Lista de revisión de cada market

- [ ] Tiene `coverages.offered`. Sin coberturas documentadas el market no se propone (`sinInformacion`).
- [ ] Aunque no tenga coberturas, hereda las reglas generales de su MGA.
- [ ] Si el texto da una lista de estados, es `listed`, no `all_licensed`.
- [ ] Si es `all_licensed` con excepciones, tiene `excludedStates`.
- [ ] No ofrece ningún estado que excluya su MGA o carrier.
- [ ] La postura sobre new ventures sale de su texto o de la regla general, no de un valor por defecto.
- [ ] Si es un programa de nicho (dump, grúas, hazmat, buses), tiene `requiresAny`.
- [ ] Los mínimos y máximos de unidades, años, edad y CDL están en su campo, no solo en una nota.
- [ ] Cada regla general con condiciones está en `conditionalRules`, o el texto del market la cambia.
- [ ] `needsReview` y `reviewNotes` recogen las dudas.

El cargador solo comprueba automáticamente la estructura, las referencias, los contratos
adicionales y los **estados excluidos** (según `accessStates` de los sets). Lo demás depende de
esta lista y de los casos de prueba.

## 8. Reglas que la ficha todavía no puede expresar

- Porcentajes de exposición (p. ej. "mínimo 25% hazmat").
- "Unidades no pueden superar el número de drivers".
- Límite de responsabilidad solicitado (p. ej. $5M exige 3 años).
- Ciudad "o alrededores": hoy se marca `case_by_case` para el estado entero.

Van en `reviewFlags` o `note` para que el agente las revise. Si empiezan a causar errores, hay que
ampliar el esquema.
