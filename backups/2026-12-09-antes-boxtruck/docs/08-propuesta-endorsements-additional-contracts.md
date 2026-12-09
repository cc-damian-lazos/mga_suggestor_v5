# Propuesta — categorías `endorsements` y `additionalContracts`

> Estado: **APROBADA e INTEGRADA (2026-12-03)** en `schema/`, `docs/06`, `docs/07` y en todos los documentos de `official/`, con las 4 decisiones de la sección 9 aceptadas.
>
> Ajustes hechos al integrar (respecto de esta propuesta):
> - `ADDITIONAL_CONTRACT_TYPES` suma `FEDERAL_FILING` y `CARGO_FILING` (filings sin forma especificada, p.ej. Empire "filings del cargo", Progressive "filings federales").
> - `prefilter.additionalContracts` suma `blanketNotOffered` ("NO HACE blanket AI" explícito, p.ej. NICO vía AmWINS, A-One).
> - En `AdditionalContract`, `disposition` / `blanketDisposition` / `scheduledDisposition` no tienen default y `states` es opcional: ausente = el slide no lo dice.
> - Se quitaron `CPUC_FILING`, `PRIMARY_NON_CONTRIBUTORY`, `BLANKET_AI`, `BLANKET_WOS`, `BLANKET_PNC` de `COVERAGE_TYPES`.

## 1. Objetivo y frontera entre las dos secciones

| Sección | Qué guarda | Pregunta típica que responde |
|---|---|---|
| `endorsements` | Todo cambio a una póliza **ya emitida**: agregar/quitar/sustituir unidades o drivers, agregar/quitar coberturas, cambiar límites, dirección, radio, nombre; **cancelación** y **reinstalación**; cómo se piden, quién los activa, qué documentos exigen, cuánto cuestan y qué límites tienen. | "¿Puedo agregar 4 unidades a mitad de vigencia en Progressive?" · "¿Cuánto cuesta reinstalar en A-One?" · "¿Qué forma necesito para excluir un driver en TX?" |
| `additionalContracts` | Todo certificado, endoso de terceros o documento adicional que la póliza **entrega a favor de otro**: Additional Insured, Waiver of Subrogation, Primary & Non-Contributory, Loss Payee, Lender's Loss Payable, Additional Interest, Certificate Holder, filings (MCS-90, BMC-91X, BMC-34, Form E/H, estatales), UIIA; además **cómo se emiten los COIs**. | "¿Atrium da Blanket AI?" · "¿Cuánto cuesta un Waiver individual en Truckers GL?" · "¿Dónde pido un COI con Blanket Waiver en Progressive?" |

**Regla de frontera:**
- *Agregar un AI a una póliza en curso* → el **producto** (AI: disponibilidad, blanket/scheduled, costo, formas) va en `additionalContracts`; el **trámite** del cambio (canal, documentos, activación) va en `endorsements` como regla `ADD_ADDITIONAL_INTEREST` que apunta a `additionalContracts`.
- *Una cobertura que se agrega por endoso* (Rental Reimbursement, Trailer Interchange) → la **cobertura** sigue en `coverages` (con sus límites); el **cómo se agrega** va en `endorsements` (`ADD_COVERAGE`).
- *BOR/AOR* sigue en `bor` (es cambio de agente, no de póliza). "No mid-term moves" de Crum & Forster/IAT se queda en `bor.midTermAllowed`.

## 2. Vocabularios nuevos (`schema/common.js`)

```js
/** Tipos de endoso (cambio sobre una póliza emitida). */
const ENDORSEMENT_TYPES = [
  'GENERAL',                 // regla que aplica a cualquier endoso (proceso, confirmación, costo)
  'ADD_VEHICLE','REMOVE_VEHICLE','REPLACE_VEHICLE',
  'ADD_DRIVER','REMOVE_DRIVER','EXCLUDE_DRIVER',
  'ADD_COVERAGE','REMOVE_COVERAGE','CHANGE_LIMIT','CHANGE_DEDUCTIBLE',
  'CHANGE_GARAGING','CHANGE_MAILING_ADDRESS','CHANGE_RADIUS','CHANGE_COMMODITY','CHANGE_OPERATION',
  'CHANGE_NAMED_INSURED','CHANGE_ENTITY_TYPE',
  'ADD_ADDITIONAL_INTEREST','REMOVE_ADDITIONAL_INTEREST', // trámite; el producto vive en additionalContracts
  'CHANGE_PAYMENT_METHOD',
  'OTHER',
];

/** Tipos de contrato / certificado adicional que entrega la póliza. */
const ADDITIONAL_CONTRACT_TYPES = [
  'ADDITIONAL_INSURED','WAIVER_OF_SUBROGATION','PRIMARY_NON_CONTRIBUTORY',
  'LOSS_PAYEE','LENDERS_LOSS_PAYABLE','ADDITIONAL_INTEREST','CERTIFICATE_HOLDER',
  'NOTICE_OF_CANCELLATION_THIRD_PARTY',
  'MCS_90','BMC_91X','BMC_34','FORM_E','FORM_H','STATE_FILING',
  'UIIA',
  'OTHER',
];

/** Cómo se emite el contrato adicional. */
const ISSUANCE_MODES = ['blanket','scheduled','both','unknown']; // scheduled = individual / named

/** Base del reembolso al cancelar. */
const REFUND_BASIS = ['pro_rata','short_rate','fully_earned','minimum_earned','unknown'];
```

## 3. Esquema `endorsements` (`schema/guidelineSets.js`)

```js
/** Regla de un tipo de endoso. */
const EndorsementRuleSchema = new Schema({
  type: { type: String, enum: ENDORSEMENT_TYPES, required: true },
  disposition: { type: String, enum: DISPOSITION, default: 'accepted' },
  coverages: { type: [String], enum: COVERAGE_TYPES, default: [] }, // ADD_COVERAGE: cuáles; vacío = n/a
  contractTypes: { type: [String], enum: ADDITIONAL_CONTRACT_TYPES, default: [] }, // ADD_ADDITIONAL_INTEREST
  states: { type: [String], enum: US_STATES, default: [] },        // vacío = todos
  program: { type: String },
  conditions: { type: [String], default: [] },                      // texto de condiciones
  maxCount: { type: Number },            // p.ej. 3 unidades…
  windowMonths: { type: Number },        // …en 6 meses
  overLimitConsequence: { type: String },// "alerta; pueden cancelar la póliza"
  requiredDocuments: { type: [String], default: [] }, // lease, bill of sale, exclusion form…
  forms: [{ name: String, states: { type: [String], enum: US_STATES }, url: String, note: String }],
  fees: { type: [MoneySchema], default: [] },
  mayTriggerSurcharge: { type: Boolean, default: null },
  leadTimeDays: { type: Number },
  backdatingAllowed: { type: Boolean, default: null },
  note: { type: String },
  raw: { type: [SourceRefSchema], default: [] },
}, { _id: false });

const EndorsementsSchema = new Schema({
  ...categoryBase,
  allowed: { type: String, enum: DISPOSITION, default: 'not_applicable' }, // ¿procesan endosos?
  process: {
    requestChannel: { type: String },     // "correo con nº de caso", "portal", "teléfono"
    processedBy: { type: String },        // "Dotribe", "UW de la MGA"
    activationVia: { type: String },      // "QC Endorsements"
    inHouseActivation: { type: Boolean, default: null },
    confirmationRequired: { type: String },// "revisar y firmar el invoice"
    estimateAvailable: { type: Boolean, default: null },
    turnaround: { type: String },
  },
  rules: { type: [EndorsementRuleSchema], default: [] },
  cancellation: {
    allowed: { type: String, enum: DISPOSITION, default: 'not_applicable' },
    refundBasis: { type: String, enum: REFUND_BASIS, default: 'unknown' }, // fully_earned (USLI GL)
    minEarnedPremiumPct: { type: Number },
    insuredNoticeDays: { type: Number },
    nonPaymentNoticeDays: { type: Number },
    flatCancelAllowed: { type: Boolean, default: null },
    reasonsTriggeringCarrierCancel: { type: [String], default: [] },
    fees: { type: [MoneySchema], default: [] },
    note: { type: String },
    raw: { type: [SourceRefSchema], default: [] },
  },
  reinstatement: {
    allowed: { type: String, enum: DISPOSITION, default: 'not_applicable' },
    maxDaysAfterCancellation: { type: Number },
    afterNonPaymentOnly: { type: Boolean, default: null },
    freeOccurrences: { type: Number },    // A-One: la 1ª gratis
    fees: { type: [MoneySchema], default: [] },
    requiresNoLossLetter: { type: Boolean, default: null },
    conditions: { type: [String], default: [] },
    note: { type: String },
    raw: { type: [SourceRefSchema], default: [] },
  },
  stateRules: { type: [StateRuleSchema], default: [] },
});
```

## 4. Esquema `additionalContracts` (`schema/guidelineSets.js`)

```js
/** Precio de un contrato adicional, opcionalmente por rango de unidades / estado. */
const ContractPriceSchema = new Schema({
  unitsMin: { type: Number }, unitsMax: { type: Number },
  states: { type: [String], enum: US_STATES, default: [] },
  amount: { type: Number },              // null si es incluido
  currency: { type: String, default: 'USD' },
  per: { type: String, enum: ['each','policy','year','unit'], default: 'each' },
  included: { type: Boolean, default: false }, // incluido en la prima sin costo
  note: { type: String },
}, { _id: false });

/** Un contrato / certificado adicional. */
const AdditionalContractSchema = new Schema({
  type: { type: String, enum: ADDITIONAL_CONTRACT_TYPES, required: true },
  label: { type: String },               // texto original si es OTHER o con matiz
  disposition: { type: String, enum: DISPOSITION, default: 'accepted' },
  issuance: { type: String, enum: ISSUANCE_MODES, default: 'unknown' },
  blanketDisposition: { type: String, enum: DISPOSITION },   // "no ofrecen blanket" = excluded
  scheduledDisposition: { type: String, enum: DISPOSITION },
  appliesToCoverages: { type: [String], enum: COVERAGE_TYPES, default: [] }, // AI sobre AL vs GL
  states: { type: StateSetSchema, default: () => ({}) },     // vacío = donde opere el set
  program: { type: String },
  formCodes: { type: [String], default: [] },                 // CG2033, CG2404, CG2010
  pricing: { type: [ContractPriceSchema], default: [] },
  surcharge: { type: Boolean, default: null },                // PNC con sobrecargo
  writtenContractRequired: { type: Boolean, default: null },
  conditions: { type: [String], default: [] },
  note: { type: String },
  raw: { type: [SourceRefSchema], default: [] },
}, { _id: false });

const AdditionalContractsSchema = new Schema({
  ...categoryBase,
  items: { type: [AdditionalContractSchema], default: [] },
  certificates: {                           // emisión de COIs
    issuedBy: { type: String },             // "agencia", "carrier", "MGA"
    selfServicePortal: { type: String },    // "FAO"
    limitations: { type: [String], default: [] }, // "COIs de FAO no muestran Blanket Waiver/AI"
    turnaround: { type: String },
    contacts: [{ name: String, phone: String, email: String, url: String, note: String }],
    raw: { type: [SourceRefSchema], default: [] },
  },
  stateRules: { type: [StateRuleSchema], default: [] },
});
```

**Registro en el `GuidelineSetSchema`** (bloque de extensiones):

```js
  endorsements: { type: EndorsementsSchema, default: () => ({}) },
  additionalContracts: { type: AdditionalContractsSchema, default: () => ({}) },
```

## 5. Proyección en `markets.prefilter` (opcional, recomendada)

Para que el suggestor pueda filtrar "el cliente necesita Blanket AI" sin leer el set completo:

```js
  additionalContracts: {
    offered: { type: [String], enum: ADDITIONAL_CONTRACT_TYPES, default: [] },        // accepted o CBC
    blanketOffered: { type: [String], enum: ADDITIONAL_CONTRACT_TYPES, default: [] },
    notOffered: { type: [String], enum: ADDITIONAL_CONTRACT_TYPES, default: [] },
  },
```

`endorsements` **no** se proyecta al prefilter: es información operativa post-venta que consulta la tool de preguntas, no un filtro de colocación.

## 6. Cómo se ve en el esqueleto oficial (`docs/06-esqueleto-documento.json`)

Se insertan después de `technology`, antes de `crossMarketRules`:

```json
"endorsements": {
  "notes": [], "raw": [],
  "allowed": null,
  "process": { "requestChannel": null, "processedBy": null, "activationVia": null, "inHouseActivation": null, "confirmationRequired": null, "estimateAvailable": null, "turnaround": null },
  "rules": [ {
    "type": null, "disposition": null, "coverages": [], "contractTypes": [], "states": [], "program": null,
    "conditions": [], "maxCount": null, "windowMonths": null, "overLimitConsequence": null,
    "requiredDocuments": [], "forms": [ { "name": null, "states": [], "url": null, "note": null } ],
    "fees": [ { "amount": null, "currency": "USD", "per": null, "note": null } ],
    "mayTriggerSurcharge": null, "leadTimeDays": null, "backdatingAllowed": null, "note": null,
    "raw": [ { "file": null, "slide": null, "section": null, "rawText": null, "needsReview": null, "ambiguityNote": null } ]
  } ],
  "cancellation": { "allowed": null, "refundBasis": null, "minEarnedPremiumPct": null, "insuredNoticeDays": null, "nonPaymentNoticeDays": null, "flatCancelAllowed": null, "reasonsTriggeringCarrierCancel": [], "fees": [], "note": null, "raw": [] },
  "reinstatement": { "allowed": null, "maxDaysAfterCancellation": null, "afterNonPaymentOnly": null, "freeOccurrences": null, "fees": [], "requiresNoLossLetter": null, "conditions": [], "note": null, "raw": [] },
  "stateRules": []
},

"additionalContracts": {
  "notes": [], "raw": [],
  "items": [ {
    "type": null, "label": null, "disposition": null, "issuance": null,
    "blanketDisposition": null, "scheduledDisposition": null,
    "appliesToCoverages": [], "states": { "mode": null, "states": [], "excluded": [], "note": null }, "program": null,
    "formCodes": [],
    "pricing": [ { "unitsMin": null, "unitsMax": null, "states": [], "amount": null, "currency": "USD", "per": null, "included": null, "note": null } ],
    "surcharge": null, "writtenContractRequired": null, "conditions": [], "note": null,
    "raw": [ { "file": null, "slide": null, "section": null, "rawText": null, "needsReview": null, "ambiguityNote": null } ]
  } ],
  "certificates": { "issuedBy": null, "selfServicePortal": null, "limitations": [], "turnaround": null, "contacts": [ { "name": null, "phone": null, "email": null, "url": null, "note": null } ], "raw": [] },
  "stateRules": []
}
```

## 7. Ejemplos con datos reales (cómo quedarían al migrar)

### A-One (`a-one-direct`) — hoy en `others`

```json
"endorsements": {
  "allowed": "accepted",
  "process": { "confirmationRequired": "Revisar y firmar el invoice como confirmación para activar el endoso" },
  "rules": [
    { "type": "ADD_DRIVER", "disposition": "accepted", "conditions": ["Pueden endosar 2 drivers en pólizas de 1 unidad"], "mayTriggerSurcharge": true, "note": "Si no se ingresa otro vehículo pueden generar sobrecargos",
      "raw": [ { "file": "a-one_1.png", "slide": 1, "section": "Endosos", "rawText": "-Pueden endosar 2 drivers en pólizas de 1 unidad, pero si no se ingresa otro vehículo, pueden generar sobrecargos." } ] }
  ],
  "reinstatement": { "allowed": "accepted", "afterNonPaymentOnly": true, "freeOccurrences": 1,
    "fees": [ { "amount": 50, "currency": "USD", "per": "policy", "note": "De la segunda reinstalación en adelante" } ],
    "raw": [ { "file": "a-one_1.png", "slide": 1, "section": "Endosos", "rawText": "-Luego de que se cancela una póliza por no pago y se reciba una reinstalación, la primera reinstalación no tendrá ningún costo, de la segunda en adelante la reinstalación tendrá un costo de $50.00." } ] }
},
"additionalContracts": {
  "items": [
    { "type": "ADDITIONAL_INSURED", "disposition": "accepted", "issuance": "scheduled", "blanketDisposition": "excluded", "scheduledDisposition": "accepted",
      "pricing": [ { "amount": 100, "per": "each", "note": "Cada Additional Insured" } ],
      "raw": [ { "file": "a-one_1.png", "slide": 1, "section": "Endosos", "rawText": "-Cada Additional Insured tendrá un costo de $100.00" },
               { "file": "a-one_1.png", "slide": 1, "section": "Endosos", "rawText": "-No ofrecen blanket insured" } ] }
  ]
}
```

### RPS — Lloyd's Atrium (GL) — hoy en `coverages`

```json
"additionalContracts": {
  "items": [
    { "type": "ADDITIONAL_INSURED", "issuance": "both", "blanketDisposition": "accepted", "scheduledDisposition": "accepted", "appliesToCoverages": ["GL"],
      "formCodes": ["CG2033", "CG2404", "CG2010"],
      "pricing": [ { "unitsMin": 1, "unitsMax": 5, "included": true, "note": "Incluido en el plan 1-5 unidades" },
                   { "amount": 50, "per": "each", "note": "Formas individuales" } ] },
    { "type": "WAIVER_OF_SUBROGATION", "issuance": "both", "blanketDisposition": "accepted", "appliesToCoverages": ["GL"], "pricing": [ "…igual…" ] },
    { "type": "PRIMARY_NON_CONTRIBUTORY", "issuance": "both", "blanketDisposition": "accepted", "appliesToCoverages": ["GL"], "pricing": [ "…igual…" ] }
  ]
}
```

### Progressive — hoy en `coverages`, `service`, `vehicles`, `drivers`, `others`

```json
"endorsements": {
  "allowed": "accepted",
  "process": { "requestChannel": "Correo con el número de caso al correo correspondiente", "processedBy": "Dotribe", "activationVia": "QC Endorsements", "inHouseActivation": false, "estimateAvailable": true },
  "rules": [
    { "type": "ADD_VEHICLE", "maxCount": 3, "windowMonths": 6, "overLimitConsequence": "Alerta para Progressive; pueden cancelar la póliza (listado como inaceptable)" },
    { "type": "ADD_VEHICLE", "requiredDocuments": ["Lease agreement", "Bill of sale", "Documento probatorio"] },
    { "type": "REMOVE_VEHICLE", "requiredDocuments": ["Lease agreement", "Bill of sale", "Documento probatorio"] },
    { "type": "EXCLUDE_DRIVER", "forms": [ { "name": "Driver exclusion form CA", "states": ["CA"] }, { "name": "Exclusion form FL", "states": ["FL"] }, { "name": "Exclusion form TX", "states": ["TX"] } ] },
    { "type": "ADD_DRIVER", "disposition": "excluded", "conditions": ["Drivers con mal historial"] },
    { "type": "ADD_COVERAGE", "coverages": ["RENTAL_REIMBURSEMENT", "DOWNTIME_RENTAL"], "note": "Por endorsement en el PhD" }
  ]
},
"additionalContracts": {
  "items": [
    { "type": "ADDITIONAL_INSURED", "issuance": "blanket", "states": { "mode": "listed", "states": ["TX", "OK"] } },
    { "type": "WAIVER_OF_SUBROGATION", "issuance": "blanket", "states": { "mode": "listed", "states": ["TX", "OK"] } },
    { "type": "BMC_34", "disposition": "excluded", "note": "No hacen filing federal para el cargo" }
  ],
  "certificates": { "selfServicePortal": "FAO", "limitations": ["Los COIs generados en FAO no incluyen Blanket Waiver ni AI"], "contacts": [ { "phone": "877-776-2436", "note": "COI con Blanket Waiver o AI" } ] }
}
```

## 8. Inventario de migración (lo que se movería al aprobar)

| Documento | Origen actual | Destino |
|---|---|---|
| a-one | `others.notes/raw` (endosos, reinstalación $50, AI $100, no blanket, 2 drivers 1 unidad) | `endorsements` + `additionalContracts` |
| amwins | `coverages.offered` `PRIMARY_NON_CONTRIBUTORY` (Northland, Canal, NICO CBC con sobrecargo), `BLANKET_AI` excluido (NICO) | `additionalContracts.items` |
| progressive | `coverages.notes` (Blanket AI/WOS TX/OK, BMC-34, Rental por endoso), `vehicles` (>3 unidades/6 meses), `drivers` (exclusion forms, mal historial), `additionalAuthorities` (QC/Dotribe endosos), `service` (COIs FAO), `others`/`submission` (lease/bill of sale) | `endorsements` + `additionalContracts` (las reglas de elegibilidad de `vehicles`/`drivers` se quedan; se agrega la vista de endoso) |
| rps-lsr | USLI `coverages` (Blanket AI/WOS, Fully Earned), Atrium `coverages` (Blanket AI/WOS/PNC, CG codes, incluido 1-5 / $50), Truckers GL `pricing.fees` (Named AI/Waiver $50, Blanket Package), NICO `coverages.note` (UIIA en ciertos estados) | `additionalContracts` (+ `endorsements.cancellation.refundBasis = fully_earned` para USLI) |
| empire-underwriters | — sin menciones | — |

## 9. Decisiones que necesito que apruebes

1. **Fuente única:** al migrar, ¿quitamos `BLANKET_AI`, `BLANKET_WOS`, `BLANKET_PNC`, `PRIMARY_NON_CONTRIBUTORY` de `coverages.offered` (y del enum `COVERAGE_TYPES`) para que solo vivan en `additionalContracts`? *Recomendado: sí*, para que no haya dos verdades.
2. **Filings** (MCS-90, BMC-91X, BMC-34, Form E/H, estatales, `CPUC_FILING`) dentro de `additionalContracts`. *Recomendado: sí* (son documentos que la póliza entrega a un tercero). `CPUC_FILING` hoy es cobertura; se movería igual.
3. **Proyección en el prefilter** (`additionalContracts.offered/blanketOffered/notOffered`). *Recomendado: sí.*
4. **Duplicación controlada:** reglas como "más de 3 unidades en 6 meses" (Progressive) se quedan en `vehicles` (elegibilidad) **y** aparecen en `endorsements.rules` (vista post-venta) con el mismo `raw`. *Recomendado: sí*; la alternativa es moverlas y que `vehicles` pierda la regla.
