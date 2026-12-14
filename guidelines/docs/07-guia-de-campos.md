# Guía de campos — qué va en cada campo y para qué sirve

Complemento del esqueleto vacío `docs/06-esqueleto-documento.json`.
Lee primero las convenciones; luego los "ladrillos" compartidos; luego cada colección/categoría.

## 0. Convenciones

- `null` = escalar por llenar. `[]` = lista (vacía si no aplica). `{}` = objeto.
- **Req** = requerido para que el documento sea útil; **Def** = default del schema si se omite.
- **Tres valores lógicos**: un requisito puede *pasar*, *no pasar* o *desconocido*. Si el slide no dice nada de un campo, déjalo `null`/`[]` (= sin restricción), **no** lo llenes con un valor inventado. Si el dato del cliente falta, el match degrada a "revisar", no a "no".
- **Nunca pierdas texto**: todo bloque del slide que no quepa en un campo tipado va a `notes[]` (parafraseado) y/o `raw[]` (texto original). `raw` es la fuente de verdad para el agente y para auditoría.
- **Contradicción / typo / ambigüedad**: conserva ambos valores en `raw`, pon `needsReview:true` y explica en `ambiguityNote`/`reviewNotes`. No elijas uno por tu cuenta.
- **Dispositions** (enum `DISPOSITION`): `accepted` (sí), `excluded` (no), `case_by_case` (submit/refer/UW/"considerar"), `not_applicable` (no menciona), `accepted_without_coverage` (sí pero no cubre claim), `suspended` (temporalmente no), `preferred` (preferencia suave, no requisito).

## 1. Ladrillos compartidos (sub-esquemas)

### SourceRef (`raw[]`) — trazabilidad al slide
| Campo | Qué va / propósito | Tipo | Req |
|---|---|---|---|
| file | nombre del screenshot, p.ej. `amwins_7.png` | String | Sí |
| slide | nº de slide dentro de la compañía | Number | No |
| section | encabezado del bloque ("Para Dumps", "Generalidades") | String | No |
| rawText | texto ORIGINAL tal cual, sin corregir | String | Sí |
| capturedAt / version | fecha y versión impresas en el slide | Date/String | No |
| needsReview | true si el bullet es contradictorio/ambiguo | Boolean | Def false |
| ambiguityNote | qué es dudoso y qué falta confirmar | String | No |

### NumericRule — rangos (años, millas, unidades, edad, GVW, %, score…)
| Campo | Qué va / propósito | Tipo |
|---|---|---|
| min / max | límites numéricos; `null` = sin ese límite | Number |
| unlimited | true si el slide dice "ilimitado/unlimited" (no uses un número gigante) | Boolean |
| notApplicable | true si "no aplica / no restriction" explícito | Boolean |
| unit | unidad: years, miles, units, lbs, months, pct, score | String |
| disposition | si el rango es duro (accepted) o suave/CBC | DISPOSITION |
| note | matiz ("preferiblemente", "verificar") | String |

### ListRule — listas de inclusión/exclusión/CBC
| Campo | Qué va / propósito | Tipo |
|---|---|---|
| mode | `allow_list` (solo lo listado), `exclude_list` (todo menos lo listado), `all`, `all_except` | enum |
| accepted | códigos aceptados (enum de la categoría) | [String] |
| excluded | códigos excluidos | [String] |
| caseByCase | códigos que requieren UW/submit | [String] |
| otherLabels | valores fuera de enum, texto original | [String] |
| note | condición transversal ("solo WI", ">=2 años") | String |

### StateSet — conjunto de estados
| Campo | Qué va | Tipo |
|---|---|---|
| mode | `listed` (lista explícita), `all_except` (todos menos), `all_licensed` (todos donde la agencia tiene licencia) | enum |
| states | estados incluidos (códigos USPS) | [String] |
| excluded | estados excluidos (para all_except / all_licensed) | [String] |
| note | matiz | String |

### StateRule — override acotado a un grupo de estados
| Campo | Qué va | Tipo |
|---|---|---|
| states | grupo de estados al que aplica | [String] |
| program | programa si el override es de programa | String |
| yearsInBusinessMin/Max, priorCoverageYearsMin | requisito de experiencia en ese grupo | Number |
| unitsMin/Max, vehicleAgeMaxYears | tamaño/edad permitidos en ese grupo | Number |
| minPremium, coverageLimitMax | premium/límite en ese grupo | Number |
| note / raw | explicación + fuente | String/[SourceRef] |

### Tier — regla condicional `when → then`
| Campo | Qué va | Tipo |
|---|---|---|
| when.* | condición: años de negocio, cobertura previa, estados, tipo de entidad, rango de unidades, cobertura, primera vez | varios |
| then.* | consecuencia: max units, edad vehículo, año modelo, límite/opciones, min premium, max cargo, edad driver | varios |
| then.appliesPreviousRules | false = "nada de lo anterior aplica" al cumplir la condición | Boolean |
| overridesPrevious | true si este tier reemplaza reglas previas | Boolean |
| raw | fuente | [SourceRef] |

### GeoRestriction — geografía sub-estatal
| Campo | Qué va | Tipo |
|---|---|---|
| level | state / county / city / zip | enum |
| state | estado al que acota | String |
| names | condados o ciudades | [String] |
| zips | códigos postales | [String] |
| rule | excluded / only / mileage_cap / program_only / garaging_distance | enum |
| maxMileagePct | % máximo de millaje en ese estado (p.ej. LA ≤25) | Number |
| maxDistanceMiles | distancia garaging vs mailing | Number |
| program | programa al que aplica (p.ej. Test Drive) | String |
| note / raw | explicación + fuente | String/[SourceRef] |

### ViolationRule — violaciones/accidentes con ventana
| Campo | Qué va | Tipo |
|---|---|---|
| type | minor / major / accident / dui_commercial / dui_personal / suspension | enum |
| maxCount | máximo permitido | Number |
| windowMonths | ventana (36, 60…) | Number |
| condition | regla compuesta ("si las 4 en 12 meses → excluido") | String |
| disposition | accepted/excluded/case_by_case | enum |
| appliesWhen | a quién aplica ("driver <26", "1 sola unidad") | String |
| note | matiz | String |

### Money — dinero
`amount`, `currency`(USD), `per`(unit/policy/year/occurrence/aggregate/driver), `note`.

### CoverageLimit — límite/deducible de una cobertura
`coverage`(enum), `limitMin/Max`, `limitOptions[]`("$2M CSL","250/500/100"), `deductible`, `deductibleType`("diminishing"), `states[]`, `entityTypes[]`, `unitsMin/Max`, `note`.

### Discount — descuento
`name`, `pctMin/Max`, `conditions[]`, `programs[]`, `stackable`, `note`, `raw[]`.

### RateTableRow — fila de tabla de precio
`unitsMin/Max`, `premium`, `premiumByState{NJ:…}`, `blanketPackage`("Included"/"$150"), `fee`, `totalBeforeTaxes`, `note`.

### CrossMarketRule — regla entre mercados / de sistema
`kind`(conflict_quote/duplicate_entity/underlying_rating/system_check/no_requote), `target`("BHHC","RRG","UIIA","USDOT"), `rule`, `disposition`, `note`.

### ClassCode — código de clase
`code`, `label`.

## 2. `organization` (identidad; NO guidelines)

| Campo | Qué va / propósito | Req·Def |
|---|---|---|
| slug | id corto estable ("amwins","nico") | Req |
| name / legalName | nombre comercial / legal | Req name |
| type | carrier / mga / wholesale_broker / internal_team / referral_broker | Req |
| aliases | otros nombres de la MISMA entidad (RPS↔LSR) | Def [] |
| sameEntityAs | ref a otra org que es la misma entidad (dedup) | null |
| amBestRating | rating impreso ("A++","A+ (Superior)","Non-Rated") | null |
| admittedStatus | admitted / non_admitted / non_rated / rated_non_standard / unknown | Def unknown |
| licensedStates | footprint de licencia de la agencia; resuelve "todos donde tenemos licencia" | Def [] |
| agencyCodes | códigos de agencia por carrier (Progressive 24673) | Def [] |
| contacts | teléfonos/emails/urls de la entidad | Def [] |
| logoFile / notes / active | logo, notas libres, vigente | Def active true |

## 3. `guidelineSet` — nivel superior

| Campo | Qué va / propósito | Req·Def |
|---|---|---|
| slug | id del set | Req |
| scope | mga_general / carrier / program / coverage_line | Req |
| ownerOrg | MGA dueña (o carrier si directo) | Req |
| carrierOrg | carrier al que aplica; null en mga_general | null |
| program | nombre/código/nota del programa (Test Drive, Small Fleet…) | null |
| displayName | título legible | null |
| capturedAt / sourceVersion | fecha y versión del slide | null |
| effectiveFrom / effectiveTo | vigencia real del guideline (si se conoce) | null |
| status | active / deprecated / draft | Def active |
| needsReview / reviewNotes | hay contradicciones/pendientes; cuáles | Def false/[] |

## 4. Categorías de `guidelineSet`

### accessStates — dónde se puede colocar
| Campo | Qué va / propósito |
|---|---|
| states | StateSet: lista / todos-menos / todos-licencia. Es el filtro de estado. |
| stateRules | overrides por grupo de estados (experiencia, units, premium, límite). |
| geoRestrictions | condado/ciudad/ZIP/% millaje/garaging que excluye o condiciona. |
| competitiveness | estados donde NO es competitivo / muy competitivo (soft, para ordenar). |
| notes/raw | texto de estados y notas. |

### coverages — qué se ofrece y con qué límites
| Campo | Qué va |
|---|---|
| offered | ListRule de COVERAGE_TYPES ofrecidos/excluidos/CBC. **No** incluye AI/WOS/PNC ni filings (CPUC, MCS-90, Form E/H…): esos van en `additionalContracts`. |
| limits | CoverageLimit[]: límite min/max, opciones CSL/split, deducible, por estado/entidad/units. |
| limitTiers | Tier[]: límite que depende de estado×entidad×units (Progressive NM). |
| monolineAllowed | si se puede vender la cobertura sola (false = debe ir en paquete). |
| mustQuoteWith | coberturas con las que debe cotizarse (NTL/GL con APD o MTC). |
| classCodes | wc[]/gl[]/naicSic[]: códigos de clase (WC 7219…, CG 2033…, NAIC 484110…). |
| notes/raw | texto. |

### businessExperience — años y nuevo negocio
| Campo | Qué va |
|---|---|
| yearsInBusiness | NumericRule en años (min duro). |
| newBusiness | accepted/excluded/case_by_case para negocio <1 año. |
| newBusinessConditions | requisitos extra del new venture (owner=driver, >500 millas, bill of sale…). |
| preferredMinYears | preferencia suave ("preferiblemente 6"). |
| noLapseRequired / maxGapDays | exige cobertura continua; gap máximo (1 día). |
| priorInsuranceYearsMin | años de seguro previo requeridos. |
| tiers / stateRules | experiencia→units/edad; override por estado. |
| notes/raw | texto. |

### commodities — qué mercancía
| Campo | Qué va |
|---|---|
| list | ListRule de COMMODITIES (mercancía, no operación ni vehículo). |
| hazmatClassesAllowed | lista de hazmat permitidos (Alcohol, Asbestos, Explosive 1.4…). |
| min/maxHazmatExposurePct | % de exposición hazmat requerido/máximo (Freberg ≥25, Westchester ≤50). |
| commodityPercentagesRequired | si piden desglose de commodities con % (Distressed). |
| notes/raw | texto. |

### operationRadius — hasta dónde opera
| Campo | Qué va |
|---|---|
| miles | NumericRule en millas (min para new venture, max para dumps). |
| unlimitedAllowed | true si acepta millas ilimitadas. |
| haulTypes | ListRule local/intermediate/long haul. |
| intrastateAllowed / interstateRequired | si permite intrastate / exige interestatal. |
| mileageDistribution | GeoRestriction de % millaje por estado (LA ≤25, FL <50 local, Harris ≤60 TX). |
| stateRules / notes/raw | override por estado + texto. |

### vehicles — unidades
| Campo | Qué va |
|---|---|
| acceptedUnitTypes | ListRule de VEHICLE_TYPES para **power units** (tractor, box truck, pickup, dually…). mode exclude_list = "todo excepto X". |
| acceptedTrailerTypes | ListRule de TRAILER_TYPES para **trailers** (dry van, reefer, flatbed, pneumatic, hopper bottom…). Separado porque las reglas de trailer difieren (NICO frac sand: pneumatic sí, dump no; IAT trailers ≤30 años). |
| age | NumericRule en años de antigüedad máx. |
| minModelYear | año modelo mínimo (2001, 2010…). |
| gvwLbs | NumericRule peso bruto (≥19,000; >16,000; ≤33,000). |
| powerUnits / trailers | NumericRule cantidad de unidades motrices / trailers. |
| unitsMustEqualDrivers / unitsCannotExceedDrivers | relación units↔drivers. |
| ownedFleetMinPct | % flota propia requerido (≥90). |
| inspectionRequiredOverYears | años sobre los que exige inspección. |
| tiers / stateRules | años→edad/units; override por estado (dump states). |
| notes/raw | texto. |

### drivers — choferes
| Campo | Qué va |
|---|---|
| age | NumericRule edad min/max. |
| ageBands | Tier[] por banda de edad (21-22 submit, 23 limpio, 66-70 submit). |
| minCdlYears | años mínimos con CDL. |
| cdlPermitCounts | si el CDL permit cuenta como experiencia (false en NICO TX). |
| usLicenseRequired / baseStateLicenseRequired | licencia USA / del estado base. |
| outOfStateLicense / outOfStateSwitchDays | disposición licencia fuera del estado + días para cambiarla (30). |
| mexicanDrivers / maxMexicanPct | disposición choferes MX + % máximo (50). |
| internationalDrivers / maxInternationalPct | disposición internacionales + % (10). |
| ownerMustBeDriver | owner debe estar listado como driver. |
| ownerExcludable / ownerExclusionConditions | si se puede excluir al owner y bajo qué condición (sin CDL, espos@+Passenger Policy). |
| violations | ViolationRule[]: minor/major/accident/DUI con ventana y condición. |
| maxAlerts / unsafeAlertDecline / issScoreMax / maxOutOfServiceInspections | alertas CAB, unsafe=declina, ISS<85, OOS. |
| stateRules / notes/raw | override por estado (licencia MX por estado) + texto. |

### operationTypes — cómo opera
| Campo | Qué va |
|---|---|
| list | ListRule de OPERATION_TYPES (for-hire, dump, towing, hotshot, expediter, public auto…). |
| notes/raw | texto. |

### bor — Broker of Record / AOR
| Campo | Qué va |
|---|---|
| allowed | disposición del BOR. |
| leadTimeBusinessDays / leadTimeHours | anticipación requerida (5/7/10/15 días; 48 h). |
| letterRequirements | requisitos de la carta (letterhead, firmante autorizado, agencia+MGA, dirigida a…). |
| midTermAllowed | si acepta movimientos a medio término. |
| counterBorBlocksResend | si un contra-BOR bloquea reenvío. |
| stateScope / suspendedStates | estados donde aplica / donde está suspendido (MD). |
| commissionNote | regla de comisión (mid-term sin comisión). |
| notes/raw | texto. |

### additionalAuthorities — autoridad de binding/activación
| Campo | Qué va |
|---|---|
| inHouseBinding / sameDayBinding | si la agencia activa in-house / mismo día. |
| inHouseUnitsRange / approvalExemptUnitsRange | rango de unidades que se activa sin aprobación (1-10, 1-5). |
| activationVia | quién activa (QC, Dotribe). |
| notes/raw | texto. |

### others — cajón de texto libre
`notes[]` + `raw[]`: todo lo que no encaja en ninguna categoría (notas al pie, appetite "similar a MTM", aclaraciones sueltas). Endosos, cancelación/reinstalación → `endorsements`; AI/WOS/PNC/Loss Payee/filings/UIIA/COIs → `additionalContracts`. **Nunca descartar.**

### lossHistory — historial de pérdidas
| Campo | Qué va |
|---|---|
| lossRunsYears | años de loss runs requeridos (3/4/5/60 meses). |
| valuedWithinDays | valuados dentro de N días (90). |
| noLossesYears | años sin pérdidas exigidos. |
| lossRatioMaxPct | loss ratio máximo (33, 50 CBC). |
| lossFrequency | regla de frecuencia (≤1 loss por 4 units). |
| excludedFromRating | pérdidas que NO cuentan para rate (claims<$500, windshield<$7,500, animal<$7,500, expense<$1,500). |
| cleanMvrYears | años de MVR limpio. |
| notes/raw | texto. |

### submission — qué hay que entregar
| Campo | Qué va |
|---|---|
| acordForms | números ACORD (125,126,127,130,131,137,140). |
| applications | apps/supplementals con nombre+url. |
| documents | otros docs (MVRs, loss runs, IFTA, bill of sale, lease, fotos, MSDS, financials, NOC). |
| excelColumns | columnas exigidas en listados Excel de vehículos y drivers. |
| questionnaire | preguntas obligatorias (Spinnaker FAQ, NICO TX 4 preguntas). |
| estimatesRequired | estimados a proveer (revenue, mileage, payroll, max radius, target premium). |
| leadTimeDays | anticipación de la submission (5 días flotas). |
| notes/raw | texto. |

### pricing — precios
| Campo | Qué va |
|---|---|
| minPremium | Money mínimo general. |
| minPremiumByContext | Tier[] mínimo según contexto (charter bus, dump NB, <3 años). |
| rateTable | RateTableRow[] tabla por unidades (GL RPS) con override por estado. |
| fees / triaPct / taxesNote | fees ($100), TRIA 5%, impuestos varían por estado. |
| discounts | Discount[] (EFT, paid-in-full, ELD, Snapshot, multi-product). |
| estimates | rangos de precio observados ($16–20K, $11–12K). |
| confidentiality | public / internal_only (tabla GL "no distribuir"). |
| notes/raw | texto. |

### financing — pago/financiamiento
| Campo | Qué va |
|---|---|
| ownFinancing / thirdParty | financiamiento propio / terceros (First Insurance Funding). |
| faDownPaymentPct | % DP para FA (15/20/25). |
| installments / installmentsInterest | nº cuotas / sin interés. |
| directBillOnly / noExternalFinancing | solo direct bill / no acepta financiamiento externo. |
| dpUpfront | DP por adelantado. |
| excludedPaymentMethods | métodos excluidos (American Express). |
| notes/raw | texto. |

### service — operativa/contacto
`responseTime` (1 semana, 24–48 h, 3–5 días), `businessHours`, `contacts[]`, `raterUrl`, `notes/raw`.

### technology — telemática/elegibilidad
| Campo | Qué va |
|---|---|
| eldRequired / eldMinDataDays | ELD obligatorio + días de data (90). |
| allowedEldProviders | lista de marcas ELD aceptadas. |
| telematicsRequired / dashcamRequired / camerasRequired | dispositivos obligatorios. |
| usdotMatchRequired / usdotRefreshNote | USDOT debe hacer Match + nota de refresco (3er jueves). |
| notes/raw | texto. |

### endorsements — cambios a una póliza ya emitida
Todo lo post-venta sobre la póliza: agregar/quitar/sustituir unidades o drivers, excluir drivers, agregar/quitar coberturas, cambiar límites, dirección, radio, nombre, método de pago; además **cancelación** y **reinstalación**. No se proyecta al prefilter (lo consulta la tool de preguntas de especialistas).

| Campo | Qué va |
|---|---|
| allowed | DISPOSITION: ¿procesan endosos? (`not_applicable` si el slide no dice nada). |
| process | `requestChannel` (correo con nº de caso, portal), `processedBy` (Dotribe, UW), `activationVia` (QC Endorsements), `inHouseActivation` (¿la agencia puede activar?), `confirmationRequired` ("revisar y firmar el invoice"), `estimateAvailable`, `turnaround`. |
| rules[] | EndorsementRule: `type` (ENDORSEMENT_TYPES: ADD_VEHICLE, EXCLUDE_DRIVER, ADD_COVERAGE, CHANGE_PAYMENT_METHOD, GENERAL…), `disposition`, `coverages[]` (para ADD/REMOVE_COVERAGE), `contractTypes[]` (para ADD_ADDITIONAL_INTEREST), `states[]` (vacío = todos), `program`, `conditions[]`, `maxCount`+`windowMonths` (3 unidades en 6 meses), `overLimitConsequence`, `requiredDocuments[]` (lease, bill of sale), `forms[]` {name, states, url, note}, `fees[]` (Money), `mayTriggerSurcharge`, `leadTimeDays`, `backdatingAllowed`, `note`, `raw[]`. |
| cancellation | `allowed`, `refundBasis` (REFUND_BASIS: pro_rata / short_rate / fully_earned / minimum_earned / unknown), `minEarnedPremiumPct`, `insuredNoticeDays`, `nonPaymentNoticeDays`, `flatCancelAllowed`, `reasonsTriggeringCarrierCancel[]`, `fees[]`, `note`, `raw[]`. |
| reinstatement | `allowed`, `maxDaysAfterCancellation`, `afterNonPaymentOnly`, `freeOccurrences` (A-One: la 1ª gratis), `fees[]`, `requiresNoLossLetter`, `conditions[]`, `note`, `raw[]`. |
| stateRules | StateRule[]: matices de endosos por estado. |
| notes/raw | texto general de endosos. |

**Duplicación controlada:** una regla de elegibilidad que también es regla de endoso (Progressive ">3 unidades en 6 meses", "mal historial no se agrega") se queda en su categoría (`vehicles`, `drivers`) **y** se repite en `endorsements.rules` con el mismo `raw`.

### additionalContracts — certificados, contratos a favor de terceros y filings
Todo documento que la póliza entrega **a favor de otro**: Additional Insured, Waiver of Subrogation, Primary & Non-Contributory, Loss Payee, Lender's Loss Payable, Additional Interest, Certificate Holder, aviso de cancelación a terceros, filings (MCS-90, BMC-91X, BMC-34, Form E/H, estatales como CPUC, federales/cargo sin forma), UIIA; y **cómo se emiten los COIs**.

| Campo | Qué va |
|---|---|
| items[] | AdditionalContract (uno por tipo/variante). |
| items[].type | ADDITIONAL_CONTRACT_TYPES. `STATE_FILING` / `OTHER` / `FEDERAL_FILING` / `CARGO_FILING` llevan `label` con el texto original ("CPUC Filing", "Blanket Package"). |
| items[].disposition | ¿lo ofrecen? (accepted / excluded / case_by_case…). **Sin default**: si el slide no lo dice, se omite. |
| items[].issuance | blanket / scheduled / both / unknown. |
| items[].blanketDisposition / scheduledDisposition | matiz por modalidad: "NO HACE blanket AI" → `blanketDisposition: excluded`. |
| items[].appliesToCoverages | coberturas a las que se adhiere (AI sobre GL vs AL; Form H sobre MTC). |
| items[].states | StateSet; ausente = donde opere el set ("Blanket AI solo TX/OK" → listed TX, OK). |
| items[].program | programa si aplica. |
| items[].formCodes | códigos de forma (CG2033, CG2404, CG2010). |
| items[].pricing[] | ContractPrice {unitsMin, unitsMax, states, amount, per (each/policy/year/unit), included, note}: "incluido 1–5 unidades; $50 por forma individual". |
| items[].surcharge / writtenContractRequired | PNC con sobrecargo; requiere contrato escrito. |
| items[].conditions / note / raw | condiciones (exposición residencial, explicación), nota y fuente. |
| certificates | emisión de COIs: `issuedBy`, `selfServicePortal` (FAO), `limitations[]` ("COIs de FAO no muestran Blanket Waiver/AI"), `turnaround`, `contacts[]`, `raw[]`. |
| stateRules | StateRule[]: matices por estado. |
| notes/raw | texto general (p.ej. errores de filings "inaceptables"). |

**Frontera con `endorsements`:** el *producto* (¿dan AI? ¿blanket? ¿cuánto cuesta?) va aquí; el *trámite* de agregarlo a mitad de vigencia va en `endorsements.rules` (`ADD_ADDITIONAL_INTEREST`). Una cobertura que se agrega por endoso (Rental, Trailer Interchange) sigue en `coverages` con sus límites; el cómo se agrega va en `endorsements` (`ADD_COVERAGE`).

### crossMarketRules / referrals (nivel set)
- `crossMarketRules[]`: conflictos y checks (BHHC, Redwood, RRG underlying, B++ rating, LSR=RPS, UIIA, OUT OF SERVICE, no-requote).
- `referrals[]`: contactos de no-mercados (Property → Parker Cumbo).

## 5. `market` + `prefilter`

### market (nivel superior)
| Campo | Qué va / propósito |
|---|---|
| slug / displayName | id y título de la vía de colocación. |
| mga / carrier / isDirect | MGA (null si directo) + carrier; marca directo. |
| program | programa si aplica. |
| guidelineSets | refs en orden de precedencia [mga_general, carrier, program]. |
| mgaGeneralSet | ref explícita al set general de la MGA. |
| amBestRating / admittedStatus / responseTime | display (denormalizado para listar). |
| status | active/inactive/suspended. |
| capturedAt / sourceVersion / prefilterVersion | metadatos; prefilterVersion sube al recalcular. |
| needsReview / reviewNotes | pendientes heredados. |

### prefilter (proyección determinista; hoy se ESCRIBE A MANO, salvo la comprobación de additionalContracts — ver [09](09-construccion-documento-oficial.md))
| Campo | Qué va / propósito |
|---|---|
| states / statesMode | estados concretos expandidos + modo; filtro de estado. |
| excludedStates | estados excluidos cuando statesMode es all_licensed. |
| postalCode | ZIP excluidos / only. |
| geoRestrictions | versión ligera de GeoRestriction para etapa 2. |
| yearsInBusiness | min/max + newBusiness + noLapse + preferredMin; filtro de experiencia. |
| units | min/max/trailersMax; filtro de tamaño. |
| operationRadius | unlimitedAllowed + min/maxMiles + haul types + intrastate/interstate; filtro de radio. |
| commodities / operationTypes / unitTypes / trailerTypes | PfList {allowAny, accepted, excluded, caseByCase, note}; filtros de match. unitTypes/trailerTypes espejan vehicles.acceptedUnitTypes/acceptedTrailerTypes. |
| vehicleAge / gvwLbs / annualMileagePerUnitMax | filtros de vehículo/millaje. |
| lossHistory | lossRatioMaxPct (tope de loss ratio, p.ej. 33/50) + noLossesYears (años sin pérdidas exigidos); null = sin restricción. Filtro duro/CBC. |
| coverages | offered/notOffered/monolineAllowed; filtro de cobertura. |
| additionalContracts | offered / blanketOffered / blanketNotOffered / notOffered (ADDITIONAL_CONTRACT_TYPES), derivados de `additionalContracts.items` del merge (un set posterior sobrescribe el mismo `type`). offered = disposition accepted/CBC/preferred; blanketOffered = blanketDisposition accepted/CBC o issuance blanket/both no excluido; blanketNotOffered = blanketDisposition excluded; notOffered = disposition excluded. Items limitados a ciertos estados se explican en `stateRules[].note`. `endorsements` no se proyecta. |
| drivers | subconjunto determinista (edad, CDL, MX/internacional + %, outOfState, owner, violaciones 36m, alertas, ISS); filtro de drivers. |
| requiresAny | programas de nicho: el cliente debe coincidir en al menos una unidad/trailer/operación/mercancía. |
| conditionalRules | reglas con condiciones combinadas (estado, años, unidades, radio, owner, operación) que excluyen, dejan caso por caso o quitan coberturas. |
| stateRules | overrides por estado para etapa 2; no descartan. |
| reviewFlags | aspectos CBC/pendientes que pasan a la etapa AI (no filtran duro). |

## 6. Reglas de decisión (dónde poner cada cosa)

- **¿Commodity, operación o vehículo?** Mercancía transportada → `commodities`. Forma de operar (for-hire, dump, towing, hotshot, expediter, public auto) → `operationTypes`. Tipo de unidad motriz (box truck, pickup, dually) → `vehicles.acceptedUnitTypes`; tipo de trailer (dry van, reefer, pneumatic) → `vehicles.acceptedTrailerTypes`. Un bullet puede tocar dos ejes: repártelo y deja el raw completo.
- **"Ilimitado"** → `unlimited:true` / `unlimitedAllowed:true`, nunca un número enorme.
- **"No aplica / sin restricción"** → `null` o `notApplicable:true`, no un valor inventado.
- **"Case by case / submit / refer / UW"** → `case_by_case` o lista `caseByCase`; NO lo conviertas en excluded ni en accepted.
- **"Preferiblemente"** → `preferred` / `preferredMinYears` (soft), no requisito duro.
- **Regla que depende de años/estado/entidad/units** → `Tier` o `StateRule`, no un escalar global.
- **Regla de condado/ciudad/ZIP/% millaje** → `GeoRestriction`, no en notes suelto.
- **Contradicción entre slides** → ambos en `raw`, `needsReview:true`, `ambiguityNote`; el mercado queda "pendiente de confirmación".
- **Endoso, cancelación o reinstalación** (agregar unidad/driver, fee de reinstalación, refund fully earned, forma de exclusión) → `endorsements`. Si además es regla de elegibilidad, se queda también en su categoría (duplicación controlada, mismo raw).
- **AI / WOS / PNC / Loss Payee / Additional Interest / filings / UIIA / COIs** → `additionalContracts.items` (o `certificates`). Nunca en `coverages.offered`.
- **Texto que no encaja** → `others.notes` + `others.raw`. Nunca se bota.
- **El prefilter no se llena a mano**: se deriva del merge de los `guidelineSets`. Si editas un set, recalcula el prefilter de sus markets.
## Campos de `markets.prefilter` agregados el 2026-12-09

| Campo | Qué significa |
|---|---|
| `units.maxWithTrailers` | Tope mayor que `units.max` si cada unidad de potencia lleva su trailer |
| `vehicleAge.reviewOverYears` | Unidades más viejas que esto no descartan: las revisa el underwriter |
| `drivers.mexicanStates` / `mexicanNoCoverageStates` | Licencia mexicana solo en esos estados / se agrega sin cobertura |
| `geoRestrictions[].excludeUnderYears` | En esa zona: con menos años se descarta, con más es caso por caso |
| `conditionalRules[].unitsOver` / `lossRatioOver` / `radiusMilesOver` | La regla aplica si el cliente supera ese número |
| `conditionalRules[].unless` | La regla no aplica si el cliente coincide con esas señales |
| `conditionalRules[]` condiciones nuevas | `unitsOverDrivers`, `driverAgeUnder`, `cdlYearsUnder`, `minorOver`, `majorOver`, `accidentsOver`, `vehicleAgeOver`, `modelYearBefore`, `radiusMilesUnder`, `ownerExcluded`, `coveragesBeyond`; `unless.trailerTypes` |
| `conditionalRules[].lossFreeYearsUnder` | La regla aplica si el cliente lleva menos de N años seguidos sin pérdidas |
| `conditionalRules[].licenseClassBelow` | La regla aplica si algún conductor tiene licencia inferior a la clase indicada (perfil: `drivers.lowestLicenseClass`) |
| `drivers.reviewUnderAge` / `reviewOverAge` / `reviewUnderCdlYears` | Fuera de ese umbral lo revisa el underwriter |
| `coverages.monolineNotAllowed` | Coberturas que no se venden solas |
| `coverages.requiresWith` | Cobertura que solo se cotiza junto con otra (`coverage`, `needs`) |
| `conditionalRules[]` condiciones añadidas | `driversOverUnits`, `coverageLapse`, `gvwUnder`, `drugAlcoholUnderMonths`, `drugAlcoholViolation` |
| `stateVariants[]` | Láminas con distinta lista de estados: en `states` se reemplazan los campos de `replace`, y lo listado en `notDocumented` deja al market como alternativo |
| `yearsInBusiness.newBusiness = not_specified` | El guideline no dice si acepta new ventures → alternativo |

Una lista `accepted` vacía de menciones hace que el market salga como alternativo para clientes con ese
rasgo (ver `_RASGOS` en `backend/src/mga_suggestor/matching.py`): al cargar un guideline, anota en
`accepted` todo lo que el texto diga que toma.
