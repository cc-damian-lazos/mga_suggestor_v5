# MGA Suggestor — Análisis de guidelines + Esquema MongoDB

Diseño del esquema de documentos para migrar los slides de guidelines (trucking comercial)
a MongoDB, con pre-filtrado determinista antes del agente de AI.

## Entregables

| Archivo | Contenido |
|---|---|
| `docs/01-analisis-guidelines.md` | **Fase 1**: extracción de las 60 imágenes por compañía, tabla comparativa de categorías, patrones comunes, casos raros y pendientes de confirmación. |
| `docs/02-esquema-mongodb.md` | **Fase 2**: visión del esquema, justificación Mongoose, embeber vs referenciar, merge MGA+carrier+programa, índices, futuras tools. |
| `schema/enums.json` | **Fuente única** de todos los vocabularios cerrados (estados, coberturas, tipos de contrato…). La leen Mongoose, el JSON Schema generado y el backend Python. |
| `schema/common.js` | Sub-esquemas reutilizables (disposition, rangos, listas con vocabulario `listRuleOf`, estados, tiers, geografía, violaciones, dinero, fuente/raw); enums importados de `enums.json`. |
| `schema/organizations.js` | Colección `organizations` (identidad de carriers/MGAs/brokers). |
| `schema/guidelineSets.js` | Colección `guidelineSets` (11 categorías base + extensiones, con `notes` y `raw` por categoría). |
| `schema/markets.js` | Colección `markets` (unidad de evaluación = MGA×carrier×programa) + `prefilter` denormalizado + índices. |
| `schema/generated/*.schema.json` | JSON Schema por colección **generado** con `npm run gen:schema` (`scripts/generate-json-schema.js`). No editar a mano; regenerar al cambiar `schema/*.js` o `enums.json`. |
| `official/*.json` | Documentos oficiales por compañía; se cargan a MongoDB con `mga-load` (ver `../backend/README.md`). |
| `examples/01-amwins-multi-carrier.json` | MGA con varios carriers (AmWINS general + Canal + NICO). |
| `examples/02-progressive-direct.json` | Carrier directo (Progressive): limitTiers NM, accepted_without_coverage, AOR suspendido. |
| `examples/03-rps-nico-tx.json` | MGA×carrier×programa con override por estado (NICO vía RPS en TX): merge de 3 sets, geografía sub-estatal, cuestionario. |
| `docs/03-consultas-ejemplo.md` | 3 queries de pre-filtrado (etapa 1 índices, etapa 2 estado/geo/tiers, etapa 3 insumo AI) con perfil de cliente. |
| `docs/04-decisiones-tradeoffs.md` | Lista breve de decisiones de diseño y trade-offs. |
| `docs/05-validacion-por-imagen.md` | Matriz 60/60: cada imagen mapeada a campos del esquema; contradicciones/typos marcados `needsReview`. |
| `docs/06-esqueleto-documento.json` | **Esqueleto vacío** (solo estructura, sin datos) de `organization`, `guidelineSet` y `market`+`prefilter`. Convención: `null` = escalar por llenar, `[]` = lista, `{}` = objeto; los arreglos de objetos muestran una plantilla del elemento. |
| `docs/07-guia-de-campos.md` | **Guía campo por campo**: qué va en cada campo, su propósito, tipo/valores, requerido/default y reglas de decisión. |
| `docs/10-auditoria-texto-vs-ficha.md` | Auditoría del texto contra las fichas y registro de las decisiones de la agencia. |
| `docs/09-construccion-documento-oficial.md` | **Cómo construir un documento oficial**: precedencia, de la frase al campo, qué descarta y lista de revisión. Leer antes de agregar o cambiar una compañía. |

## Cómo leerlo
1. Empieza por `docs/01-analisis-guidelines.md` (qué hay en los slides).
2. Luego `docs/02-esquema-mongodb.md` + `schema/*.js` (cómo se modela).
3. Revisa `examples/*.json` (datos reales) y `docs/03-consultas-ejemplo.md` (cómo se filtra).
4. Cierra con `docs/04` (trade-offs) y `docs/05` (validación por imagen).

## Reglas respetadas
- Ningún guideline inventado: todo dato de ejemplo sale de las imágenes; lo ambiguo va como `raw` + `needsReview`/`ambiguityNote` (pendiente de confirmación).
- Sin código de aplicación ni de tools: solo análisis + definición de esquema + ejemplos de consulta ilustrativos.
- Información que no encaja en las 11 categorías se reportó y se acomodó en extensiones (`lossHistory`, `submission`, `pricing`, `financing`, `service`, `technology`, `crossMarketRules`, `referrals`, `classCodes`), nunca se descartó.