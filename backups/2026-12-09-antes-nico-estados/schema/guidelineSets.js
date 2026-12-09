'use strict';
/**
 * Colección `guidelineSets`: TODO el contenido de los slides, categorizado.
 * Un documento = un conjunto de guidelines con un `scope`:
 *   - mga_general : guidelines propios de la MGA (invariables entre carriers)
 *   - carrier     : guidelines de un carrier accedido vía una MGA (o directo)
 *   - program     : variante de programa (Canal Test Drive, Northland Small Fleet…)
 *   - coverage_line : coberturas adicionales a nivel MGA (Excess, WC, Pollution…)
 *
 * Los `markets` referencian estos sets en orden de precedencia y denormalizan
 * un `prefilter` para el filtrado determinista. Aquí se conserva el detalle
 * completo + texto crudo para el razonamiento fino del agente.
 */
const { Schema, model } = require('mongoose');
const C = require('./common');

const {
  SourceRefSchema, NumericRuleSchema, listRuleOf, StateSetSchema, StateRuleSchema,
  TierSchema, GeoRestrictionSchema, ViolationRuleSchema, MoneySchema, categoryBase,
  COVERAGE_TYPES, OPERATION_TYPES, COMMODITIES, VEHICLE_TYPES, TRAILER_TYPES, DISPOSITION,
  ENTITY_TYPES, US_STATES, NEW_BUSINESS, SET_SCOPES,
  ENDORSEMENT_TYPES, ADDITIONAL_CONTRACT_TYPES, ISSUANCE_MODES, REFUND_BASIS,
  CONTRACT_PRICE_PER, GUIDELINE_SET_STATUS,
} = C;

// ----- sub-esquemas de detalle -----
const CoverageLimitSchema = new Schema({
  coverage: { type: String, enum: COVERAGE_TYPES },
  limitMin: { type: Number }, limitMax: { type: Number },
  limitOptions: { type: [String], default: [] },   // "$2M CSL", "250/500/100"
  deductible: { type: Number },
  deductibleType: { type: String },                // "diminishing"
  states: { type: [String], enum: US_STATES },
  entityTypes: { type: [String], enum: ENTITY_TYPES },
  unitsMin: { type: Number }, unitsMax: { type: Number },
  note: { type: String },
}, { _id: false });

const DiscountSchema = new Schema({
  name: { type: String },
  pctMin: { type: Number }, pctMax: { type: Number },
  conditions: { type: [String], default: [] },
  programs: { type: [String], default: [] },
  stackable: { type: Boolean },
  note: { type: String },
  raw: { type: [SourceRefSchema], default: [] },
}, { _id: false });

const RateTableRowSchema = new Schema({
  unitsMin: { type: Number }, unitsMax: { type: Number },
  premium: { type: Number },
  premiumByState: { type: Map, of: Number },       // { NJ: 1000 }
  blanketPackage: { type: String },                // "Included" | "$150"
  fee: { type: Number },
  totalBeforeTaxes: { type: Number },
  note: { type: String },
}, { _id: false });

const CrossMarketRuleSchema = new Schema({
  kind: { type: String },   // 'conflict_quote' | 'duplicate_entity' | 'underlying_rating' | 'system_check' | 'no_requote'
  target: { type: String }, // "BHHC", "Redwood Fire", "RRG", "UIIA", "USDOT"
  rule: { type: String },
  disposition: { type: String, enum: DISPOSITION, default: 'excluded' },
  note: { type: String },
}, { _id: false });

const ClassCodeSchema = new Schema({
  code: { type: String }, label: { type: String },
}, { _id: false });

// ----- categorías (11 base + extensiones detectadas) -----
const AccessStatesSchema = new Schema({
  ...categoryBase,
  states: { type: StateSetSchema, default: () => ({}) },
  stateRules: { type: [StateRuleSchema], default: [] },
  geoRestrictions: { type: [GeoRestrictionSchema], default: [] },
  competitiveness: { notCompetitive: { type: [String], default: [] }, veryCompetitive: { type: [String], default: [] } },
});

const CoveragesSchema = new Schema({
  ...categoryBase,
  offered: { type: listRuleOf(COVERAGE_TYPES), default: () => ({}) },
  limits: { type: [CoverageLimitSchema], default: [] },
  limitTiers: { type: [TierSchema], default: [] },
  monolineAllowed: { type: Boolean, default: null },
  mustQuoteWith: { type: [String], default: [] },   // NTL/GL deben ir con APD o MTC
  classCodes: {
    wc: { type: [ClassCodeSchema], default: [] },
    gl: { type: [String], default: [] },
    naicSic: { type: [ClassCodeSchema], default: [] },
  },
});

const BusinessExperienceSchema = new Schema({
  ...categoryBase,
  yearsInBusiness: { type: NumericRuleSchema, default: () => ({}) },
  newBusiness: { type: String, enum: NEW_BUSINESS, default: 'case_by_case' },
  newBusinessConditions: { type: [String], default: [] },
  preferredMinYears: { type: Number },
  noLapseRequired: { type: Boolean, default: false },
  maxGapDays: { type: Number },
  priorInsuranceYearsMin: { type: Number },
  tiers: { type: [TierSchema], default: [] },
  stateRules: { type: [StateRuleSchema], default: [] },
});

const CommoditiesSchema = new Schema({
  ...categoryBase,
  list: { type: listRuleOf(COMMODITIES), default: () => ({}) },
  hazmatClassesAllowed: { type: [String], default: [] },
  minHazmatExposurePct: { type: Number },
  maxHazmatExposurePct: { type: Number },
  commodityPercentagesRequired: { type: Boolean, default: false },
});

const OperationRadiusSchema = new Schema({
  ...categoryBase,
  miles: { type: NumericRuleSchema, default: () => ({}) },
  unlimitedAllowed: { type: Boolean, default: false },
  haulTypes: { type: listRuleOf(OPERATION_TYPES), default: () => ({}) }, // local/intermediate/long
  intrastateAllowed: { type: Boolean, default: null },
  interstateRequired: { type: Boolean, default: false },
  mileageDistribution: { type: [GeoRestrictionSchema], default: [] }, // % por estado
  stateRules: { type: [StateRuleSchema], default: [] },
});

const VehiclesSchema = new Schema({
  ...categoryBase,
  // Power units y trailers separados: se filtran independiente (p.ej. IAT power ≤25
  // años / trailers ≤30; NICO frac sand: trailer PNEUMATIC sí, DUMP no).
  // ListRule (mode + accepted/excluded/caseByCase) porque muchos carriers se
  // definen por exclusión ("todo excepto X") o por aceptación condicional.
  acceptedUnitTypes: { type: listRuleOf(VEHICLE_TYPES), default: () => ({}) },    // vocab: VEHICLE_TYPES (power units)
  acceptedTrailerTypes: { type: listRuleOf(TRAILER_TYPES), default: () => ({}) }, // vocab: TRAILER_TYPES
  age: { type: NumericRuleSchema, default: () => ({}) },
  minModelYear: { type: Number },
  gvwLbs: { type: NumericRuleSchema, default: () => ({}) },
  powerUnits: { type: NumericRuleSchema, default: () => ({}) },
  trailers: { type: NumericRuleSchema, default: () => ({}) },
  unitsMustEqualDrivers: { type: Boolean, default: false },
  unitsCannotExceedDrivers: { type: Boolean, default: false },
  ownedFleetMinPct: { type: Number },
  inspectionRequiredOverYears: { type: Number },
  tiers: { type: [TierSchema], default: [] },
  stateRules: { type: [StateRuleSchema], default: [] },
});

const DriversSchema = new Schema({
  ...categoryBase,
  age: { type: NumericRuleSchema, default: () => ({}) },
  ageBands: { type: [TierSchema], default: [] },      // 21-22 submit, 23 limpio, 66-70 submit
  minCdlYears: { type: Number },
  cdlPermitCounts: { type: Boolean, default: true },
  usLicenseRequired: { type: Boolean, default: false },
  baseStateLicenseRequired: { type: Boolean, default: false },
  outOfStateLicense: { type: String, enum: DISPOSITION, default: 'not_applicable' },
  outOfStateSwitchDays: { type: Number },
  mexicanDrivers: { type: String, enum: DISPOSITION, default: 'not_applicable' },
  maxMexicanPct: { type: Number },
  internationalDrivers: { type: String, enum: DISPOSITION, default: 'not_applicable' },
  maxInternationalPct: { type: Number },
  ownerMustBeDriver: { type: Boolean, default: false },
  ownerExcludable: { type: String, enum: DISPOSITION, default: 'not_applicable' },
  ownerExclusionConditions: { type: [String], default: [] },
  violations: { type: [ViolationRuleSchema], default: [] },
  maxAlerts: { type: Number },
  unsafeAlertDecline: { type: Boolean, default: false },
  issScoreMax: { type: Number },
  maxOutOfServiceInspections: { type: Number },
  stateRules: { type: [StateRuleSchema], default: [] },
});

const OperationTypesSchema = new Schema({
  ...categoryBase,
  list: { type: listRuleOf(OPERATION_TYPES), default: () => ({}) },
});

const BorSchema = new Schema({
  ...categoryBase,
  allowed: { type: String, enum: DISPOSITION, default: 'not_applicable' },
  leadTimeBusinessDays: { type: Number },
  leadTimeHours: { type: Number },
  letterRequirements: { type: [String], default: [] },
  midTermAllowed: { type: Boolean, default: null },
  counterBorBlocksResend: { type: Boolean, default: false },
  stateScope: { type: StateSetSchema, default: () => ({}) },
  suspendedStates: { type: [String], enum: US_STATES, default: [] },
  commissionNote: { type: String },
});

const AdditionalAuthoritiesSchema = new Schema({
  ...categoryBase,
  inHouseBinding: { type: Boolean, default: false },
  sameDayBinding: { type: Boolean, default: false },
  inHouseUnitsRange: { type: NumericRuleSchema, default: () => ({}) },
  approvalExemptUnitsRange: { type: NumericRuleSchema, default: () => ({}) },
  activationVia: { type: String },   // "QC", "Dotribe"
});

const LossHistorySchema = new Schema({
  ...categoryBase,
  lossRunsYears: { type: Number },
  valuedWithinDays: { type: Number },
  noLossesYears: { type: Number },
  lossRatioMaxPct: { type: Number },
  lossFrequency: { type: String },   // "<=1 loss por 4 units (<=33%)"
  excludedFromRating: [{ type: { type: String }, threshold: Number, note: String }],
  cleanMvrYears: { type: Number },
});

const SubmissionSchema = new Schema({
  ...categoryBase,
  acordForms: { type: [String], default: [] },
  applications: [{ name: String, url: String, note: String }],
  documents: { type: [String], default: [] },
  excelColumns: { vehicles: { type: [String], default: [] }, drivers: { type: [String], default: [] } },
  questionnaire: { type: [String], default: [] },
  estimatesRequired: { type: [String], default: [] },
  leadTimeDays: { type: Number },
});

const PricingSchema = new Schema({
  ...categoryBase,
  minPremium: { type: MoneySchema, default: () => ({}) },
  minPremiumByContext: { type: [TierSchema], default: [] },
  rateTable: { type: [RateTableRowSchema], default: [] },
  fees: { type: [MoneySchema], default: [] },
  triaPct: { type: Number },
  taxesNote: { type: String },
  discounts: { type: [DiscountSchema], default: [] },
  estimates: { type: [String], default: [] },
  confidentiality: { type: String, default: 'public' }, // 'internal_only'
});

const FinancingSchema = new Schema({
  ...categoryBase,
  ownFinancing: { type: Boolean, default: null },
  thirdParty: { type: [String], default: [] },
  faDownPaymentPct: { type: Number },
  installments: { type: Number },
  installmentsInterest: { type: Boolean },
  directBillOnly: { type: Boolean, default: false },
  noExternalFinancing: { type: Boolean, default: false },
  dpUpfront: { type: Boolean, default: false },
  excludedPaymentMethods: { type: [String], default: [] },
});

const ServiceSchema = new Schema({
  ...categoryBase,
  responseTime: { type: String },
  businessHours: { type: String },
  contacts: [{ name: String, phone: String, email: String, url: String, note: String }],
  raterUrl: { type: String },
});

const TechnologySchema = new Schema({
  ...categoryBase,
  eldRequired: { type: Boolean, default: false },
  eldMinDataDays: { type: Number },
  allowedEldProviders: { type: [String], default: [] },
  telematicsRequired: { type: Boolean, default: false },
  dashcamRequired: { type: Boolean, default: false },
  camerasRequired: { type: Boolean, default: false },
  usdotMatchRequired: { type: Boolean, default: false },
  usdotRefreshNote: { type: String },
});

// ----- endorsements: cambios a una póliza ya emitida (+ cancelación / reinstalación) -----
/** Regla de un tipo de endoso. */
const EndorsementRuleSchema = new Schema({
  type: { type: String, enum: ENDORSEMENT_TYPES, required: true },
  disposition: { type: String, enum: DISPOSITION, default: 'accepted' },
  coverages: { type: [String], enum: COVERAGE_TYPES, default: [] }, // ADD_COVERAGE: cuáles; vacío = n/a
  contractTypes: { type: [String], enum: ADDITIONAL_CONTRACT_TYPES, default: [] }, // ADD_ADDITIONAL_INTEREST
  states: { type: [String], enum: US_STATES, default: [] },        // vacío = todos
  program: { type: String },
  conditions: { type: [String], default: [] },
  maxCount: { type: Number },             // p.ej. 3 unidades…
  windowMonths: { type: Number },         // …en 6 meses
  overLimitConsequence: { type: String }, // "alerta; pueden cancelar la póliza"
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
    requestChannel: { type: String },      // "correo con nº de caso", "portal", "teléfono"
    processedBy: { type: String },         // "Dotribe", "UW de la MGA"
    activationVia: { type: String },       // "QC Endorsements"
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
    freeOccurrences: { type: Number },     // A-One: la 1ª gratis
    fees: { type: [MoneySchema], default: [] },
    requiresNoLossLetter: { type: Boolean, default: null },
    conditions: { type: [String], default: [] },
    note: { type: String },
    raw: { type: [SourceRefSchema], default: [] },
  },
  stateRules: { type: [StateRuleSchema], default: [] },
});

// ----- additionalContracts: AI / WOS / PNC / Loss Payee / filings / UIIA / COIs -----
/** Precio de un contrato adicional, opcionalmente por rango de unidades / estado. */
const ContractPriceSchema = new Schema({
  unitsMin: { type: Number }, unitsMax: { type: Number },
  states: { type: [String], enum: US_STATES, default: [] },
  amount: { type: Number },               // null si es incluido
  currency: { type: String, default: 'USD' },
  per: { type: String, enum: CONTRACT_PRICE_PER, default: 'each' },
  included: { type: Boolean, default: false }, // incluido en la prima sin costo
  note: { type: String },
}, { _id: false });

/**
 * Un contrato / certificado adicional o filing.
 * `disposition`, `blanketDisposition`, `scheduledDisposition` sin default: ausente = no lo dice el slide.
 */
const AdditionalContractSchema = new Schema({
  type: { type: String, enum: ADDITIONAL_CONTRACT_TYPES, required: true },
  label: { type: String },                // texto original si es OTHER / STATE_FILING o con matiz
  disposition: { type: String, enum: DISPOSITION },
  issuance: { type: String, enum: ISSUANCE_MODES, default: 'unknown' },
  blanketDisposition: { type: String, enum: DISPOSITION },   // "no ofrecen blanket" = excluded
  scheduledDisposition: { type: String, enum: DISPOSITION },
  appliesToCoverages: { type: [String], enum: COVERAGE_TYPES, default: [] }, // AI sobre AL vs GL
  states: { type: StateSetSchema },       // ausente = donde opere el set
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
  certificates: {                            // emisión de COIs
    issuedBy: { type: String },              // "agencia", "carrier", "MGA"
    selfServicePortal: { type: String },     // "FAO"
    limitations: { type: [String], default: [] }, // "COIs de FAO no muestran Blanket Waiver/AI"
    turnaround: { type: String },
    contacts: [{ name: String, phone: String, email: String, url: String, note: String }],
    raw: { type: [SourceRefSchema], default: [] },
  },
  stateRules: { type: [StateRuleSchema], default: [] },
});

const OthersSchema = new Schema({ ...categoryBase });

const GuidelineSetSchema = new Schema({
  slug: { type: String, required: true, unique: true, index: true },
  scope: { type: String, enum: SET_SCOPES, required: true, index: true },
  ownerOrg: { type: Schema.Types.ObjectId, ref: 'Organization', required: true, index: true }, // MGA o carrier directo
  carrierOrg: { type: Schema.Types.ObjectId, ref: 'Organization', index: true }, // null en mga_general
  program: { name: { type: String }, code: { type: String }, note: { type: String } },
  displayName: { type: String },

  // --- 11 categorías base ---
  accessStates: { type: AccessStatesSchema, default: () => ({}) },
  coverages: { type: CoveragesSchema, default: () => ({}) },
  businessExperience: { type: BusinessExperienceSchema, default: () => ({}) },
  commodities: { type: CommoditiesSchema, default: () => ({}) },
  operationRadius: { type: OperationRadiusSchema, default: () => ({}) },
  vehicles: { type: VehiclesSchema, default: () => ({}) },
  drivers: { type: DriversSchema, default: () => ({}) },
  operationTypes: { type: OperationTypesSchema, default: () => ({}) },
  bor: { type: BorSchema, default: () => ({}) },
  additionalAuthorities: { type: AdditionalAuthoritiesSchema, default: () => ({}) },
  others: { type: OthersSchema, default: () => ({}) },

  // --- extensiones detectadas en los slides ---
  lossHistory: { type: LossHistorySchema, default: () => ({}) },
  submission: { type: SubmissionSchema, default: () => ({}) },
  pricing: { type: PricingSchema, default: () => ({}) },
  financing: { type: FinancingSchema, default: () => ({}) },
  service: { type: ServiceSchema, default: () => ({}) },
  technology: { type: TechnologySchema, default: () => ({}) },
  endorsements: { type: EndorsementsSchema, default: () => ({}) },           // endosos, cancelación, reinstalación
  additionalContracts: { type: AdditionalContractsSchema, default: () => ({}) }, // AI/WOS/PNC/LP, filings, UIIA, COIs
  crossMarketRules: { type: [CrossMarketRuleSchema], default: [] },
  referrals: [{ name: String, role: String, phone: String, email: String, note: String }],

  // --- metadatos / vigencia ---
  capturedAt: { type: Date },
  sourceVersion: { type: String },
  effectiveFrom: { type: Date },
  effectiveTo: { type: Date },
  status: { type: String, enum: GUIDELINE_SET_STATUS, default: 'active', index: true },
  needsReview: { type: Boolean, default: false },
  reviewNotes: { type: [String], default: [] },
}, { timestamps: true, collection: 'guidelineSets' }); // nombre explícito (Mongoose pluralizaría en minúsculas)

GuidelineSetSchema.index({ ownerOrg: 1, carrierOrg: 1, scope: 1 });
GuidelineSetSchema.index({ 'program.name': 1 });

module.exports = model('GuidelineSet', GuidelineSetSchema);