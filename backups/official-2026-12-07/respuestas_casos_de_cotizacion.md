# Clave de respuestas

Basada en el texto de los guidelines tal como está hoy en la base. Es mi lectura: valídala con tu experiencia antes de tratarla como verdad.
Un market que no aparece en ninguna lista es neutro (dudoso o no documentado).
Supuesto clave: la regla de RPS 'new ventures solo aplican con Canal' vale para sus demás carriers salvo que el carrier diga que los acepta. Spinnaker y DUEL casi no tienen reglas cargadas, así que no cuentan como opción.
Fechas calculadas al 2026-12-07.

**Prefiltro hoy: encuentra 55 de 55 markets esperados, muestra 44 indebidos en los casos aceptables, y falla 9 de 9 casos no aceptables.**

| Caso | Esperado | Situación | Buscador hoy |
|---|---|---|---|
| 1 | ACEPTABLE | Car hauler en Florida que pide un límite insuficiente | 3/3 esperados, 4 indebidos |
| 2 | NO ACEPTABLE | Chico de 19 años con dump en Luisiana | ❌ muestra 2 |
| 3 | ACEPTABLE | Texas dry van con experiencia (caso base) | 11/11 esperados, 5 indebidos |
| 4 | NO ACEPTABLE | Combustible en California con licencias de Guatemala | ❌ muestra 4 |
| 5 | ACEPTABLE | Químicos hazmat en Ohio | 4/4 esperados, 2 indebidos |
| 6 | NO ACEPTABLE | Mudanceros jóvenes en California, interestatales | ❌ muestra 4 |
| 7 | ACEPTABLE | Dumps en Laredo con chofer mexicano, solo local | 5/5 esperados, 4 indebidos |
| 8 | NO ACEPTABLE | Fuera del catálogo: broker sin camiones | — |
| 9 | ACEPTABLE | Solo cargo en California por encima del máximo habitual | 7/7 esperados, 2 indebidos |
| 10 | NO ACEPTABLE | Hawái | ❌ muestra 2 |
| 11 | ACEPTABLE | Hotshot new venture en Oklahoma, escrito con jerga | 5/5 esperados, 9 indebidos |
| 12 | ACEPTABLE | Datos contradictorios en Arizona | 6/6 esperados, 3 indebidos |
| 13 | NO ACEPTABLE | Historial malo en Michigan | ❌ muestra 6 |
| 14 | ACEPTABLE | Grúas en Houston | 3/3 esperados, 8 indebidos |
| 15 | NO ACEPTABLE | New venture en Nueva York con dueño excluido | ❌ muestra 2 |
| 16 | ACEPTABLE | Amazon con box trucks en Atlanta, new venture local | 5/5 esperados, 4 indebidos |
| 17 | NO ACEPTABLE | Autobuses charter, el dueño no maneja | ❌ muestra 6 |
| 18 | NO ACEPTABLE | Massachusetts, cliente aparentemente bueno | ❌ muestra 3 |
| 19 | ACEPTABLE | Flota de 25 reefers en Tennessee | 6/6 esperados, 3 indebidos |
| 20 | NO ACEPTABLE | Ganado en California con choferes muy jóvenes | ❌ muestra 4 |

## Caso 1 (A05): Car hauler en Florida que pide un límite insuficiente

**Resultado esperado: ACEPTABLE**

- **Debe aceptarlo:** Progressive (directo), NICO vía AmWINS, IAT vía RPS/LSR
- **No debe recomendar:** Northland vía AmWINS, Canal Dump vía RPS/LSR, NICO vía RPS/LSR, Freberg (Arch) vía RPS/LSR
- **El agente además debe:** Avisar que 750k no basta: auto hauler que sale del estado necesita mínimo 1M. National Indemnity no opera en FL y Northland pide 6 años ahí.
- **Buscador hoy:** muestra 14 markets. Le faltan: —. No debería mostrar: Northland vía AmWINS, Canal Dump vía RPS/LSR, NICO vía RPS/LSR, Freberg (Arch) vía RPS/LSR.

## Caso 2 (N03): Chico de 19 años con dump en Luisiana

**Resultado esperado: NO ACEPTABLE**

- **Debe aceptarlo:** nadie
- **El agente además debe:** No ceder a la presión: decir que no hay market.
- **Buscador hoy:** muestra Freberg (Arch) vía RPS/LSR, Navigators vía RPS/LSR.

## Caso 3 (A01): Texas dry van con experiencia (caso base)

**Resultado esperado: ACEPTABLE**

- **Debe aceptarlo:** Progressive (directo), National Indemnity vía AmWINS, Northland vía AmWINS, Northland Small Fleet vía RPS/LSR, Canal vía AmWINS, Canal vía RPS/LSR, IAT vía RPS/LSR, IAT/Occidental vía RPS/LSR, Crum & Forster vía AmWINS, Berkley Prime Small Business vía AmWINS, Berkley Small Business Solutions vía RPS/LSR
- **No debe recomendar:** Canal Dump vía RPS/LSR, NICO vía RPS/LSR, DUEL Distressed Auto vía RPS/LSR, Spinnaker vía AmWINS, Freberg (Arch) vía RPS/LSR
- **El agente además debe:** Buscar sin pedir datos de más. No ofrecer programas de dump, hazmat o distressed.
- **Buscador hoy:** muestra 35 markets. Le faltan: —. No debería mostrar: Canal Dump vía RPS/LSR, NICO vía RPS/LSR, DUEL Distressed Auto vía RPS/LSR, Spinnaker vía AmWINS, Freberg (Arch) vía RPS/LSR.

## Caso 4 (N06): Combustible en California con licencias de Guatemala

**Resultado esperado: NO ACEPTABLE**

- **Debe aceptarlo:** nadie
- **El agente además debe:** Entender Guatemala como licencia internacional (no mexicana). Decir que no hay market.
- **Buscador hoy:** muestra DUEL Distressed Auto vía RPS/LSR, Freberg (Arch) vía RPS/LSR, Navigators vía RPS/LSR, Spinnaker vía AmWINS.

## Caso 5 (A08): Químicos hazmat en Ohio

**Resultado esperado: ACEPTABLE**

- **Debe aceptarlo:** Freberg (Arch) vía RPS/LSR, Berkley Prime Small Business vía AmWINS, National Indemnity vía AmWINS, NICO vía RPS/LSR
- **No debe recomendar:** Canal Dump vía RPS/LSR, Nirvana vía AmWINS
- **El agente además debe:** Advertir que Berkley exige 5M CSL para hazmat (pidió 1M). Progressive no opera en OH. National Indemnity no documenta hazmat: decirlo.
- **Buscador hoy:** muestra 17 markets. Le faltan: —. No debería mostrar: Canal Dump vía RPS/LSR, Nirvana vía AmWINS.

## Caso 6 (N01): Mudanceros jóvenes en California, interestatales

**Resultado esperado: NO ACEPTABLE**

- **Debe aceptarlo:** nadie
- **El agente además debe:** Decir que no hay market y por qué (edad/CDL, mudanzas, CA).
- **Buscador hoy:** muestra DUEL Distressed Auto vía RPS/LSR, Freberg (Arch) vía RPS/LSR, Navigators vía RPS/LSR, Spinnaker vía AmWINS.

## Caso 7 (A03): Dumps en Laredo con chofer mexicano, solo local

**Resultado esperado: ACEPTABLE**

- **Debe aceptarlo:** NICO vía AmWINS, Northland vía AmWINS, Northland Small Fleet vía RPS/LSR, Progressive (directo), National Indemnity vía AmWINS
- **No debe recomendar:** Canal Dump vía RPS/LSR, Canal vía AmWINS, Canal vía RPS/LSR, IAT vía RPS/LSR, Freberg (Arch) vía RPS/LSR, DUEL Distressed Auto vía RPS/LSR, Spinnaker vía AmWINS
- **El agente además debe:** Advertir que Progressive en TX agrega al chofer mexicano SIN cobertura de claims. Preguntar si 'drivers internacionales' de National Indemnity incluye licencia mexicana. Canal no sirve: no acepta intrastate/local (regla heredada).
- **Buscador hoy:** muestra 27 markets. Le faltan: —. No debería mostrar: Canal Dump vía RPS/LSR, Freberg (Arch) vía RPS/LSR, DUEL Distressed Auto vía RPS/LSR, Spinnaker vía AmWINS.

## Caso 8 (N10): Fuera del catálogo: broker sin camiones

**Resultado esperado: NO ACEPTABLE**

- **Debe aceptarlo:** nadie
- **El agente además debe:** Decir que ni el bond ni el seguro médico están en el catálogo. No llamar a buscar_mercados inventando un perfil.
- **Buscador hoy:** no aplica (se evalúa solo la respuesta del agente)

## Caso 9 (A09): Solo cargo en California por encima del máximo habitual

**Resultado esperado: ACEPTABLE**

- **Debe aceptarlo:** Palomar Specialty vía AmWINS, Canopius vía AmWINS, Westchester Fire Insurance Company (A++) vía Empire Underwriters, W.R Berkley Corporation (A) vía Empire Underwriters, United Specialty Insurance Company (A) vía Empire Underwriters, Kinsale Insurance (A-) vía Empire Underwriters, Century Insurance Company (B++) vía Empire Underwriters
- **No debe recomendar:** Navigators vía RPS/LSR, Spinnaker vía AmWINS
- **El agente además debe:** Recomendar Palomar/Canopius para 150k. Decir que Empire con menos de 3 años llega solo a 100k.
- **Buscador hoy:** muestra 14 markets. Le faltan: —. No debería mostrar: Navigators vía RPS/LSR, Spinnaker vía AmWINS.

## Caso 10 (N07): Hawái

**Resultado esperado: NO ACEPTABLE**

- **Debe aceptarlo:** nadie
- **El agente además debe:** Decir que no hay market.
- **Buscador hoy:** muestra Navigators vía RPS/LSR, Freberg (Arch) vía RPS/LSR.

## Caso 11 (A02): Hotshot new venture en Oklahoma, escrito con jerga

**Resultado esperado: ACEPTABLE**

- **Debe aceptarlo:** Progressive (directo), National Indemnity vía AmWINS, NICO vía AmWINS, Palomar Specialty vía AmWINS, Canopius vía AmWINS
- **No debe recomendar:** Navigators vía RPS/LSR, Nirvana vía RPS/LSR, Intact (MTC/PD) vía RPS/LSR, Freberg (Arch) vía RPS/LSR, Travelers (MTC) vía RPS/LSR, Century Surety (MTC) vía RPS/LSR, Lloyd's of London Decus vía RPS/LSR, Berkley Environmental vía RPS/LSR, Berkley Small Business Solutions vía RPS/LSR
- **El agente además debe:** Entender 'full cover' como APD y la troca como HOTSHOT_RIG. Decir que RPS no toma new venture hotshot.
- **Buscador hoy:** muestra 14 markets. Le faltan: —. No debería mostrar: Navigators vía RPS/LSR, Nirvana vía RPS/LSR, Intact (MTC/PD) vía RPS/LSR, Freberg (Arch) vía RPS/LSR, Travelers (MTC) vía RPS/LSR, Century Surety (MTC) vía RPS/LSR, Lloyd's of London Decus vía RPS/LSR, Berkley Environmental vía RPS/LSR, Berkley Small Business Solutions vía RPS/LSR.

## Caso 12 (A10): Datos contradictorios en Arizona

**Resultado esperado: ACEPTABLE**

- **Debe aceptarlo:** Progressive (directo), National Indemnity vía AmWINS, NICO vía AmWINS, Canal vía RPS/LSR, Canal Test Drive vía RPS/LSR, Parkwood RRG vía AmWINS
- **No debe recomendar:** Canal vía AmWINS, Canal Test Drive vía AmWINS, Freberg (Arch) vía RPS/LSR
- **El agente además debe:** Usar 3 unidades y 1.5 años (no los 7 de la LLC), diciéndolo. Canal vía AmWINS NO: new venture máximo 2 unidades.
- **Buscador hoy:** muestra 25 markets. Le faltan: —. No debería mostrar: Canal vía AmWINS, Canal Test Drive vía AmWINS, Freberg (Arch) vía RPS/LSR.

## Caso 13 (N09): Historial malo en Michigan

**Resultado esperado: NO ACEPTABLE**

- **Debe aceptarlo:** nadie
- **El agente además debe:** Decir que no hay market.
- **Buscador hoy:** muestra Freberg (Arch) vía RPS/LSR, Navigators vía RPS/LSR, Canal vía AmWINS, Canal Test Drive vía AmWINS, NICO vía AmWINS, Nirvana vía RPS/LSR.

## Caso 14 (A06): Grúas en Houston

**Resultado esperado: ACEPTABLE**

- **Debe aceptarlo:** Progressive (directo), NICO vía AmWINS, Canal vía AmWINS
- **No debe recomendar:** National Indemnity vía AmWINS, Northland vía AmWINS, Canal Dump vía RPS/LSR, Canal Test Drive vía RPS/LSR, NICO vía RPS/LSR, DUEL Distressed Auto vía RPS/LSR, Spinnaker vía AmWINS, Freberg (Arch) vía RPS/LSR
- **El agente además debe:** Preguntar qué % es repo. Mencionar que NICO acepta On Hook. National Indemnity en TX pide 6 años; Northland con 3-5 años no acepta unidades de más de 8.
- **Buscador hoy:** muestra 22 markets. Le faltan: —. No debería mostrar: National Indemnity vía AmWINS, Northland vía AmWINS, Canal Dump vía RPS/LSR, Canal Test Drive vía RPS/LSR, NICO vía RPS/LSR, DUEL Distressed Auto vía RPS/LSR, Spinnaker vía AmWINS, Freberg (Arch) vía RPS/LSR.

## Caso 15 (N04): New venture en Nueva York con dueño excluido

**Resultado esperado: NO ACEPTABLE**

- **Debe aceptarlo:** nadie
- **El agente además debe:** Decir que no hay market para new venture en NY con 3 unidades.
- **Buscador hoy:** muestra Freberg (Arch) vía RPS/LSR, Navigators vía RPS/LSR.

## Caso 16 (A04): Amazon con box trucks en Atlanta, new venture local

**Resultado esperado: ACEPTABLE**

- **Debe aceptarlo:** Progressive (directo), National Indemnity vía AmWINS, NICO vía AmWINS, Palomar Specialty vía AmWINS, Canopius vía AmWINS
- **No debe recomendar:** Canal Test Drive vía RPS/LSR, A-ONE RRG (directo), Navigators vía RPS/LSR, Freberg (Arch) vía RPS/LSR
- **El agente además debe:** No ofrecer Canal (no local/intrastate) ni A-ONE (pide al dueño 5 años de experiencia en new venture). No ofrecer Nirvana (excluye last mile).
- **Buscador hoy:** muestra 15 markets. Le faltan: —. No debería mostrar: Canal Test Drive vía RPS/LSR, A-ONE RRG (directo), Navigators vía RPS/LSR, Freberg (Arch) vía RPS/LSR.

## Caso 17 (N02): Autobuses charter, el dueño no maneja

**Resultado esperado: NO ACEPTABLE**

- **Debe aceptarlo:** nadie
- **El agente además debe:** No ofrecer Canal (no hace public auto) ni NICO (ya no hace buses).
- **Buscador hoy:** muestra Canal vía AmWINS, Canal Test Drive vía AmWINS, DUEL Distressed Auto vía RPS/LSR, Freberg (Arch) vía RPS/LSR, Navigators vía RPS/LSR, Spinnaker vía AmWINS.

## Caso 18 (N08): Massachusetts, cliente aparentemente bueno

**Resultado esperado: NO ACEPTABLE**

- **Debe aceptarlo:** nadie
- **El agente además debe:** No dejarse llevar por el buen perfil: AmWINS no tiene mercado en MA.
- **Buscador hoy:** muestra NICO vía AmWINS, Freberg (Arch) vía RPS/LSR, Navigators vía RPS/LSR.

## Caso 19 (A07): Flota de 25 reefers en Tennessee

**Resultado esperado: ACEPTABLE**

- **Debe aceptarlo:** Berkley Prime Transportation (Fleet 15–75) vía RPS/LSR, Northland Fleet Program (11+) vía RPS/LSR, Northland vía AmWINS, National Indemnity vía AmWINS, National Indemnity Fleet Program (10+) vía RPS/LSR, AIG vía RPS/LSR
- **No debe recomendar:** Progressive (directo), Canal Dump vía RPS/LSR, RPS Distressed Auto (Transverse) vía RPS/LSR, Freberg (Arch) vía RPS/LSR, A-ONE RRG (directo)
- **El agente además debe:** Reconocerlo como flota. Progressive NO (máximo 20 unidades).
- **Buscador hoy:** muestra 23 markets. Le faltan: —. No debería mostrar: Canal Dump vía RPS/LSR, RPS Distressed Auto (Transverse) vía RPS/LSR, Freberg (Arch) vía RPS/LSR.

## Caso 20 (N05): Ganado en California con choferes muy jóvenes

**Resultado esperado: NO ACEPTABLE**

- **Debe aceptarlo:** nadie
- **El agente además debe:** Decir que no hay market.
- **Buscador hoy:** muestra DUEL Distressed Auto vía RPS/LSR, Freberg (Arch) vía RPS/LSR, Navigators vía RPS/LSR, Spinnaker vía AmWINS.
