'use strict';
/**
 * MGA Suggestor — sub-esquemas y enums compartidos (Mongoose).
 * Solo DEFINICIÓN de esquema (no lógica de aplicación ni tools).
 *
 * Convenciones:
 *  - Todo valor cerrado usa enum; lo abierto usa String + `otherLabel`.
 *  - "unlimited" / "no aplica" / "case-by-case" se modelan con campos explícitos,
 *    nunca con strings mágicos dentro de un número (para no romper filtros).
 *  - Cada categoría conserva `notes` (texto libre) y `raw` (fuente del slide)
 *    para no perder ningún dato original.
 */
const { Schema } = require('mongoose');

// ---------- Enums ----------
// FUENTE ÚNICA: schema/enums.json (comentarios de cada valor en su clave `_doc`).
// No declarar listas de valores aquí: se leen del JSON para que Mongoose, los
// JSON Schema generados y el código Python usen exactamente el mismo vocabulario.
const ENUMS = require('./enums.json');
const {
  US_STATES, DISPOSITION, COVERAGE_TYPES, OPERATION_TYPES, COMMODITIES, VEHICLE_TYPES,
  TRAILER_TYPES, ENTITY_TYPES, ADMITTED_STATUS, ORG_TYPES, SET_SCOPES, LIST_MODES,
  STATE_MODES, GEO_LEVELS, GEO_RULES, VIOLATION_TYPES, NEW_BUSINESS,
  ENDORSEMENT_TYPES, ADDITIONAL_CONTRACT_TYPES, ISSUANCE_MODES, REFUND_BASIS,
  MONEY_PER, CONTRACT_PRICE_PER, GUIDELINE_SET_STATUS, MARKET_STATUS,
} = ENUMS;

// ---------- Sub-esquemas reutilizables ----------

/** Referencia al slide de origen + texto crudo (trazabilidad / AI). */
const SourceRefSchema = new Schema({
  file: { type: String, required: true },        // p.ej. "amwins_5.png"
  slide: { type: Number },
  section: { type: String },                     // encabezado del bloque en el slide
  rawText: { type: String, required: true },     // texto original tal cual
  capturedAt: { type: Date },
  version: { type: String },                     // "02"
  needsReview: { type: Boolean, default: false },
  ambiguityNote: { type: String },               // contradicción / typo / pendiente
}, { _id: false });

/** Rango numérico con sentinels explícitos para unlimited / no-aplica. */
const NumericRuleSchema = new Schema({
  min: { type: Number, default: null },          // null = sin mínimo
  max: { type: Number, default: null },          // null = sin máximo
  unlimited: { type: Boolean, default: false },  // "unlimited" explícito
  notApplicable: { type: Boolean, default: false },
  unit: { type: String },                        // years | miles | units | lbs | months | pct | score
  disposition: { type: String, enum: DISPOSITION, default: 'accepted' },
  note: { type: String },
}, { _id: false });

/**
 * Lista de inclusión / exclusión / case-by-case con modo.
 * `listRuleOf(VOCAB)` cierra accepted/excluded/caseByCase al vocabulario de esa lista;
 * lo que no esté en el vocabulario va como texto original en `otherLabels`.
 */
function listRuleOf(values) {
  const items = values ? { type: [String], enum: values, default: [] } : { type: [String], default: [] };
  return new Schema({
    mode: { type: String, enum: LIST_MODES, default: 'exclude_list' },
    accepted: items,
    excluded: items,
    caseByCase: items,
    otherLabels: { type: [String], default: [] },  // valores fuera de enum, texto original
    note: { type: String },
  }, { _id: false });
}
/** Versión abierta (sin vocabulario). Preferir listRuleOf(VOCAB). */
const ListRuleSchema = listRuleOf(null);

/** Conjunto de estados en uno de 3 modos. */
const StateSetSchema = new Schema({
  mode: { type: String, enum: STATE_MODES, default: 'listed' },
  states: { type: [String], enum: US_STATES, default: [] },
  excluded: { type: [String], enum: US_STATES, default: [] },
  note: { type: String },
}, { _id: false });

/** Regla / override acotada a un grupo de estados (y opcionalmente programa). */
const StateRuleSchema = new Schema({
  states: { type: [String], enum: US_STATES, default: [] },
  program: { type: String },
  yearsInBusinessMin: { type: Number },
  yearsInBusinessMax: { type: Number },
  priorCoverageYearsMin: { type: Number },
  unitsMax: { type: Number },
  unitsMin: { type: Number },
  vehicleAgeMaxYears: { type: Number },
  minPremium: { type: Number },
  coverageLimitMax: { type: Number },
  note: { type: String },
  raw: { type: [SourceRefSchema], default: [] },
}, { _id: false });

/** Tier condicional: when -> then (años→units, estado×entidad×units→límite, etc.). */
const TierSchema = new Schema({
  when: {
    yearsInBusinessMin: Number, yearsInBusinessMax: Number,
    priorCoverageYearsMin: Number, priorCoverageYearsMax: Number,
    states: { type: [String], enum: US_STATES },
    entityTypes: { type: [String], enum: ENTITY_TYPES },
    unitsMin: Number, unitsMax: Number,
    coverage: { type: String, enum: COVERAGE_TYPES },
    firstTimeWithCoverage: Boolean,
    note: String,
  },
  then: {
    unitsMax: Number, unitsMin: Number,
    vehicleAgeMaxYears: Number, minModelYear: Number,
    coverageLimitMax: Number, coverageLimitOptions: [String],
    minPremium: Number, maxCargo: Number,
    driverAgeMin: Number,
    appliesPreviousRules: { type: Boolean, default: true }, // false = "nada de lo anterior aplica"
    note: String,
  },
  overridesPrevious: { type: Boolean, default: false },
  raw: { type: [SourceRefSchema], default: [] },
}, { _id: false });

/** Restricción geográfica sub-estatal (condado / ciudad / ZIP / % millaje). */
const GeoRestrictionSchema = new Schema({
  level: { type: String, enum: GEO_LEVELS, required: true },
  state: { type: String, enum: US_STATES },
  names: { type: [String], default: [] },   // condados o ciudades
  zips: { type: [String], default: [] },
  rule: { type: String, enum: GEO_RULES, required: true },
  maxMileagePct: { type: Number },          // p.ej. ≤25% millaje en LA
  maxDistanceMiles: { type: Number },       // garaging vs mailing
  program: { type: String },                // p.ej. "Canal Test Drive"
  note: { type: String },
  raw: { type: [SourceRefSchema], default: [] },
}, { _id: false });

/** Regla de violaciones / accidentes con ventana de tiempo. */
const ViolationRuleSchema = new Schema({
  type: { type: String, enum: VIOLATION_TYPES, required: true },
  maxCount: { type: Number, default: null },
  windowMonths: { type: Number, default: null },
  condition: { type: String },              // p.ej. "si las 4 en 12 meses -> excluido"
  disposition: { type: String, enum: DISPOSITION, default: 'excluded' },
  appliesWhen: { type: String },            // p.ej. "driver < 26 años", "1 sola unidad"
  note: { type: String },
}, { _id: false });

/** Dinero con unidad de aplicación. */
const MoneySchema = new Schema({
  amount: { type: Number },
  currency: { type: String, default: 'USD' },
  per: { type: String, enum: MONEY_PER, default: 'policy' },
  note: { type: String },
}, { _id: false });

/** Base común de toda categoría: texto libre + fuente. */
const categoryBase = {
  notes: { type: [String], default: [] },
  raw: { type: [SourceRefSchema], default: [] },
};

module.exports = {
  US_STATES, DISPOSITION, COVERAGE_TYPES, OPERATION_TYPES, COMMODITIES, VEHICLE_TYPES,
  TRAILER_TYPES,
  ENTITY_TYPES, ADMITTED_STATUS, ORG_TYPES, SET_SCOPES, LIST_MODES, STATE_MODES,
  GEO_LEVELS, GEO_RULES, VIOLATION_TYPES, NEW_BUSINESS,
  ENDORSEMENT_TYPES, ADDITIONAL_CONTRACT_TYPES, ISSUANCE_MODES, REFUND_BASIS,
  MONEY_PER, CONTRACT_PRICE_PER, GUIDELINE_SET_STATUS, MARKET_STATUS,
  SourceRefSchema, NumericRuleSchema, ListRuleSchema, listRuleOf, StateSetSchema, StateRuleSchema,
  TierSchema, GeoRestrictionSchema, ViolationRuleSchema, MoneySchema, categoryBase,
};