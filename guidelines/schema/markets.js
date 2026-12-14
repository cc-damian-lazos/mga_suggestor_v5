'use strict';
/**
 * Colección `markets`: la UNIDAD de evaluación / resultado del suggestor.
 * Un documento = una vía de colocación real:
 *    (MGA | directo) × carrier × programa
 * p.ej. "NICO vía AmWINS", "NICO vía RPS (TX)", "Canal Test Drive vía RPS",
 *       "Progressive directo".
 *
 * El mismo carrier accedido por dos MGAs = DOS markets con guidelines distintos
 * (observado en NICO/Canal/Northland/Crum&Forster/IAT). Por eso NO se embebe un
 * único guideline global por carrier.
 *
 * `prefilter` (pf) es una proyección DENORMALIZADA y tipada de los guidelines
 * efectivos (merge de los `guidelineSets` referenciados). Se recalcula al escribir
 * o actualizar cualquier set. Es lo único que consultan los filtros deterministas.
 */
const { Schema, model } = require('mongoose');
const C = require('./common');
const {
  US_STATES, DISPOSITION, COVERAGE_TYPES, OPERATION_TYPES, COMMODITIES, VEHICLE_TYPES,
  STATE_MODES, GEO_LEVELS, GEO_RULES, NEW_BUSINESS, ADMITTED_STATUS, ADDITIONAL_CONTRACT_TYPES, MARKET_STATUS,
} = C;

/** Lista concreta para filtros: allowAny=true => no hay allow-list restrictiva. Cerrada a `values`. */
function pfListOf(values) {
  const items = { type: [String], enum: values, default: [] };
  return new Schema({
    allowAny: { type: Boolean, default: false },
    accepted: items,
    excluded: items,
    caseByCase: items,
    note: { type: String },   // contexto para depuración / agente (p.ej. "frac sand trailer no dump")
  }, { _id: false });
}

const PfGeoSchema = new Schema({
  level: { type: String, enum: GEO_LEVELS },
  state: { type: String, enum: US_STATES },
  names: { type: [String], default: [] },
  zips: { type: [String], default: [] },
  rule: { type: String, enum: GEO_RULES },
  maxMileagePct: { type: Number },
  program: { type: String },
  excludeUnderYears: { type: Number }, // en esa zona: con menos años se excluye; con más, caso por caso
}, { _id: false });

const PfStateRuleSchema = new Schema({
  states: { type: [String], enum: US_STATES, default: [] },
  program: { type: String },
  yearsMin: { type: Number },
  unitsMax: { type: Number },
  vehicleAgeMaxYears: { type: Number },
  note: { type: String },
}, { _id: false });

/** Condiciones que deben darse TODAS a la vez ("new venture + Illinois"). Campo ausente = no condiciona. */
const PfConditionalRuleSchema = new Schema({
  states: { type: [String], enum: US_STATES, default: [] },
  underYears: { type: Number },        // new venture, o menos de N años en el negocio
  unitsUnder: { type: Number },        // menos de N unidades de potencia
  unitsOver: { type: Number },         // más de N unidades de potencia
  lossRatioOver: { type: Number },     // loss ratio mayor que N %
  radiusMilesOver: { type: Number },   // opera a más de N millas
  radiusMilesUnder: { type: Number },  // opera a menos de N millas
  lossFreeYearsUnder: { type: Number }, // menos de N años seguidos sin pérdidas
  licenseClassBelow: { type: String, enum: ['A', 'B'] }, // algún conductor con licencia inferior a esta clase
  unitsOverDrivers: { type: Boolean }, // más unidades de potencia que conductores
  driversOverUnits: { type: Boolean }, // más conductores que unidades de potencia
  driversUnder: { type: Number },      // menos de N conductores
  coverageLapse: { type: Boolean },    // tuvo un lapso de cobertura reciente
  gvwUnder: { type: Number },          // la unidad más liviana pesa menos de N lbs
  drugAlcoholUnderMonths: { type: Number }, // violación por drogas o alcohol hace menos de N meses
  drugAlcoholViolation: { type: Boolean },  // algún conductor tiene (true) esa violación, sin importar cuándo
  driverAgeUnder: { type: Number },    // el conductor más joven tiene menos de N años
  cdlYearsUnder: { type: Number },     // algún conductor con menos de N años de CDL
  minorOver: { type: Number },         // más de N violaciones menores (36 meses)
  majorOver: { type: Number },         // más de N violaciones mayores (36 meses)
  accidentsOver: { type: Number },     // más de N accidentes (36 meses)
  vehicleAgeOver: { type: Number },    // la unidad más vieja tiene más de N años
  modelYearBefore: { type: Number },   // la unidad más vieja es de un año-modelo anterior a N
  ownerExcluded: { type: Boolean },    // se pide excluir al dueño
  coveragesBeyond: { type: [String], enum: COVERAGE_TYPES, default: [] }, // pide algo fuera de esta lista
  // la regla NO aplica si el cliente coincide con alguna de estas señales
  unless: {
    unitTypes: { type: [String], enum: VEHICLE_TYPES, default: [] },
    trailerTypes: { type: [String], enum: C.TRAILER_TYPES, default: [] },
    operationTypes: { type: [String], enum: OPERATION_TYPES, default: [] },
    commodities: { type: [String], enum: COMMODITIES, default: [] },
  },
  interstate: { type: Boolean },       // el cliente cruza (true) o no cruza (false) estados
  limitedRadius: { type: Boolean },    // true = radio local/intermedio o solo intraestatal
  ownerDrives: { type: Boolean },
  // señales de carga/operación: basta con que el cliente coincida en UNA de las cuatro listas
  unitTypes: { type: [String], enum: VEHICLE_TYPES, default: [] },
  trailerTypes: { type: [String], enum: C.TRAILER_TYPES, default: [] },
  operationTypes: { type: [String], enum: OPERATION_TYPES, default: [] },
  commodities: { type: [String], enum: COMMODITIES, default: [] },
  effect: { type: String, enum: ['excluded', 'case_by_case'], required: true },
  removesCoverages: { type: [String], enum: COVERAGE_TYPES, default: [] }, // solo quita estas coberturas
  note: { type: String, required: true },   // regla original resumida y de qué set viene
}, { _id: false });

/** Cobertura ofrecida con reparos: si el cliente la pide, el market queda en "revisar" con `note`. */
const PfCoverageReviewSchema = new Schema({
  coverage: { type: String, enum: COVERAGE_TYPES, required: true },
  note: { type: String, required: true },
}, { _id: false });

/** `coverage` solo se cotiza junto con `needs` (TI con MTC). Pedirla sin la otra deja el market en "revisar". */
const PfCoverageRequiresSchema = new Schema({
  coverage: { type: String, enum: COVERAGE_TYPES, required: true },
  needs: { type: String, enum: COVERAGE_TYPES, required: true },
}, { _id: false });

/** La MGA publica una lámina por lista de estados: en estos estados rige solo parte de la ficha. */
const PfStateVariantSchema = new Schema({
  states: { type: [String], enum: US_STATES, default: [] },
  note: { type: String, required: true },
  // lo que dice la ficha general pero no la lámina de estos estados → el market queda como alternativo
  notDocumented: {
    operationTypes: { type: [String], enum: OPERATION_TYPES, default: [] },
    commodities: { type: [String], enum: COMMODITIES, default: [] },
    unitTypes: { type: [String], enum: VEHICLE_TYPES, default: [] },
  },
  // campos del prefilter que se reemplazan enteros; el cargador los valida como parte del prefilter
  replace: { type: Schema.Types.Mixed },
}, { _id: false });

const PrefilterSchema = new Schema({
  // geografía
  states: { type: [String], enum: US_STATES, default: [] },   // expandido y concreto
  statesMode: { type: String, enum: STATE_MODES, default: 'listed' },
  excludedStates: { type: [String], enum: US_STATES, default: [] }, // para all_licensed "excepto ..."
  postalCode: { excluded: { type: [String], default: [] }, only: { type: [String], default: [] } },
  geoRestrictions: { type: [PfGeoSchema], default: [] },

  // experiencia
  yearsInBusiness: {
    min: { type: Number, default: null },
    max: { type: Number, default: null },
    newBusiness: { type: String, enum: NEW_BUSINESS, default: 'case_by_case' },
    noLapse: { type: Boolean, default: false },
    preferredMin: { type: Number, default: null },
  },

  // tamaño
  units: {
    min: { type: Number, default: null },
    max: { type: Number, default: null },
    trailersMax: { type: Number, default: null },
    maxWithTrailers: { type: Number, default: null }, // tope si cada unidad de potencia lleva su trailer
  },

  // radio
  operationRadius: {
    unlimitedAllowed: { type: Boolean, default: false },
    minMiles: { type: Number, default: null },
    maxMiles: { type: Number, default: null },
    localAllowed: { type: Boolean, default: null },
    intermediateAllowed: { type: Boolean, default: null },
    longHaulAllowed: { type: Boolean, default: null },
    intrastateAllowed: { type: Boolean, default: null },
    interstateRequired: { type: Boolean, default: false },
  },

  // listas de match
  commodities: { type: pfListOf(COMMODITIES), default: () => ({}) },
  operationTypes: { type: pfListOf(OPERATION_TYPES), default: () => ({}) },
  unitTypes: { type: pfListOf(VEHICLE_TYPES), default: () => ({}) },    // power units (espeja vehicles.acceptedUnitTypes)
  trailerTypes: { type: pfListOf(C.TRAILER_TYPES), default: () => ({}) }, // trailers (espeja vehicles.acceptedTrailerTypes)

  // vehículos
  vehicleAge: {
    maxYears: { type: Number, default: null },
    minModelYear: { type: Number, default: null },
    reviewOverYears: { type: Number, default: null }, // más viejo que esto: lo revisa el underwriter
  },
  gvwLbs: { min: { type: Number, default: null }, max: { type: Number, default: null } },
  annualMileagePerUnitMax: { type: Number, default: null },

  // historial de pérdidas (filtro duro / CBC frecuente)
  lossHistory: {
    lossRatioMaxPct: { type: Number, default: null }, // p.ej. 33 (Canal dumps), 50 (A-One CBC); null = sin tope
    noLossesYears: { type: Number, default: null },   // "sin pérdidas en los últimos N años" (Northland dumps: 3)
  },

  // coberturas
  coverages: {
    offered: { type: [String], enum: COVERAGE_TYPES, default: [] },
    notOffered: { type: [String], enum: COVERAGE_TYPES, default: [] },
    monolineAllowed: { type: Boolean, default: null },
    monolineNotAllowed: { type: [String], enum: COVERAGE_TYPES, default: [] }, // solo estas no se venden solas
    requiresWith: { type: [PfCoverageRequiresSchema], default: [] },
    review: { type: [PfCoverageReviewSchema], default: [] }, // si la piden, hay que confirmar
  },

  // contratos adicionales / filings (proyección de guidelineSets.additionalContracts.items).
  // `endorsements` NO se proyecta: es operativa post-venta, no filtro de colocación.
  // Items limitados a ciertos estados se listan aquí y se detallan en stateRules[].note.
  additionalContracts: {
    offered: { type: [String], enum: ADDITIONAL_CONTRACT_TYPES, default: [] },           // accepted / case_by_case / preferred
    blanketOffered: { type: [String], enum: ADDITIONAL_CONTRACT_TYPES, default: [] },    // se emite blanket
    blanketNotOffered: { type: [String], enum: ADDITIONAL_CONTRACT_TYPES, default: [] }, // "no hacen blanket" explícito
    notOffered: { type: [String], enum: ADDITIONAL_CONTRACT_TYPES, default: [] },        // excluido explícito
  },

  // drivers (subconjunto determinista)
  drivers: {
    minAge: { type: Number, default: null },
    maxAge: { type: Number, default: null },
    reviewUnderAge: { type: Number, default: null },       // más joven que esto: lo revisa el underwriter
    reviewOverAge: { type: Number, default: null },        // mayor que esto: lo revisa el underwriter
    reviewUnderCdlYears: { type: Number, default: null },  // menos CDL que esto: lo revisa el underwriter
    minCdlYears: { type: Number, default: null },
    usLicenseRequired: { type: Boolean, default: false },
    baseStateLicenseRequired: { type: Boolean, default: false },
    mexican: { type: String, enum: DISPOSITION, default: 'not_applicable' },
    maxMexicanPct: { type: Number, default: null },
    mexicanStates: { type: [String], enum: US_STATES, default: [] },           // si hay lista, solo en estos estados
    mexicanNoCoverageStates: { type: [String], enum: US_STATES, default: [] }, // se agregan pero sin cobertura
    international: { type: String, enum: DISPOSITION, default: 'not_applicable' },
    maxInternationalPct: { type: Number, default: null },
    outOfStateLicense: { type: String, enum: DISPOSITION, default: 'not_applicable' },
    ownerMustDrive: { type: Boolean, default: false },
    ownerExcludable: { type: String, enum: DISPOSITION, default: 'not_applicable' },
    maxMinor36m: { type: Number, default: null },
    maxMajor36m: { type: Number, default: null },
    maxAccidents36m: { type: Number, default: null },
    maxAlerts: { type: Number, default: null },
    unsafeAlertDecline: { type: Boolean, default: false },
    issScoreMax: { type: Number, default: null },
  },

  // programas de nicho: el cliente debe coincidir en AL MENOS UNA de estas señales
  requiresAny: {
    unitTypes: { type: [String], enum: VEHICLE_TYPES, default: [] },
    trailerTypes: { type: [String], enum: C.TRAILER_TYPES, default: [] },
    operationTypes: { type: [String], enum: OPERATION_TYPES, default: [] },
    commodities: { type: [String], enum: COMMODITIES, default: [] },
  },

  // reglas con condiciones combinadas (normalmente heredadas de la MGA o de la compañía)
  conditionalRules: { type: [PfConditionalRuleSchema], default: [] },

  // overrides por estado (segunda pasada determinista)
  stateRules: { type: [PfStateRuleSchema], default: [] },

  stateVariants: { type: [PfStateVariantSchema], default: [] },

  // aspectos que quedan para el agente (no filtran duro)
  reviewFlags: { type: [String], default: [] },
}, { _id: false });

const MarketSchema = new Schema({
  slug: { type: String, required: true, unique: true, index: true },
  displayName: { type: String, required: true },

  // identidad de la vía de acceso
  mga: { type: Schema.Types.ObjectId, ref: 'Organization', default: null, index: true }, // null = directo
  carrier: { type: Schema.Types.ObjectId, ref: 'Organization', required: true, index: true },
  program: { name: { type: String }, code: { type: String } },
  isDirect: { type: Boolean, default: false },

  // precedencia de merge: [mga_general, carrier, program, ...]
  guidelineSets: [{ type: Schema.Types.ObjectId, ref: 'GuidelineSet', required: true }],
  mgaGeneralSet: { type: Schema.Types.ObjectId, ref: 'GuidelineSet', default: null },

  // proyección determinista
  prefilter: { type: PrefilterSchema, default: () => ({}) },

  // display / operativa ligera
  amBestRating: { type: String },
  admittedStatus: { type: String, enum: ADMITTED_STATUS, default: 'unknown' },
  responseTime: { type: String },
  status: { type: String, enum: MARKET_STATUS, default: 'active', index: true },

  // metadatos
  capturedAt: { type: Date },
  sourceVersion: { type: String },
  prefilterVersion: { type: Number, default: 1 }, // bump al recalcular
  needsReview: { type: Boolean, default: false },
  reviewNotes: { type: [String], default: [] },
}, { timestamps: true, collection: 'markets' }); // nombre explícito (Mongoose pluralizaría en minúsculas)

// ---------- Índices para pre-filtrado ----------
MarketSchema.index({ status: 1, 'prefilter.states': 1 });                       // estado + activo
MarketSchema.index({ status: 1, 'prefilter.yearsInBusiness.min': 1 });          // experiencia
MarketSchema.index({ status: 1, 'prefilter.units.max': 1 });                    // tamaño
MarketSchema.index({ status: 1, 'prefilter.operationRadius.maxMiles': 1 });     // radio
MarketSchema.index({ status: 1, 'prefilter.commodities.excluded': 1 });         // exclusiones commodity
MarketSchema.index({ status: 1, 'prefilter.coverages.offered': 1 });            // cobertura
MarketSchema.index({ status: 1, 'prefilter.additionalContracts.blanketOffered': 1 }); // blanket AI/WOS/PNC
MarketSchema.index({ status: 1, 'prefilter.drivers.mexican': 1 });              // drivers MX
MarketSchema.index({ status: 1, 'prefilter.drivers.minCdlYears': 1 });          // experiencia CDL
MarketSchema.index({ status: 1, 'prefilter.unitTypes.excluded': 1 });           // tipos de unidad excluidos
MarketSchema.index({ status: 1, 'prefilter.trailerTypes.excluded': 1 });        // tipos de trailer excluidos
MarketSchema.index({ status: 1, 'prefilter.lossHistory.lossRatioMaxPct': 1 });  // loss ratio
MarketSchema.index({ mga: 1, carrier: 1, 'program.name': 1 });                  // vía de acceso
MarketSchema.index({ 'prefilter.stateRules.states': 1 });                       // overrides estado
MarketSchema.index({ carrier: 1, status: 1 });

module.exports = model('Market', MarketSchema);