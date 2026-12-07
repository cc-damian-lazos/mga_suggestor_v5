# Validación del esquema contra CADA imagen (60/60)

Confirmación de que ningún guideline real queda sin poder representarse.
"Ubicación" = categoría/campo de `guidelineSets` (y su proyección en `markets.prefilter`).
`needsReview` = contradicción/typo/pendiente conservado como raw + flag (no asumido).

| # | Archivo | Compañía / bloque | Representable | Ubicación en esquema | Notas / flags |
|---|---|---|---|---|---|
| 1 | a-one_1.png | A-One general | Sí | accessStates.states; coverages; drivers(age,violations,mexican,cdl); vehicles(age,gvw); businessExperience(newBusiness,tiers); lossHistory(lossRatio); bor; pricing; financing; service; submission; endorsements; additionalContracts | edad unidad 20 vs 15 → needsReview |
| 2 | a-one_2.png | A-One acc/exc | Sí | commodities.list; operationTypes.list; vehicles.acceptedUnitTypes; coverages.limits(NJ); drivers.stateRules(NY en NJ) | cereal vs grain; bullet truncado ">4 units" → needsReview |
| 3 | amwins_1.png | AmWINS MGA general | Sí | scope mga_general: accessStates(states,competitiveness,geo); coverages; pricing.min; crossMarketRules(carrier notes NICO/GreatAmerican); drivers.stateRules(CAB); operationRadius.stateRules(LA); vehicles.stateRules(MI) | — |
| 4 | amwins_2.png | AmWINS MGA general (>2 units, WC) | Sí | submission(applications,documents); coverages.classCodes? WC req → submission; pricing | — |
| 5 | amwins_3.png | AmWINS Northland | Sí | accessStates.states+stateRules(fleets); businessExperience(tiers,stateRules); vehicles(tiers edad); drivers; coverages(monoline false); financing | fleets states list distinta → stateRules |
| 6 | amwins_4.png | AmWINS IAT | Sí | businessExperience; vehicles(types,age); operationTypes; bor(leadTime,letter); additionalAuthorities(inHouse); commodities | — |
| 7 | amwins_5.png | AmWINS Canal general | Sí | accessStates(all_except); businessExperience(newBusiness,tiers); operationRadius; commodities; vehicles; drivers(mexican exc); bor; operationTypes | "Arkansas (AK)" typo → needsReview |
| 8 | amwins_6.png | AmWINS Canal 1año/2año/prohibidos | Sí | businessExperience.tiers(overridesPrevious); drivers(owner,vios,alerts); commodities.list(excl); vehicles | hotshot/pickups acc vs exc → needsReview |
| 9 | amwins_7.png | AmWINS Canal Dumps/Pickups | Sí | operationRadius(miles, stateRules); vehicles(types dually, minModelYear); drivers; lossHistory(lossRatio); bor | radio >500 vs ≤300 → needsReview |
| 10 | amwins_8.png | AmWINS NICO general | Sí | accessStates(all_licensed excl); drivers(mexican CBC pct, age, outOfState); commodities; crossMarket(BHHC); pricing.estimates; financing; service | excl WA vs s9 LA → needsReview |
| 11 | amwins_9.png | AmWINS NICO acc/exc | Sí | commodities.list; operationTypes; crossMarket(Redwood); additionalContracts(PRIMARY_NON_CONTRIBUTORY, AI) | excl LA vs s8 WA → needsReview |
| 12 | amwins_10.png | AmWINS Parkwood + Palomar | Sí | DOS guidelineSets carrier + DOS markets; Parkwood: drivers(age bands), vehicles(age), businessExperience(0-36m); Palomar: coverages.limits($250k,ded diminishing), units | un slide ≠ un doc |
| 13 | amwins_11.png | AmWINS Spinnaker | Sí | submission.questionnaire; technology(dashcamRequired); accessStates(TX,CA) | cuestionario = questionnaire |
| 14 | amwins_12.png | AmWINS Canopius + National Indemnity | Sí | DOS sets/markets; Canopius: coverages(monoline, mustQuoteWith, stateRules GL/NTL); NI: businessExperience(stateRules TX), drivers(international exc), operationTypes(public auto) | — |
| 15 | amwins_13.png | AmWINS Nirvana + Berkley Prime | Sí | DOS sets/markets; Nirvana: technology(allowedEldProviders), units(conflict); Berkley: vehicles(age,annualMileage), drivers(alerts), businessExperience(noLapse), submission(IFTAS) | Nirvana 11+ vs cualquiera → needsReview |
| 16 | amwins_14.png | AmWINS Crum & Forster | Sí | accessStates; units(1-14); businessExperience(3 años) | — |
| 17 | amwins_15.png | AmWINS Coberturas Adicionales | Sí | scope coverage_line: coverages(EXCESS/UMBRELLA/WC/POLLUTION/OCC_ACC); submission(excelColumns,estimates); crossMarket(no RRG underlying); pricing; referrals? | WC mín 5 drivers → drivers/units |
| 18 | amwins_16.png | AmWINS GL instalaciones | Sí | scope coverage_line: coverages.classCodes.gl(CG…); commodities(excl bebés); submission; crossMarket(UW approval) | — |
| 19 | empire_underwritters_1.png | Empire MTC/GL/Garage (5 carriers) | Sí | scope carrier por carrier o set multi-carrier; businessExperience.tiers(<3/≥3 → cargo/premium); drivers(violations); bor? ; submission(diligentEffort por carrier); financing; service(hours) | Diligent Effort solo United Specialty → override por carrier |
| 20 | empire_underwritters_2.png | Empire WC (5 carriers) | Sí | coverages(WC)+classCodes.wc+naicSic; businessExperience.stateRules(CA2,AZ,NV,CO,FL,NC); pricing.minPremium stateRules; financing(no) | "North Carolina (CA)" typo → needsReview |
| 21 | progressive_1.png | Progressive inaceptable | Sí | operationTypes.list; vehicles(units); crossMarket(UIIA,OUT_OF_SERVICE,no_requote); coverages(BMC-34 exc, MTC household exc); businessExperience(newBusiness radius) | — |
| 22 | progressive_2.png | Progressive generalidades | Sí | vehicles(portal counts); operationRadius(garaging distance); financing(EIN); service(contacts); coverages(blanket TX/OK); technology; pricing(late fee) | — |
| 23 | progressive_3.png | Progressive generalidades (dup) | Sí | mismo set (raw duplicado conservado); submission(exclusion forms); pricing(discounts snapshot) | duplicación de bullets → raw |
| 24 | progressive_4.png | Progressive nota importante + NM + NTL | Sí | coverages.limitTiers(NM entidad×units); technology(usdotRefresh); financing(no Amex); operationTypes(NTL definition); submission(loss run letter) | tabla NM = limitTiers |
| 25 | progressive_5.png | Progressive descuentos | Sí | pricing.discounts (ES + EN raw) | ES 17/13 vs EN 15 → needsReview |
| 26 | progressive_6.png | Progressive flotas + expediter | Sí | vehicles(units/trailers tiers); businessExperience(3 años); operationRadius(unlimited); drivers(mexican stateRules); operationTypes(expediter definition); submission(acord 125/127/137) | MO en MX fuera de accessStates → needsReview |
| 27 | progressive_7.png | Progressive endosos/AOR | Sí | bor(stateScope,suspendedStates,leadTime,letter); additionalAuthorities(QC); coverages.limits(TI 80k/2k); financing(EFT cancel) | AOR MD suspendido, TX/GA exc |
| 28 | rps_1.png | RPS MGA general | Sí | scope mga_general: crossMarket(LSR dup); businessExperience(newBusiness conditions); accessStates.stateRules(CA AL<10); pricing.minPremiumByContext; financing; operationRadius(unlimited NB) | "Washington DC (WA)" typo → needsReview |
| 29 | rps_2.png | RPS Northland small fleet | Sí | businessExperience(6 años); vehicles(units,pickup age); drivers(age bands,violations); lossHistory.excludedFromRating; commodities | 6 años vs s3 tiers → override estado |
| 30 | rps_3.png | RPS Northland NM/AZ | Sí | scope program/state: businessExperience.tiers(priorCoverage→units); vehicles(age); stateRules(NM,AZ) | override por estado de s2 |
| 31 | rps_4.png | RPS NICO base + TX | Sí | accessStates.states; commodities.hazmatClassesAllowed; drivers(mexican,outOfState); scope program TX: geo(NM garaging), drivers(alerts any, cdlPermit false), crossMarket(BHHC) | dos versiones NICO (s18) → needsReview |
| 32 | rps_5.png | RPS NICO TX new venture | Sí | submission.questionnaire(4 preguntas); others(competitivo TX); drivers(outOfState switch 30d) | — |
| 33 | rps_6.png | RPS IAT/Crum/Navigators TX | Sí | TRES sets/markets; IAT: vehicles(age,inspection), bor(10d), drivers(international exc); Crum: businessExperience+units; Navigators: units(20+), pricing.min | — |
| 34 | rps_7.png | RPS AIG/Westchester/Freberg | Sí | TRES sets; AIG: units(11+), drivers(international 10%); Westchester: commodities(maxHazmatPct 50, tiers); Freberg: commodities(minHazmatPct 25) | % exposición = min/maxHazmatExposurePct |
| 35 | rps_8.png | RPS Canal Test Drive | Sí | scope program: technology(telematics,allowedProviders); businessExperience(2 años); vehicles(1-15,≥2000); geo.mileage_cap(Harris ≤60% TX); financing(no interest) | condado Harris % millaje |
| 36 | rps_9.png | RPS coberturas adicionales (buses/flotas/NTL/pollution) | Sí | scope coverage_line: coverages(NTL limits, POLLUTION states); submission(apps,MSDS); drivers(pollution no MX); businessExperience(buses NB) | — |
| 37 | rps_10.png | RPS BPP + Excess/Umbrella | Sí | scope coverage_line: coverages(BPP,EXCESS); pricing.min(BPP $500); submission(estimates); crossMarket(USLI B++ underlying, Hallmark) | rating subyacente = crossMarket |
| 38 | rps_11.png | RPS USLI GL | Sí | coverages.classCodes.gl; operationTypes.list(excl larga); additionalAuthorities(1-5 binder); businessExperience(newBusiness); lossHistory(noLoss 3y, NoKnownLoss); geo(NY excl) | "Tow operations" exc vs towing≥3 → needsReview |
| 39 | rps_12.png | RPS Lloyd's Atrium GL | Sí | coverages.limits(occ/agg/medical); coverages.classCodes.gl; pricing(additional insured $50); operationTypes(excl); submission(rater,apps) | ≤20 units vs s23 1-25 → needsReview |
| 40 | rps_13.png | RPS segmentación por tamaño | Sí | scope program/overview: vehicles.units tiers (1-4,5-10,1-14 Berkley,5-150 Distressed); businessExperience | sin subtítulo carrier → programs |
| 41 | rps_14.png | RPS new ventures + LSR Truckers GL | Sí | businessExperience.newBusinessConditions; submission; scope coverage_line(LSR Truckers GL) | — |
| 42 | rps_15.png | RPS Canal / Canal Test Drive | Sí | scope carrier+program: vehicles.tiers(0año→2,1año→3); drivers(vios,alerts,OOS); geo(program_only condados TX); operationTypes(Test Drive acc box/intermodal TX) | "Beaumont" ciudad como condado → needsReview |
| 43 | rps_16.png | RPS Northland+Canal Universal | Sí | accessStates.stateRules(grupos A/B tiers); drivers(issScoreMax,alerts); geo(counties TX, mileage_cap LA≤25%); vehicles(age); operationRadius(no local) | grupos estado = stateRules |
| 44 | rps_17.png | RPS Canal Dump/DUEL/Navigators/IAT | Sí | scope program: commodities(quarry exposure exc); operationTypes(QUARRY_EXPOSURE); DUEL units; Navigators pricing.min por LOB; IAT drivers(DUI types) | DUI comercial vs personal = ViolationRule |
| 45 | rps_18.png | RPS NICO/Nirvana/Crum | Sí | TRES sets; NICO: technology(eldRequired,90d), units(1-9), commodities(exc sand), financing(directBillOnly); Nirvana: units(1-9), operationTypes; Crum: stateRules, operationTypes | NICO versión distinta de s4 → needsReview |
| 46 | rps_19.png | RPS Berkley SBS general | Sí | vehicles(annualMileage,age,types); geo(single state garaging, FL<50% local); drivers(age,cdl,violations); accessStates.stateRules(dump states); submission(excelColumns,lossruns 90d) | — |
| 47 | rps_20.png | RPS Berkley SBS excl + 5-10 | Sí | operationTypes.list(excl); commodities(excl); submission(5-10 app, target pricing); businessExperience(non-renewed/cancel/lapse info) | — |
| 48 | rps_21.png | RPS Distressed Auto | Sí | scope program: vehicles.units(5-150); financing(reporting basis); carriers Transverse; commodities.list; drivers(age,cdl); technology(camerasRequired) | 5-150 vs "5 a 14" → needsReview |
| 49 | rps_22.png | RPS Distressed submission + excl | Sí | submission(fleet app, terminals, commodityPercentages, 60m lossruns); commodities.list(excl) | — |
| 50 | rps_23.png | RPS Lloyds Atrium GL pricing | Sí | pricing.rateTable(1-5 $500, +100, +50); coverages.limits; units(1-25); operationTypes(excl) | 1-25 vs s12 ≤20 → needsReview |
| 51 | rps_24.png | RPS P&C Team Support | Sí | scope coverage_line: coverages(EXCESS,GL); submission(acord, estimates, Intellistack); others(LSR Truckers GL) | equipo interno = org type internal_team |
| 52 | rps_25.png | RPS precios por unidad GL | Sí | pricing.rateTable + premiumByState(NJ) + fees + triaPct + confidentiality internal_only | fila "21" duplicada (→22) → needsReview |
| 53 | rps_26.png | RPS catálogo AIG/BerkleyEnv/BerkleyPrime/Century | Sí | markets por carrier×LOB: coverages.offered; accessStates.states; vehicles.units(15-75) | catálogo = markets |
| 54 | rps_27.png | RPS catálogo BerkleySBS/Canal/Crum | Sí | markets; Canal accessStates.stateRules(CA 1-10 only); coverages(LOB) | acceso condicional por estado |
| 55 | rps_28.png | RPS catálogo DUEL/Arch/IAT/Intact | Sí | markets; DUEL units fleet/nonfleet; IAT accessStates(AK,DC); coverages(LOB) | — |
| 56 | rps_29.png | RPS catálogo Kinsale/Lloyd's Decus | Sí | markets; Decus coverages(EXCESS_CARGO, INTERNATIONAL drivers) | international drivers = LOB |
| 57 | rps_30.png | RPS catálogo NI Fleet/Navigators/Nirvana | Sí | markets; NI units(10+); Navigators pricing.min thresholds; accessStates | — |
| 58 | rps_31.png | RPS catálogo Northland Fleet/Small/Transverse/Travelers | Sí | markets+programs; Northland Small states(AZ,CO,IA,NM,TX,WI); Transverse units(5-150 reporting) | programas fleet vs small |
| 59 | rps_32.png | RPS catálogo LSR Exclusive/Upland | Sí | markets; LSR Exclusive coverages(Truckers GL,PD,NTL); Upland(EXCESS AL) | — |
| 60 | rps_33.png | RPS Property (referral) | Sí | referrals(Parker Cumbo phone/email); others(property niches) | no es mercado trucking → referrals |

**Conclusión:** 60/60 imágenes representables. Ningún guideline queda fuera: lo estructurado va a campos tipados/indexables; lo condicional a tiers/stateRules/geo; lo abierto y lo dudoso a `notes`/`raw` con `needsReview`. Las contradicciones y typos se conservan como fuente y se marcan pendientes de confirmación (no se asumen).