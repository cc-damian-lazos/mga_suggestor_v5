# Decisiones de diseño y trade-offs (lista breve)

1. **Unidad de evaluación = `market` (MGA|directo × carrier × programa), no carrier global.**
   Justificación: el mismo carrier vía dos MGAs tiene reglas/estados distintos (NICO, Canal, Northland, C&F, IAT). Trade-off: más documentos y posible duplicación de contenido entre MGAs; se mitiga referenciando `guidelineSets` reutilizables.

2. **Tres colecciones: `organizations` / `guidelineSets` / `markets`.**
   Justificación: separa identidad, contenido y acceso; permite versionar guidelines una vez y reusarlos. Trade-off: joins en escritura y necesidad de recalcular prefilter; se acepta porque la lectura caliente es una sola colección.

3. **MGA general como `guidelineSet scope:'mga_general'` referenciado (no embebido por carrier).**
   Justificación: modela "guidelines invariables de la MGA + por carrier" sin duplicar; merge explícito por precedencia. Trade-off: hay que combinar al evaluar; se resuelve denormalizando el resultado en `prefilter`.

4. **`prefilter` denormalizado en `markets` (embed) vs contenido normalizado en `guidelineSets` (ref).**
   Justificación: pre-filtrado determinista indexado sin `$lookup`; contenido rico y crudo para AI por separado. Trade-off: inconsistencia temporal si un set cambia y no se recalcula; se controla con `prefilterVersion` + job de rebuild.

5. **Exclusiones como listas + `$nin`, inclusión como `allowAny`/`$all`, case-by-case como lista aparte que NO filtra duro.**
   Justificación: consultas de match reales y simples; los matices CBC llegan al agente marcados (`reviewFlags`). Trade-off: un CBC puede ser en realidad un "no" → el agente debe confirmarlo con el raw; nunca se asume.

6. **`unlimited`/`no aplica` como booleanos/`null` explícitos, no strings mágicos.**
   Justificación: no rompe filtros numéricos ni enums. Trade-off: más campos; se compensa con sub-esquema `NumericRule` reutilizable.

7. **Disposiciones enriquecidas (`accepted_without_coverage`, `suspended`, `preferred`).**
   Justificación: captura matices reales (Progressive TX MX sin cobertura; AOR MD suspendido; "preferiblemente 3 años") sin perderlos ni convertirlos en hard-fail. Trade-off: enum más grande; documentado.

8. **Tiers `when→then` + `overridesPrevious` y `stateRules` para condicionales.**
   Justificación: representa años→units/edad/límite, estado×entidad×units (NM), y "nada de lo anterior aplica" (Canal 2 años). Trade-off: evaluación de tiers en etapa 2 (determinista) en vez de un solo índice; aceptable porque es acotado por estado.

9. **Geografía sub-estatal (`GeoRestriction`: condado/ciudad/ZIP/% millaje/garaging).**
   Justificación: los slides usan condados (Harris, Cameron, Hidalgo, Starr, Brazoria…), ciudades (Houston, Miami) y % de millaje (LA ≤25%, FL <50% local). `postalCode` de primera clase + condado en etapa 2. Trade-off: requiere dato de condado/ZIP del cliente; si falta, se marca review.

10. **Conservar `raw.rawText` + `notes` por categoría y `needsReview`/`ambiguityNote`.**
    Justificación: cero pérdida de información y trazabilidad al slide; el agente razona sobre el original; contradicciones y typos quedan explícitos, no asumidos. Trade-off: documentos más grandes; se acepta (texto es el activo).

11. **Contradicciones del slide NO se resuelven por AI en el esquema: se modelan ambas + flag.**
    Justificación: regla de trabajo "no inventar". Trade-off: el suggestor debe mostrar "pendiente de confirmación" en esos mercados hasta que un humano valide.

12. **Catálogos tipados (WC class codes, CG GL codes, NAIC/SIC, ELD providers, hazmat classes) como campos propios.**
    Justificación: no son commodities ni operations; perderlos en `others` los haría no consultables. Trade-off: más enums; se permite `OTHER`+label.

13. **Pricing como `rateTable` + `premiumByState` + `confidentiality:'internal_only'`.**
    Justificación: tabla GL de RPS es interna ("no distribuir"); se guarda pero se marca para no exponerla al asegurado. Trade-off: requiere control de acceso por campo en la tool futura.

14. **`referrals` para no-mercados (Property → Parker Cumbo).**
    Justificación: el slide 33 no es un mercado trucking; descartarlo perdería el contacto. Trade-off: categoría extra; mínima.

15. **Mongoose sobre JSON Schema.**
    Justificación: tipos+enums+defaults+índices+refs en un solo artefacto integrado al runtime Node. Trade-off: acopla a Mongoose; mitigable exportando JSON Schema.