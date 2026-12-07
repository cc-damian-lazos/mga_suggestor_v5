# Ejemplos de consulta — pre-filtrado determinista (sin AI)

Arquitectura de evaluación en 3 etapas:
1. **Etapa 1 (índices, Mongo `find`)**: filtros gruesos sobre `markets.prefilter` (estado, años, unidades, radio, coberturas, exclusiones de commodity, drivers MX). Devuelve candidatos duros.
2. **Etapa 2 (determinista, `aggregate`/`$filter`)**: refina con `stateRules`, `geoRestrictions`, tiers y system-checks del perfil (condado, garaging, % millaje, entidad×units, new-business radio federal). Sigue sin AI.
3. **Etapa 3 (AI)**: sobre los sobrevivientes que tengan `reviewFlags` o cuyo commodity/operación caiga en `caseByCase`, el agente lee `guidelineSets` (texto crudo) y razona matices.

> Las consultas son ilustrativas (shell/driver), no código de la aplicación.

## Perfil de cliente de ejemplo

```js
const client = {
  state: 'TX', postalCode: '77002', county: 'Harris', city: 'Houston',
  entityType: 'LLC',
  yearsInBusiness: 1, isNewBusiness: true, priorInsuranceYears: 1, gapDays: 0,
  powerUnits: 2, trailers: 2,
  operationRadiusMiles: 'unlimited',      // o un número, p.ej. 600
  haulType: 'LONG_HAUL', intrastate: false,
  commodities: ['SAND_GRAVEL'],
  operationTypes: ['FOR_HIRE', 'LONG_HAUL'],
  unitTypes: ['TRACTOR'], trailerTypes: ['TRAILER'], vehicleModelYear: 2015,
  annualMileagePerUnit: 100000,
  lossRatioPct: 20, yearsWithoutLosses: 1,
  requestedCoverages: ['AL', 'APD', 'MTC'],
  drivers: {
    count: 2, minAge: 30, maxAge: 55, minCdlYears: 3,
    mexicanPct: 0, internationalPct: 0, outOfStateLicense: false,
    ownerIsDriver: true, ownerExcluded: false,
    minorViolations36m: 1, majorViolations36m: 0, accidents36m: 0,
    cabAlerts: 0, unsafeAlert: false, issScore: 60,
    usLicense: true, baseStateLicense: true,
  },
  // system / cross-market checks
  hasUiia: false, saferOutOfService: false, currentlyWithProgressive: false,
  bhhcFormalQuote: false, insuredWithRedwoodFire: false, garagingState: 'TX',
};
```

## Query 1 — Etapa 1: candidatos duros (index-backed)

```js
const miles = client.operationRadiusMiles; // 'unlimited' | number
const radiusCond = (miles === 'unlimited')
  ? { 'prefilter.operationRadius.unlimitedAllowed': true }
  : { $and: [
      { $or: [ { 'prefilter.operationRadius.unlimitedAllowed': true },
               { 'prefilter.operationRadius.maxMiles': { $gte: miles } },
               { 'prefilter.operationRadius.maxMiles': null } ] },
      { $or: [ { 'prefilter.operationRadius.minMiles': null },
               { 'prefilter.operationRadius.minMiles': { $lte: miles } } ] },
    ] };

db.markets.find({
  status: 'active',

  // estado (3 modos)
  $or: [
    { 'prefilter.states': client.state },
    { 'prefilter.statesMode': 'all_except', 'prefilter.states': { $exists: true } }, // expandido en write
    { 'prefilter.statesMode': 'all_licensed' }, // se valida contra org.licensedStates en etapa 2
  ],

  // experiencia / new business
  $or: [ { 'prefilter.yearsInBusiness.min': { $lte: client.yearsInBusiness } },
         { 'prefilter.yearsInBusiness.newBusiness': 'accepted' } ],
  'prefilter.yearsInBusiness.newBusiness': { $ne: 'excluded' },

  // tamaño
  $or: [ { 'prefilter.units.max': null }, { 'prefilter.units.max': { $gte: client.powerUnits } } ],
  $or: [ { 'prefilter.units.min': null }, { 'prefilter.units.min': { $lte: client.powerUnits } } ],

  // radio
  ...radiusCond,

  // coberturas pedidas deben estar ofrecidas y no excluidas
  'prefilter.coverages.offered': { $all: client.requestedCoverages },
  'prefilter.coverages.notOffered': { $nin: client.requestedCoverages },

  // commodities: ninguna excluida; si hay allow-list, todas aceptadas
  'prefilter.commodities.excluded': { $nin: client.commodities },
  $or: [ { 'prefilter.commodities.allowAny': true },
         { 'prefilter.commodities.accepted': { $all: client.commodities } } ],

  // operation types excluidos
  'prefilter.operationTypes.excluded': { $nin: client.operationTypes },

  // tipos de unidad / trailer: ninguna excluida; si hay allow-list, todas aceptadas
  'prefilter.unitTypes.excluded': { $nin: client.unitTypes },
  $or: [ { 'prefilter.unitTypes.allowAny': true },
         { 'prefilter.unitTypes.accepted': { $all: client.unitTypes } } ],
  'prefilter.trailerTypes.excluded': { $nin: client.trailerTypes },
  $or: [ { 'prefilter.trailerTypes.allowAny': true },
         { 'prefilter.trailerTypes.accepted': { $all: client.trailerTypes } } ],

  // historial de pérdidas
  $or: [ { 'prefilter.lossHistory.lossRatioMaxPct': null },
         { 'prefilter.lossHistory.lossRatioMaxPct': { $gte: client.lossRatioPct } } ],
  $or: [ { 'prefilter.lossHistory.noLossesYears': null },
         { 'prefilter.lossHistory.noLossesYears': { $lte: client.yearsWithoutLosses } } ],

  // drivers mexicanos / internacionales (solo si el cliente los tiene)
  ...(client.drivers.mexicanPct > 0 ? {
    'prefilter.drivers.mexican': { $ne: 'excluded' },
    $or: [ { 'prefilter.drivers.maxMexicanPct': null },
           { 'prefilter.drivers.maxMexicanPct': { $gte: client.drivers.mexicanPct } } ],
  } : {}),
  ...(client.drivers.internationalPct > 0 ? {
    'prefilter.drivers.international': { $ne: 'excluded' },
  } : {}),

  // edad / CDL del driver más restrictivo del cliente
  $or: [ { 'prefilter.drivers.minAge': null }, { 'prefilter.drivers.minAge': { $lte: client.drivers.minAge } } ],
  $or: [ { 'prefilter.drivers.maxAge': null }, { 'prefilter.drivers.maxAge': { $gte: client.drivers.maxAge } } ],
  $or: [ { 'prefilter.drivers.minCdlYears': null }, { 'prefilter.drivers.minCdlYears': { $lte: client.drivers.minCdlYears } } ],
}, {
  slug: 1, displayName: 1, mga: 1, carrier: 1, 'program.name': 1,
  'prefilter.reviewFlags': 1, amBestRating: 1,
});
```

Resultado esperado para el perfil: `rps-nico-tx` (TX, new venture arena/grava ACC), `amwins-nico` (all_licensed, arena/grava CBC), `progressive-direct` (TX, pero new-business+radio se revisa en etapa 2), etc. `amwins-canal` queda fuera si `commodities.accepted` no cubre o por radio/unidades en etapa 2.

## Query 2 — Etapa 2: refinamiento por estado / geografía / tiers (determinista)

```js
db.markets.aggregate([
  { $match: { /* mismo $match de Query 1 */ } },

  // override por estado: si existe una stateRule para client.state, aplica sus límites
  { $addFields: {
      applicableStateRule: {
        $filter: {
          input: '$prefilter.stateRules', as: 'r',
          cond: { $in: [client.state, '$$r.states'] },
        },
      },
      // geografía sub-estatal que excluye al cliente (condado/ciudad/ZIP/garaging)
      geoHardFail: {
        $anyElementTrue: {
          $map: {
            input: '$prefilter.geoRestrictions', as: 'g',
            in: {
              $and: [
                { $eq: ['$$g.rule', 'excluded'] },
                { $or: [
                  { $and: [ { $eq: ['$$g.level', 'state'] }, { $eq: ['$$g.state', client.garagingState] } ] },
                  { $and: [ { $eq: ['$$g.level', 'county'] }, { $eq: ['$$g.state', client.state] }, { $in: [client.county, '$$g.names'] } ] },
                  { $and: [ { $eq: ['$$g.level', 'zip'] }, { $in: [client.postalCode, '$$g.zips'] } ] },
                ] },
              ],
            },
          },
        },
      },
    } },

  // aplica límites de la stateRule (años / unidades / edad de vehículo)
  { $match: {
      geoHardFail: false,
      $and: [
        { $or: [ { applicableStateRule: { $size: 0 } },
                 { $lte: [ { $ifNull: [ { $arrayElemAt: ['$applicableStateRule.yearsMin', 0] }, 0 ] }, client.yearsInBusiness ] } ] },
        { $or: [ { applicableStateRule: { $size: 0 } },
                 { $gte: [ { $ifNull: [ { $arrayElemAt: ['$applicableStateRule.unitsMax', 0] }, 9999 ] }, client.powerUnits ] } ] },
      ],
    } },

  // system / cross-market checks del perfil (deterministas, sin AI)
  { $match: {
      $nor: [
        { slug: 'progressive-direct', $expr: { $eq: [client.hasUiia, true] } },
        { slug: 'progressive-direct', $expr: { $eq: [client.saferOutOfService, true] } },
        { slug: 'progressive-direct', $expr: { $eq: [client.currentlyWithProgressive, true] } },
        { 'prefilter.reviewFlags': 'crossMarket.BHHC', $expr: { $eq: [client.bhhcFormalQuote, true] } },
        { 'prefilter.reviewFlags': 'crossMarket.RedwoodFire', $expr: { $eq: [client.insuredWithRedwoodFire, true] } },
      ],
    } },

  { $project: { slug: 1, displayName: 1, 'prefilter.reviewFlags': 1, applicableStateRule: 1 } },
]);
```

Nota: los checks cross-market que dependen de flags del cliente se pueden modelar como campos booleanos en `prefilter` (p.ej. `requiresNoUiia`) para filtrarlos en Query 1 sin `$expr`; aquí se muestran con `$expr` por claridad.

## Query 3 — Etapa 3 insumo: candidatos con matices para el agente (case-by-case)

```js
// Sobrevivientes de etapa 2 que requieren razonamiento fino:
db.markets.find({
  status: 'active',
  $or: [
    { 'prefilter.reviewFlags': { $ne: [] } },
    { 'prefilter.commodities.caseByCase': { $in: client.commodities } },
    { 'prefilter.operationTypes.caseByCase': { $in: client.operationTypes } },
    { 'prefilter.drivers.mexican': 'case_by_case' },
    { 'prefilter.drivers.outOfStateLicense': 'case_by_case' },
  ],
}, { slug: 1, guidelineSets: 1, 'prefilter.reviewFlags': 1 })
// -> con guidelineSets se hace $lookup a guidelineSets y se entrega al agente
//    el texto crudo (raw.rawText) + notes para decidir accepted / submit / decline.
```

## Cómo se combinan MGA general + carrier + programa

- `markets.guidelineSets` = `[mga_general, carrier, program?]` en orden de precedencia.
- **Merge de contenido** (para el agente): deep-merge donde el último gana en escalares; las **exclusiones se unen** (una exclusión de la MGA no se revierte por el carrier salvo mención explícita); las allow-list se intersectan; `case_by_case` se conserva; `stateRules`/`tiers`/`program` sobrescriben el global **solo dentro de su scope**.
- **Prefilter** = proyección del merge, recalculada al escribir (`prefilterVersion++`). Los filtros deterministas nunca leen `guidelineSets` directamente: leen `prefilter`.
- Ejemplo real: `rps-nico-tx` hereda de `rps-mga-general` ("new ventures solo Canal") pero el set de programa TX documenta la excepción del carrier (pickups/arena desde new venture) → el merge marca `reviewFlags` y el agente confirma; el prefilter de TX usa `states:['TX']` y las reglas del programa.