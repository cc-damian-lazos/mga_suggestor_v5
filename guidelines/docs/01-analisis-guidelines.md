# Fase 1 — Análisis de los guidelines reales (60 slides)

Fuente: screenshots en la raíz del repo, enumerados por compañía/MGA.
Fecha de captura impresa en todos los slides: `01/12/2025` (formato ambiguo DD/MM vs MM/DD → **pendiente de confirmación**). Código de plantilla `GMI-G-01`, versión `02`, repetido en TODAS las compañías (es un artefacto de la plantilla de la agencia, no un identificador de carrier). Agencia: **FINO** (aparece en logos, apps y textos).

Leyenda de disposición usada en todo el análisis:
- **ACC** = aceptado / ofrecido
- **EXC** = excluido / no aceptado / declinado
- **CBC** = case-by-case / submit / refer / aprobación de UW / "considerar"
- **N/A** = no aplica / no mencionado

---

## 1. A-ONE RRG (carrier directo — Risk Retention Group)

Slides: `a-one_1.png`, `a-one_2.png`. Rating: no impreso (RRG). Logo "A ONE Commercial Insurance RRG Inc.".

### Categorías y valores observados
- **accessStates**: lista explícita ACC: AZ, AL, CA, GA, IL, IN, PA, NV, NJ, TN, TX, VA, OH.
- **coverages**: AL, GL, UM/UIM, PIP, CPUC Filing. Límite AL en NJ = $1.5MM; **EXC** AL con límite $500,000. Non-owned Auto y Hired Auto ACC (requieren nº total de empleados y costo anual de contratación).
- **businessExperience**: "Preferiblemente 3 años" (preferencia, no mínimo duro). New Business **ACC**. Para nuevos negocios: owner con 5 años de experiencia en administración o conducción de trucking (no necesariamente en USA), probada con MVR antiguo, CDL antigua, W-2, tax return o violación en CDL antigua; **EXC** carta de experiencia como prueba. Cuentas 0–1 años: owner debe tener 3 años con CDL. Más de 4 unidades en nuevos negocios = **EXC**.
- **drivers**:
  - Internacionales / mexicanos: **EXC**.
  - CDL fuera del estado base: **ACC** pero **no el Owner**.
  - Experiencia mínima de driver: 3 años (verificar).
  - Owner excluido con CDL: **EXC**.
  - Edad mín 25 / máx 65.
  - Violaciones menores máx 4 en últimos 36 meses; accidentes máx 3 en 36 meses; violaciones mayores máx 0 en últimos 5 años.
  - Cuentas con múltiples strikes (Limit Losses, MVR Issues, CAB alerts): **CBC** ("no siempre").
  - Drivers con licencia NY en estado NJ: **ACC**.
  - Cada vehículo debe tener su driver (units ≤ drivers).
  - Endoso de 2 drivers en pólizas de 1 unidad ACC; si se agrega otro vehículo puede haber sobrecargo.
- **vehicles**: año máx de unidades 20 años (pero slide 2 dice "unidades mayores a 15 años … entran bajo consideración del UW" → **CBC** y contradicción, ver §Casos). Tipos ACC: Trucks/Tractors, Box Trucks con GVW ≥ 19,000 lbs; Heavy/Extra Heavy Trucks, Truck Tractors, Trailers; hasta GVW 33,000; Vans si pesan > 26,000 lbs; Boxtrucks con DL. **EXC**: Pickup trucks, Tow Trucks, Triple tractor-trailer, Mobile Homes.
- **commodities**: ACC cajas, motores, cereal; auto haulers si no son pickups; US Mail (liability); household goods movers. **EXC**: grain/feed/hay (contradice "cereal", ver §Casos), Hazardous Materials (radioactivos, gases volátiles a presión, químicos), Sand & Gravel / Local Dump Trucks / Public Transportation / Broker Authorities / MIXERS, basura (garbage/refuse), Milk Tanks, pasajeros, towing, Driveaway Business.
- **operationTypes**: ACC For-Hire y Private Carrier; Local, Intermediate, Long Haul. **EXC** pasajeros, towing, driveaway, public transportation, broker authorities.
- **operationRadius**: no mencionado explícitamente (N/A).
- **lossHistory**: loss ratio > 50% = **CBC** ("no siempre"). Open claims afecta precio.
- **bor**: **ACC** BOR con acord form firmado por el asegurado; 48 h para entregar quote de renovación. Nuevas submissions no necesitan BOR. Cuentas activas: acord form; si en 48 h no se consigue contra-BOR, la póliza va al otro agente pero la comisión sigue siendo de la agencia.
- **additionalAuthorities**: no mencionado (N/A).
- **pricing**: Min rates (sin fees/taxes) para nuevos negocios y open claims: $16K–$20K. FA (financiamiento) con 20% down payment; sin opciones propias de financiamiento; DP por adelantado.
- **service**: tiempo de respuesta 1 semana. IFTA requerido. UIIA ACC.
- **others / endorsements**: activar endoso requiere revisar y firmar invoice; reinstalación tras cancelación por no pago: 1ª gratis, 2ª+ $50; cada Additional Insured $100; **EXC** blanket insured; conviction date del MVR define antigüedad de violaciones.
- **submission**: docs en FAQ; Aplicación A-One; Supplemental para Household goods movers; Acord 125 y 126 para GL.

### Casos especiales A-One
1. Contradicción commodity: "cereal" ACC vs "No grain/feed/hay" EXC. Posible distinción cereal humano vs feed/hay animal → **pendiente**.
2. Edad de unidad: 20 años (slide 1) vs >15 años bajo UW (slide 2) → modelar 15 como umbral CBC y 20 como tope, **pendiente**.
3. "Más de 4 unidades para nuevos negocios" aparece truncado en la lista *Aceptable* (slide 2) y completo como *Inaceptable* (slides 1 y 2) → se toma EXC; el bullet truncado se conserva como raw ambiguo.

---

## 2. Empire Underwriters (MGA — "MGA · Wholesale · Excess & Surplus", Empire General Insurance Agency, LLC)

Slides: `empire_underwritters_1.png` (MTC/GL/Garage), `empire_underwritters_2.png` (WC). **Dos grupos de carriers distintos, uno por slide/línea.**

### Slide 1 — carriers: United Specialty (A), Century Insurance (B++), Westchester Fire (A++), W.R Berkley (A), Kinsale (A-)
- **accessStates**: TX, FL, CA, AZ, NV, CO, NC, AL.
- **coverages**: MTC, GL, Garage-Dealers/Auto Repairs, Garage Liability, Dealers Open Lot, Garage Keepers Legal Liability.
- **businessExperience**: <3 años → Cargo máx $100k y premium mín $2,500. MTC con ≥3 años + historial limpio → premium mín $1,250 y cobertura máx $250,000. (Tier por años → límite/premium.)
- **drivers**: drivers con varias violaciones = **EXC**. MVRs requeridos por UW; MVRs de todos los drivers para binder.
- **commodities/operationTypes**: **EXC** Auto Haulers en ningún estado; **EXC** NTL y Bob Tail.
- **lossHistory**: Loss Runs para coberturas requeridas si hubo experiencia previa.
- **bor**: no mencionado (N/A).
- **additionalAuthorities**: no mencionado.
- **pricing/financing**: opciones propias de financiamiento; se puede usar First Insurance Funding; DP por adelantado; copia firmada del finance agreement para binder.
- **service**: horario 10:00 AM–7:00 PM; respuesta 24–48 h.
- **submission**: aplicaciones firmadas; MVRs; **Diligent Effort for TX firmado solo si es con United Specialty** (requisito por-carrier); aplicación para solicitud de filings del cargo; Acord 125/126 para GL.

### Slide 2 — carriers: State National (A), AIG (B), Falls Lake (A-), Clearspring (A-), United Wisconsin (A)
- **accessStates**: mismos TX, FL, CA, AZ, NV, CO, NC, AL.
- **coverages**: WC (Workers Comp).
- **businessExperience**: CA mín 2 años; nuevos negocios ACC en el resto. Reglas por estado:
  - AZ: 1ª vez con WC → premium mín 25K; con 1 año previo de cobertura → mín 10K.
  - NV / CO / FL: New Ventures ACC, enviar Acord 130.
  - NC (escrito "North Carolina (CA)" → typo): enviar Acord 130.
- **pricing**: premium mín 10K; payroll mín $55K–$75K.
- **operationTypes**: Local, Intermediate, Long Haul ACC; WC también para trabajos no truckeros.
- **lossHistory**: 3 años de pérdidas.
- **financing**: **EXC** financiamientos.
- **submission**: Acord 130; Supplemental para trucking; NAIC/SIC trucking 484110/484121; **Workers Class codes** (7219 trucking, 7228 towing/cement, 7231 amazon/package/parcel, 7332 medical, 8293 moving/furniture, 8232 sand&gravel, 9403 refuse, 7219 livestock, 8350 gas&oil).
- **service**: rater online WC (coverageloop).

### Casos especiales Empire
1. **MGA con guidelines por-carrier reales**: el "Diligent Effort for TX" aplica solo a United Specialty → override por carrier dentro de la MGA.
2. **WC con reglas por estado** (AZ/NV/CO/FL/NC/CA) y por historial (1ª vez vs 1 año previo) → tiers estado × experiencia.
3. Typo "North Carolina (CA)" → conservar raw, normalizar NC.
4. Class codes WC = catálogo de códigos de clase (no commodities) → categoría propia `classCodes`.

---

## 3. Progressive (carrier directo, AM Best A+ Superior, Agency Code 24673)

Slides: `progressive_1..7.png`.

- **accessStates**: 34 estados: TX, FL, AZ, NM, NV, CO, GA, NC, OK, IL, AR, DE, ID, ME, MN, MS, MT, ND, NE, NH, RI, SC, TN, UT, VA, WV, WY, VT, AL, NJ, KS, MD, PA, KY.
- **coverages**: AL, APD, MTC, NTL, TI, GL. Trailer Interchange endoso: límite máx $80,000, deducible $2,000. **EXC** filing federal de cargo (BMC-34); **EXC** Monoline Trailer Interchange; **EXC** MTC para Household Movers (aunque el sistema lo permita, no cubre y se remueve); GL **EXC** para negocios que hacen instalaciones; Personal Auto requiere Liability obligatoria.
- **businessExperience**: Flotas (≥10 unidades) requieren mín 3 años. Nuevos negocios con filings federales y radio <500 millas = **EXC** (el sistema no continúa).
- **vehicles/unidades**: portal máx 9 power units + 31 trailers; flotas hasta 20 unidades + 20 trailers (40 total); unidades completas hasta 40. **EXC** flotas >20 unidades. Nº de unidades no puede ser mayor al nº de drivers. Agregar >3 unidades en 6 meses = alerta/cancelación. **EXC** "camaleones" (compartir unidades entre negocios).
- **operationRadius**: flotas pueden millas ilimitadas. Nuevos negocios con filing federal: radio ≥500 millas. Expediter: opera fuera de rango de 100 millas. Garaging: prueba si parqueo >15 millas de la dirección de mailing.
- **drivers**: **EXC** ingresar/remover drivers con mal historial. Formas de exclusión por estado (CA/FL/TX). Licencia mexicana **ACC** en AL, AR, CO, FL, GA, IL, MN, MO, NC, PA, SC, TN; en TX se permite agregarla pero **no cubre en claim** (→ disposition especial "acc_no_coverage"). MO aparece aquí pero no en accessStates → **pendiente**.
- **operationTypes**: **EXC** any auto en trucker operation (solo business auto); **EXC** buses; **EXC** private property cargando vehículos; grúas se clasifican como Towing (no Car Hauler); auto haulers fuera del estado requieren mín $1M liability (FMCSA). Expediter = vehículos >16,000 lbs GVW excluyendo tractores, entrega bienes no autos, fuera de 100 millas; si no hay límite de tiempo o es tractor → Other Trucking For Hire. Non-Trucking Liability: solo uso personal; solo tractors, straight trucks, vans, pickups con fifth-wheel (hotshotters), refrigerated/flatbed/dump/stake >16,000 lbs GVW.
- **lossHistory**: pólizas con prefijo CP = historial amplio de claims → Loss Runs a CAIP (tel/fax). FL personal: **EXC** ≥3 claims PIP en 60 meses.
- **bor/AOR**: AOR requiere llamar a Progressive (no FAO); **EXC** AOR en TX y GA; Maryland AOR suspendido (solo contra-AOR dentro de 15 días); proceso vía QC/Dotribe; firmas digitales con condiciones (email = certificado hellosign, guión leído, título del firmante); solo el titular firma; AOR mid-term sin comisión/portal; cambio de agente toma 15 días.
- **additionalAuthorities**: no in-house para AOR/endorsos (QC los activa); asesores/líderes no autorizados a activar AOR ni Endorsos.
- **crossMarketRules**: **EXC** recotizar clientes ya con Progressive (otro agente o nosotros) o cancelados por UW; **EXC** riesgos que necesiten UIIA; **EXC** Safer "OUT OF SERVICE"; USDOT debe hacer Match (si no elegible → no vendible).
- **pricing/discounts**: EFT 2–5% AL / 5–7% PhysDam; ELD+data 3–18% (marcas motive/Geotab/Omnitracs 5–20%); motive dashcam +10–30%; pago full 17% (1 año) / 13% (6 meses); Snapshot ProView 5–18%; imagen embebida en inglés: Paid-in-full 15%, EFT 5%, multi-product por programa (FHT 5/5, FHS 5/5 logging/dirt/sand/gravel, Tow 2/3, Business Auto 4/5, Contractors 4/5), Smart Haul ≥5% (promedio $1,290/año), prior-policy ≥1 año. **Contradicción ES vs EN** → pendiente. Late fee $20. Descuento SSN eliminado.
- **financing/payment**: **EXC** American Express (DP y mensualidades); EIN/FEIN/TIN requerido para binder de corporaciones; responsable financiero = mismo asegurado.
- **technology**: ELD/Smart Haul, Snapshot, dashcam; USDOT se actualiza el 3er jueves de cada mes (elegibilidad cambia).
- **service**: COI sin Blanket/AI → llamar 877-776-2436; Blanket Waiver/AI solo TX y OK; cartas "Reconocimiento de conductores inglés/español" obligatorias; loss run request letter firmada.
- **others**: prueba de garaging; sunbiz FL para representante; lease agreements/bills of sale para endosos de vehículos; Rental Reimbursement y Downtime Rental por endoso en PhD; Heavy Truck Roadside Assistance en AL, AR, CO, CT, GA, MD, NC, NJ, OH, OK, OR, PA, TN, TX.
- **Nota importante NM**: límite AL por tipo de entidad (Individual/Sole Proprietorship; corporaciones sin restricción) × nº unidades: 1-2→$2M CSL; 3-4→$1M; 5→$750K; 6-8→$500K o 250/500/100; 9-13→$300K o 100/300/50; 14+→$100K o 50/100/25. → **tabla límite por estado × entidad × rango de unidades**.

### Casos especiales Progressive
1. Tabla de límites NM (estado × entidad × fleet-size) → `limitTiers`.
2. Licencia mexicana "ACC pero sin cobertura en claim" (TX) → disposition `accepted_without_coverage`.
3. MO en lista de licencia mexicana pero no en accessStates → pendiente.
4. Descuentos ES vs imagen EN inconsistentes → pendiente, conservar ambos raw.
5. AOR suspendido en MD / excluido TX, GA → bor con scope por estado y estado temporal "suspended".
6. Reglas de sistema (USDOT match, CP prefix, OUT OF SERVICE) = filtros deterministas externos → `crossMarketRules`/`systemChecks`.

---

## 4. AmWINS Group, Inc (MGA)

Slides 1–2 = **Generalidades de la MGA** (guidelines propios invariables). Slides 3–14 = carriers. Slides 15–16 = **Coberturas Adicionales** (a nivel MGA, con sus propios markets).

### 4.0 MGA general (slides 1–2)
- Mercados para Waste Haulers: Great Divide Ins Co y Nautilus Ins Co, todos los estados **excepto** DC, HI, MD, VA, NJ.
- Minimum premium $15K; AL (incl. pollution), APD, GL, Umbrella; monoline Pollution ACC (app específica).
- Loss runs por correo; planes de pago según mercado; DP por adelantado en la mayoría.
- FL / cerca de Miami: **EXC** Dump Truck (Sand&Gravel) o local haul.
- General Freight ACC. FL y LA requieren operaciones interestatales y **NO alertas CAB**. TX requiere no alertas CAB.
- Solo mercado para Household Goods **Intrastate**.
- Competitividad: **no competitivos** TX, CA, FL; **muy competitivos** ND, SD, NE, KS, MO, IL, IN, OH, MI, WI, MN, IA.
- AmWINS **no es mercado** para NJ, NY, MA; **EXC** NTL en CA, NY, IL, NJ, MA; en otros estados sí pero **no Bobtail**.
- LA: millas ilimitadas, **EXC** intrastate.
- **EXC** Pick Ups en Michigan.
- MTC para auto hauler con **Great American**; Form H con Great American en MTC.
- **NICO** ya no ofrece buses; NICO único carrier que acepta **Cargo Vans**; NICO puede considerar 1 driver con licencia internacional si no es Owner y hay ~4–5 drivers total; **no enviar a NICO** si Owner tiene licencia internacional.
- TX y FL: demostrar 7 años de experiencia de drivers (esp. owner) para ampliar mercados.
- Límite mín AL 300,000 (depende de filing y estado).
- >2 unidades: supplemental completo, lista vehículos/drivers con DOH y experiencia, apps FINO/Additional Drivers/Vehicles, formato CANAL, App New Ventures, App Monoline PD&MTC; recuento histórico 3 años de unidades/km/ingresos + proyecciones.
- WC: Acord 130, 5 años loss runs, experience mod worksheet.

### 4.1 Northland (GEICO Texas Mutual) (A++) — slide 3
- Estados: AR, AZ, CO, IA, ID, IL, IN, KS, KY, MI, MN, MT, NC, ND, NE, NM, NV, OH, OK, OR, PA, SC, SD, TN, TX, UT, VA, WA, WI, WV, WY, GA, FL. **Fleets 11+** con lista de estados distinta (añade CT, DE, ME, MD, MO, MS, NH, RI, VT) → llamar para requisitos.
- Coberturas: AL, APD, MTC, GL, Primary Non-Contributory, WC. **EXC** monoline.
- Experiencia: 3 años sin lapso (pref 6+ en TX, FL, GA); OK desde 2 años. FL/GA **EXC** nuevos negocios; requieren 6 años + owner ≥35 años + MVR sin pérdidas/violaciones + **EXC** ganado/hazmat/casas móviles.
- Vehículos: 3 años de negocio → unidades/trailers ≤8 años; 6 años → sin restricción. **EXC** hotshots y Debris.
- Unidades: 1–10 activación in-house.
- Dump: 3 años (6+ TX) en OK, NM, AR sin pérdidas ni lapso 36 meses; drivers ≥25 años, licencia clase B ACC.
- Pago: 25% DP + 9 installments sin interés.
- Accidentes/suspensiones **EXC**; MVR limpio últimos 3 años. Livestock ACC sin claims 3 años en TX.

### 4.2 IAT Specialty (Occidental/Wilshire) (A-) — slide 4
- Estados: AR, IL, NC, NE, OK, SC, TN, TX, VA, PA, LA, MI, NM, IA, IN, MO, OH, WI, AZ, GA, MN, MT, ND, OR, SD, WA (PA repetido en slide).
- Coberturas: AL, APD, MTC, NTL.
- **EXC** nuevos negocios (mín 3 años; 2 años CBC si muy limpio). Cualquier nº unidades.
- **EXC** dump (solo Belly Dumps ≥5 años CBC); **EXC** straight/dually/hotshots/business auto → solo tractor/trailer; **EXC** transporte público; **EXC** Oilfield.
- Non-Trucking/APD en paquete ACC (new venture CBC si driver 3 años exp).
- Unidades ≤17 años. Team Driving ACC con ≥2 años.
- BOR: carta 10 días hábiles antes, letterhead del asegurado, firmante autorizado, nombrar agencia y MGA, dirigida a IAT Insurance Group, submission completa; **EXC** mid-term.
- In-house binding authority. Fleet 11+ contactar. LA: tractor/trailer + >3 años + loss runs verificables.

### 4.3 Canal (A-) — slides 5–7
- Estados: todos **excepto** "Arkansas (AK)" [typo AK/AR], FL, HI, LA, MA, NV, NY, NJ.
- Coberturas: AL, APD, MTC, Primary Non-Contributory.
- New ventures ACC: >500 millas; ≥2 años pueden intrastate; Owner debe ser driver (no auto haulers/dumping). New Venture intermodal en AL, GA, NC, SC, VA, WA: UIIA, power unit ≥1997, radio 0–300. Solo Tractor Trailer para new venture. Hotshot medianos/grandes ACC con 2 años de seguro propio. Programa **Test Drive** (1er/2do año, mileage-based Liability, DP direct bill). NTL+PD paquete (new venture ok). New venture: registro/bill of sale. Arena/grava/piedras ≥2 años, **EXC** landfill/canteras/scrap-metal/carbón. **EXC** Public Auto. Long/Local/Intermediate ACC. Dump ACC con 2 años + seguro propio, unidades ≤17 años. **EXC** Mexican Drivers. **EXC** mid-term. BOR carta 5 días hábiles, letterhead, coberturas y nº póliza, firmante autorizado, agencia+MGA, dirigida a Canal Insurance Co., submission completa; contra-BOR bloquea reenvío. **EXC** Oilfield. Arena/grava, ready mix, frac sand, heno, troncos, madera para pulpa ACC. Oversize/overweight con escolta ACC. Desguace/remolque/reposición ACC. Mobile homes WI CBC con ≥2 años.
- **Clientes de 1 año** (slide 6): owner=driver principal; unidades ≥2001; owner y cada driver 2 años CDL; owner sin accidentes/major; owner ≤1 minor; ≤2 unidades; units=drivers; Long Haul; IFTAS; USDOT; PD unidad ≥2001; **EXC** hotshots/pickups/auto hauler; 2 alertas declinan; new venture (0–2) todos con licencia del estado base (no "en proceso"); owner excluido → driver = espos@ + Passenger Policy ≥$100K.
- **2 años** (slide 6): nada de lo anterior aplica; unidades ≥2001; auto haulers solo ≥2 años con preguntas (classic/racing? on-hook/repossession? max value? drivers ≥1 año hauling autos? cuántos autos a la vez?); >2 años drivers fuera del estado base CBC con explicación (por qué se contrata, dónde se parquea).
- **Riesgos prohibidos** (slide 6): auto transporters new/used/junk; escombros y basura; HotShot (incl. pickups); materiales peligrosos; enseres domésticos y casas móviles; ganado; Box Truck.
- **Dumps** (slide 7): New Ventures ACC owner=driver y >500 millas (no DSG); arena/grava/piedras **NO** new ventures; ≤2 unidades; sin pérdidas; APD no para unidades <2001; unidad ≥2001; 2 alertas declinan; Unsafe driving alert EXC; loss ratio ≤33%; ≤2 minor, 0 major; Loss Runs 4 años sin excepción; BOR 7 días + carta membretada; **máx 300 millas** (contradice >500, ver §Casos); no garbage/landfill/canteras/scrap/carbón.
- **Pickups** (slide 7): ≥3 años; Dually con 4 llantas atrás + Fifth Wheel Hitch (no Bumper Pull); ≥2010 y ≥1 tonelada; CDL ≥2 años comercial; uso personal → declina; parqueo en residencia → declina; pasajero → Passenger Policy; **EXC** pickups en Oilfield; **EXC** new ventures hauling mobile homes.

### 4.4 NICO (A++) — slides 8–9
- Estados slide 8: todos donde hay licencia **excepto** MI, NY, MA, NJ, WA. Slide 9: excepto LA, MI, NY, MA, NJ (**WA vs LA inconsistente** → pendiente).
- Coberturas: AL, APD, MTC, Drive Away.
- ACC garbage haulers; arena/grava Houston ~16K/unidad; driver licencia otro estado → indicación sí, quote formal requiere licencia TX + vehículos registrados TX (o compromiso escrito de cambio en 30 días); drivers <2 años exp CBC sobrecargo alto; mexicanos CBC sobrecargo alto ≤50% de drivers; licencia fuera del estado base CBC con cambio 30 días; grúas: tipo (Flatbed/Roll back/Hook&Chain/Tilt-bed) y % repos; BOR carta firmada membretada; FA 15% DP; owner listado como driver en 1er/2do año; cualquier tamaño incl. public auto; **EXC** owners sin experiencia y <21 años; **EXC** Household Movers con filings federales; **EXC** blanket additional insurance; estimados arena/grava new venture $20K tractor / con experiencia $11–12K ($500K liability); owner excluido solo si sin CDL o deshabilitado; drivers hasta 79 años CBC costoso; app Fino + mín 3 años Loss Runs; arena/grava empieza en 20K; **si NICO es única opción y hay quote formal de BHHC (Berkshire) o ya asegurado con ellos → NICO no cotiza**; competitivos pickups/arena/grava, new ventures para estos con licencia estado base en ≤30 días; FL, IL ACC; RVs y Travel Trailers ACC (solo NICO); respuesta 3–5 días.
- Slide 9: **EXC** Landfill Exposure; **EXC** negocios con Redwood Fire. ACC auto haulers, mixers, garbage, recycle metal, diesel, UBER/Lyft/DoorDash/Uber Eats, New Ventures (todas las clases), dumping de todo tipo, mobile homes WI new ventures 1–2 años, pollution, Primary & Non-Contributory con exposición residencial (explicación + sobrecargo). Auto hauler/Towing: On Hook ACC para towing; fotos de unidad; confirmar remolque de averiados vs transporte new/used a concesionarios; Tow Truck supp.

### 4.5 Parkwood RRG (Non-Rated) + Palomar Specialty (A) — slide 10 (dos markets en un slide)
- **Parkwood**: estados AL, AR, AZ, CA, CO, GA, IL, MS, NC, NM, NV, OK, TX, VA, IA, IN, KS, KY, LA, MO, OH, OR, WA, UT, WV. Cobertura AL. ACC Long Haul/Owner Operators/For Hire; New Ventures 0–36 meses; ≤5 power units; drivers ≥2 años completos Class A CDL; edad 23–65 (66–70 submit); Reefer/Dry Van/Flatbed; power unit ≤15 años (16–20 refer). **EXC** auto haulers new/used/scrap, hotshot (incl pickups), household/mobile home, livestock, construction debris/trash, sand/gravel/ready mix/frac sand/hay/logs/pulpwood, hazmat, oversize/overweight con escolta, wreckers/towing/repossession.
- **Palomar**: estados AL, AR, AZ, CA, CO, CT, DE, FL, GA, IL, IN, KS, LA, MD, MN, MO, MS, NC, NM, NV, OH, OK, OR, PA, RI, SC, TN, TX, UT, VA. Coberturas APD y MTC. New Ventures ACC si drivers con experiencia; Tractors/Box Trucks/Hotshots; máx límite $250k; min prem $750 con diminishing deductible $1000; solo 1–10 unidades (non-fleet); carga amazon (residencial y comercial) ACC.

### 4.6 Spinnaker (A-) Rated/Non-Standard/Non-Admitted — slide 11
- Estados TX, CA. **Cuestionario de submission** (FAQ): motivo de cotización/NOC; otras ofertas/mercados no declinados; expiring y target premium; owner registrado; histórico de unidades 5 años; unidades propias vs owner/operators arrendados; uso de autoridad para broker/freight forwarder/3rd party; planes de agregar unidades/drivers o sub-haulers; documentación de unidades inspeccionadas no listadas; team driving/slip-seat/dobles turnos; dash cams/telematics (**requeridas forward-facing**); ELDs; double/triple trailer.

### 4.7 Canopius (Non-Admitted) + National Indemnity (A++) — slide 12
- **Canopius**: estados AL, AR, AZ, CA, CO, DE, FL, GA, ID, ME, MN, MS, MT, NC, ND, NE, NH, NM, NV, OK, RI, SC, TN, TX, UT, VA, WV, WY. Coberturas APD, GL, NTL, MTC. Monoline APD y MTC ACC; GL todos menos IL; rates competitivos >1 año; **EXC** Auto Hauler/Household Movers; máx $250k; power unit ≥2000; NTL todos menos MI, MO, MT, NY, WV; NTL y GL deben cotizarse con APD o MTC.
- **National Indemnity**: todos excepto FL, HI, LA, MI, NY, MA, NJ. AL, APD, MTC. Desde 1 unidad; new ventures ACC excepto TX (>6 años + 3 años cobertura continua sin lapso); Dump ACC; drivers ≥2 años CDL; más costoso; **EXC** "Any Auto"; **EXC** internacionales; >11 unidades ACC; public auto (guarderías, limusinas, lanzaderas, Uber/Lyft/DoorDash/Uber Eats); cualquier tamaño; Dumping >3 años (6+ TX) sin pérdidas/lapsos 36 meses, drivers ≥25; planes de pago.

### 4.8 Nirvana (A-) Non-admitted + Berkley Prime Small Business (A+) — slide 13
- **Nirvana**: estados AZ, GA, PA, TX, IL, IN, MI, MO, OH. AL, APD, MTC. "Solo flotas 11+" **y** "aceptan cualquier cantidad" (contradicción → pendiente); 2 años experiencia; Telematic+ELD obligatorio; local/long haul dry van/flatbed/reefer/non-hazmat tankers; **EXC** auto haulers/dump/logging/livestock/waste/visitar áreas residenciales; drivers 2 años CDL; descuento hasta 20% por acceso a ELD; Pickups/Cargo Vans/Box Trucks ACC con licencia no comercial; construction/general/artisan contractors, wholesalers, distributors, manufacturers, service fleets ACC; **EXC** for-hire transportation, last mile, NEMT, public auto, towing, logging. **Lista de ELDs aceptables** (Verizon Connect, Geotab, Samsara, Motive, … Zonar).
- **Berkley Prime**: estados AZ, AR, CO, GA, IA, IL, IN, KS, KY, ME, MI, MN, MO, MS, NV, NE, OH, OK, SC, TN, UT, WI, TX, OR, NC, NH, FL, LA. AL, APD, MTC. 1–14 unidades; **EXC** midterm moves; **EXC** lapsos (GAP) aunque sea 1 día; **EXC** Dump; Hazmat requiere $5M CSL; **EXC** Hotshots/Auto Haulers/combustible o propano; unidades ≤25 años y ≤125,000 millas/año; **EXC** Unsafe driver alerts/HOS; <2 alertas; >3 años con seguro sin lapsos, **EXC** new ventures; DOT# y MC#; Direct Bill; FL/LA interestatal + NO CAB ALERTS; TX NO CAB ALERTS; 4 trimestres IFTAS; binder ≥48 h antes de efectividad.

### 4.9 Crum & Forster (A) — slide 14
- Estados IA, MO, AR, AZ, TX, AL, OH, MI, IL, TN, NC, GA. AL, APD, MTC. 1–14 unidades; ≥3 años con seguro previo.

### 4.10 Coberturas Adicionales (MGA) — slides 15–16
- **Excess (AL/GL)**: Acord 125/131; info en Accords (effective dates, USDOT#, descripción operaciones, años); Umbrella Supplement Truckers; dec page/quote/binder subyacente; loss runs 5 años currently valued; descripción pérdidas >$25,000; <5 años indicar tiempo total; loss runs Excess 5 años (o indicar sin Excess previo); lista equipos Excel (Año, Marca, Class Code, VIN, Radius, Valor, Garaging ZIP, Owned/Owner Operator); lista drivers Excel (Nombre, DOB, licencia#, estado licencia, contratación, años CDL); MVRs; info estratégica (oportunidad, requisito contractual, Excess actual, renovación, target pricing, mercados contactados). **EXC** cobertura sobre RRG. Todos Non-Admitted; $1M ≈ $6,500; **no hay mercado Umbrella**; Excess misma expiración que subyacente.
- **Workers Comp**: trucking supplemental; Acord 130; 3Y loss runs (**EXC** new ventures); E-Mod worksheet; **mín 5 drivers** (no hay mercado <5); técnicos/administrativos deben ser W2 drivers.
- **Cannabis Transportation**: guidelines completos (link).
- **Pollution**: carrier ACE Westchester; app Environmental Energy.
- **Occupational Accident**: mín 6 drivers; **EXC** CA.
- **GL para instalaciones**: markets IFG/Burlington; códigos CG 2033, CG 2404, CG 2037 (submit), CG 2001, CG 2010 (otros → UW); **EXC** instalaciones/furniture para bebés/infantes; exclusiones (Water Damage, Furniture Building, Instalaciones) → UW; Acord 125/126; loss runs GL 3–5 años; Supplemental App.

### Casos especiales AmWINS
1. MGA general con **restricciones por carrier nombrado** (NICO cargo vans/internacional/buses; Great American auto hauler MTC/Form H) → reglas MGA que referencian carriers.
2. Dos markets en un mismo slide (Parkwood/Palomar, Canopius/National Indemnity, Nirvana/Berkley) → un slide ≠ un documento.
3. Canal: tiers por años (1 año / 2 años / dumps / pickups) con reglas que se "apagan" al cumplir 2 años → `conditionalTiers`.
4. Canal contradicciones: hotshot ACC (s5) vs prohibido (s6); pickups prohibidos (s6) vs dually ACC ≥3 años (s7); radio dumps >500 vs ≤300 (s7); "Arkansas (AK)".
5. NICO estados excluidos WA (s8) vs LA (s9).
6. Nirvana "solo 11+" vs "cualquier cantidad".
7. Cuestionario Spinnaker = `submission.questionnaire`.
8. Lista de ELDs aceptables = `technology.allowedEldProviders`.
9. Excess sobre RRG excluido y rating subyacente B++ (ver RPS) = `crossMarketRules`.

---

## 5. Risk Placement Services (RPS) / Litchfield Special Risks (LSR) — MGA (misma entidad)

Slide 1 = generalidades MGA. Slides 2–8, 11–24 = carriers/programas. 9–10 = coberturas adicionales. 25 = tabla de precios GL. 26–32 = catálogo Transportation Markets (Market×LOB×States). 33 = Property (referral).

### 5.0 MGA general (slide 1)
- Hazmat Haulers: **sin mercado en CA**; forms New venture Questionnaire Hazmat + Full Application for Hazmat Risks.
- Flotas (hasta 10): Fleet Application + Fleet Checklist; pedidos 5–10 unidades ≥5 días anticipación.
- **No usar esta MGA si se envía LSR (son lo mismo)** → crossMarket/duplicate.
- FA 15% DP; opciones de financiamiento; DP por adelantado.
- **CA: sin AL para <10 unidades**, pero APD y MTC monoline sí.
- Charter bus min premium $60–80K/unidad (confirmar cliente antes de someter); Dump New Ventures $35–40K (confirmar).
- New ventures solo con **Canal**; **no disponible** en LA, MS, NV, NJ, NY, IL, "Washington DC (WA)" [typo DC/WA].
- **EXC** new ventures para hotshots, dumps, auto hauling, heavy equipment, hazmat, livestock, home haulers.
- New ventures solo millas ilimitadas; considera new venture <2 años; owner=driver principal; **EXC** Owner/Operators para new ventures; new venture acepta 2 minor + 1 major + 1 accidente con culpa.
- IFTAS requerido para todo tipo de cuenta; 4 años Loss Runs si aplica; Supplemental APP al cotizar.
- NTL en algunos estados según riesgo (preguntar antes); **EXC** Bobtail; Acord 125/131 para NTL y GL.
- Nuevos negocios: Work History Form; no muy competitivos, evitar new ventures.
- Hired Physical Damage ACC pero junto con AL.

### 5.1 Northland (Geico Texas County Mutual) (A++) — slides 2–3
- Slide 2 estados AZ, NM, TX, CO, IA, WI; AL, APD, MTC. "≥6 años, menos de 6 no aplican" (pero slide 3 da tiers NM/AZ → override por estado).
- 1–10 unidades (no fleet); driver sin violaciones (verificar); negocio sin claims/accidentes; DUMPS sin pérdidas 3 años (ni claims "cerrados sin pago"); pickups/hotshots millas ilimitadas + MC authority; hotshots ahora CDL; pickups unidades ≤6 años, Long Haul, DOT y MC activo; **EXC** garbage/refuse/waste/sludge, frac sand/fresh water/brine/fracking/well drilling, household movers/debris removal, hired/non-owned auto, logs; IFTAS para Long Haul; sin restricción edad unidades (salvo pickups); Gap en paquete con PHD; US Mail ACC; escuelas de conducción CBC.
- DUMP: ≥3 años; sin pérdidas/claims; driver ≥25.
- Drivers: mín 23; 23 años → 0 accidentes + MVR limpio; 21–22 submit; 1 unidad → drivers <26 sin accidentes/violaciones; ≥2 años CDL; ≤4 minor en 3 años (incl speeding); prohibido si las 4 en 12 meses; submit si 3 en 12 meses; ≤1 major en 3 años; <26 con 1 major EXC; 1 major + 1 accidente o >2 minor EXC; ≤1 accidente en 3 años.
- **Pérdidas excluidas del rate**: claims <$500 paid/reserved; windshield <$7,500; colisión animal <$7,500; "Expense" <$1,500.
- Slide 3 **Northland NM**: 1 año cobertura previa → ≤2 unidades, sin claims, unidad ≤10 años, no Debris, MVR sin violaciones/accidentes, no hotshots/hazmats, no monoline ni hired/non-owned. 2 años previa → nada de lo anterior, ≤4 unidades. **Northland AZ**: ≥3 años; no Debris; 3–5 años ≤4 unidades; no logs; 6 años → 5–10 unidades.

### 5.2 NICO (A++) — slides 4–5
- Slide 4 estados: AR, AZ, CA, CO, IL, KS, NE, NV, TN, UT, WY, OR, ID, OK, SD, ND, MN, IA, MO, MS, WI, IN, OH, PA, DE, NC, SC, GA, AL, KY, TX. AL, APD, MTC.
- New ventures ACC; cuentas difíciles; 5 años de pérdidas o tiempo en negocio; **EXC** Frac/Oil&Gas/Water Hauling; lista drivers/vehículos Excel; IFTAs 4 trimestres; **Hazmat ACC lista**: Alcohol, Asbestos, Bulk Tank, Chemicals, Ethanol, Gas/Diesel, líquido asfalto, gases comprimidos, tierra contaminada, productos petroleros, líquido fertilizante, aceite usado, agua usada, Explosive class 1.4/1.5/1.6; licencia fuera estado base CBC cambio 30 días; <2 años exp CBC sobrecargo; mexicanos CBC ≤50%; buses intrastate CBC.
- **TX programa diferente**: cualquier nº alertas; negocio TX con parqueo NM → no (NICO no es opción para NM); driver fuera estado → no in-house, someter; 1–2 años exp con recargo; CDL Permit no cuenta experiencia; NICO & Canal únicos mercados LSR para Diesel (caros en Houston); único livestock new venture; único mixers new venture; todo tipo debris; buses cualquier nº pasajeros (new ventures y fuera estado; $5M requiere ≥3 años); único Frac Sand (trailer no dump, solo Pneumatic); Pickups y Arena/Grava desde new venture; owner no excluido en pickups; Logs ACC; BHHC rule.
- Slide 5 TX: LSR solo competitivo con Buses/Pickups/Arena y grava en TX; pickups licencia otro estado → cambiar a estado base ≤30 días para activar; **New Ventures: 4 preguntas** (experiencia previa owner y con quién; owner operators adicionales 12 meses y cuántos; owner registrado de power unit; relación con entidades que compartieron dirección en CAB y dónde guardan unidades).

### 5.3 IAT/Occidental (A-) + Crum & Forster Fleet/Non-Fleet (A) + Navigators flotas (A+) — slide 6 (TX)
- AL, APD, MTC, GL.
- IAT: ≥2 años; power units ≤25 años, trailers ≤30; inspección si units >15 / trailers >25; desde 1 unidad; **EXC** box trucks; BOR 10 días laborales antes de efectividad; **EXC** mid-term; **EXC** "Any Auto"; **EXC** internacionales; ≤20 unidades; GL 3 años sin pérdida; prueba de AL vigente.
- Crum & Forster: ≥3 años sin alertas; flotas 5–10 y 11+.
- Navigators: flotas grandes ≥20; **EXC** nuevos negocios.

### 5.4 AIG (B) + Westchester (A++) + Freberg (Arch) (A) — slide 7
- AIG: todos donde licencia; ≥11 unidades; ≥3 años; 2 años CDL; Dry Van/Reefer/Flatbed/Intermodal/Auto Hauler/Bulk Long/Short Haul; **10% drivers internacionales ACC**.
- Westchester: todos donde licencia; 50% exposición Hazmat CBC para flotas ≥10 con ≥2 años CAB e historial limpio; Van Haulers general commodities CBC ≥20 unidades AL/GL, ≥5 años, CAB/pérdidas/finanzas limpias; Cargo y Polución monoline CBC.
- Freberg (Arch): todos donde licencia; mercado especial Hazmat; desde 1 unidad (new ventures <5); **≥25% exposición Hazmat**; new ventures CBC no relacionados con petróleo/gas.

### 5.5 Canal – Test Drive — slide 8
- Estados OR, UT, AZ, WY, CO, NM, ND, SD, NE, KS, OK, TX, MN, IA, MO, AR, WI, IL, IN, MI, TN, KY, OH, PA, DE, NC, SC, FL, GA, MS. AL, APD, MTC, GL.
- Programa mileage-based vía telematic device. Drivers ≥2 años CDL y ≥2 años negocio; 1–15 unidades; telematic activo y proveedor elegible Canal; unidades propias y operan en USA; trucks ≥2000.
- Sin intereses de financiamiento; sin papeleo mensual; sin premium mínimo; depósitos aplican a renovación; **TX condado Harris: ≤60% millas dentro de TX**, resto fuera.

### 5.6 Coberturas Adicionales — slides 9–10
- Coberturas: AL, APD, MTC, GL, Excess/Umbrella, Pollution, Personal Property, NTL, Employers Liability.
- Buses: MVRs; ≥3 años Loss Runs; New Ventures operats registrados + owner=driver.
- Flotas: apps de 5 en adelante (PhD/MTC), checklist 5+, app nuevo negocio PD, app contingent cargo legal liability y contingent auto; MVRs todos sin excepción.
- NTL: New Ventures ACC; límites $300k/$500k/$750k/$1M; rate ~$500/unidad con $1M; same day binding; NTL APP.
- Pollution: AZ, CO, TX, NM, CA; Acord 125/126/131; new ventures ACC; **EXC** MX drivers; hoja de vida de owners; financials; loss runs 5 años (o el tiempo); Transportation Pollution Application; Additional Drivers form; MVRs; Hazmat → MSDS Sheets.
- Business Personal Property: negocios pequeños USA con préstamo PPE → póliza $25,000 límite, min premium $500; Acord 125/140.
- Excess/Umbrella: AZ, CO, TX, NM, CA; market **Hallmark Specialty**; Acord 125/126/131; ≥3 años; CDL ≥2 años; marca/modelo/VIN todas las power units; loss runs 5 años con explicación >25K; ≤1 loss por 4 units (≤33% frecuencia); excess AL mín $1M; MVRs; copia quote subyacente (solo AL y GL); supplements/checklist/Trucker Excess/MTC proposal; estimados (revenue, mileage, payroll, max radius).
- Excess sobre GL: **USLI solo subyacentes B++ o superior**. Excess sobre AL: subyacente B++ → múltiples mercados.

### 5.7 USLI — slide 11 (GL + Employers Liability)
- Todos donde licencia; tel (888) 845-6078 con formato Fino; min premium $500 sin fees/taxes; LSR TRIA/Bind Request/GL Application; 1–5 unidades binder inmediato sin aprobación si NO es tipo excluido.
- **EXC** (lista larga): appliance installation; asphalt/bulk cement/scrap metal; buses public/school; circus/carnival/amusement; concessionaires food/ice cream; crane; doubles/triples; escort; flammables/chemical/fuel oil/gasoline/diesel; garbage/refuse/scrap; hazmat; household moving/storage; instructional/driver training; logging/lumber; mobile home totters; oilfield well head; overweight/oversize; rentals/leasing/drive away; repair/service facility; **riesgos domiciliados/garaged/operando en NY**; snow removal; street cleaners/water sprayers; taxicabs/limo/livery/passenger vans; tow operations; truck brokers.
- ACC new ventures; sin pérdidas 3 años; No Known Loss Letter al binder; AL activa mín $1M al binder; drivers <2 años EXC; solo códigos CG2033/2404/2037/2001/2026/2010 (otros UW); blanket AI/Waiver/Fully Earned; auto hauler/appliances/furnitures → UW; towing ≥3 años; online sin Acord, correo con Acord.

### 5.8 Lloyd's of London – Atrium (A+) — slide 12 (GL) y slide 23 (variante)
- Slide 12 estados: AL, AZ, AR, CA, CO, DE, FL, GA, IL, IN, IA, KS, KY, LA, MA, MI, MN, MO, MT, MS, NE, NV, NJ, NM, NC, ND, OH, OK, OR, PA, SC, SD, TN, TX, UT, WI, WY. GL.
- Indicación vía calculadora; new ventures; ≤20 unidades; prueba AL $1M al binder; solo Trucking for hire; drivers ≥2 años CDL; códigos CG2033/2404/2010; Blanket AI/WOS/PNC + Water damage exclusion; auto hauler/appliances/furnitures → UW; towing ≥3 años; Acord requerido.
- Additional insured: incluido 1–5 unidades sin costo (AI/WOS/PNC); $50 formas individuales.
- Binder: rater, app LSR GL, LSR Bind Request, app LSR TRIA, No Known Loss Letter 3 años, AL activa.
- Límites: each occurrence $1M; general aggregate $2M; medical expense hasta $10,000 con $50 adicionales.
- **EXC**: misma lista que USLI.
- Slide 23 (Lloyds A+ non-Admitted – Atrium): misma lista estados; **pricing por unidades** 1–5 $500; 6–10 +$100/unidad; 11–20 +$50/unidad; **1–25 power units** (vs ≤20 en s12 → pendiente); new ventures con drivers ≥2 años; 3 años sin pérdidas; No Known Loss Letter; AL activa ≥$1M; Trucking for Hire; límites añaden Personal & Advertising Injury $1M, Damages to Premises Rented $100K, Medical $5,000 ($10,000 +$50), Products/Completed Ops en aggregate; lista EXC similar (corta en "repair o service facilities").

### 5.9 Segmentación por tamaño / programas — slides 13–14 (sin subtítulo de carrier)
- Transportation Non-Fleet (1–4): for-hire, general freight, local/intermedio/larga distancia, owner operators, contratistas independientes, pequeñas compañías; new ventures CBC; historial limpio preferido; drivers con experiencia.
- Flotas medianas 5–10: establecidas preferible, experiencia previa, historial aceptable.
- 1–14 **Berkley Small Business Solutions**: hasta 14, tarifas competitivas calificadas, operaciones estables, historial favorable.
- 5–150 **RPS Distressed Auto**: historial de pérdidas, operaciones no estándar, riesgos difíciles, flotas mayores.
- New Ventures guidelines: owner con experiencia previa, plan operativo sólido, historial de manejo aceptable, estabilidad financiera, documentación adicional posible.
- Info requerida: ACORD completas, listado vehículos, drivers y MVRs, descripción negocio, radio, tipo carga, años experiencia; UW puede pedir más.
- **Programa Exclusivo LSR – Truckers GL**: premises liability, operations liability, carga/descarga, additional insureds.

### 5.10 Canal / Canal Test Drive — slide 15
- Estados AL, AR, AZ, CO, DE, FL, GA, IA, ID, IL, IN, KS, KY, MI, MN, MO, MS, NE, NM, NC, ND, OH, OK, OR, PA, SC, SD, TN, TX, UT, WA, WI, WY.
- CANAL general: unidad ≤30 años; 0 años → ≤2 power units; 1 año → ≤3; radio ilimitado; owner listado como driver; unidades propias (no Owner Operators); ≤2 violaciones MVR; no mayores; **EXC** Box Trucks, Straight Trucks, Hotshots, Dump/Dumping, Auto Haulers, Tankers, Intermodal, Mobile Homes, Oversize/Overweight, Livestock, Hazmat; declina si alertas en Carrier, mayores, >3 inspecciones Out of Service.
- CANAL Test Drive: 0–1 año; ≤4 unidades; prueba de propiedad; email y teléfono obligatorios; **TX condados** (Beaumont [ciudad], Cameron, Harris, Hidalgo, Starr) new ventures solo bajo Test Drive; en este programa **ACC Box Trucks e Intermodal (solo TX)**.

### 5.11 Northland Universal Guide + Canal Universal Guide — slide 16
- **Northland**: todos excepto AL, CA, LA. 3 años Loss Runs; IFTA 4 trimestres si autoridad federal; >135,000 millas promedio/unidad → declinado; 1 unidad → asegurado=driver. FL/GA/TX ≥6 años. Grupo estados A (AR, CO, IA, ID, IL, IN, KY, KS, ME, MI, MN, MT, NC, ND, NE, NH, NM, NY, OH, OK, OR, PA, SD, TN, UT, VT, WI, WV, WY): sin claims; 2 años → ≤4 units; 3+ → 1–10. Grupo B (AZ, CT, DE, MA, MD, MO, MS, NV, RI, SC, VA): 2–5 años → ≤4; 6+ → 1–10. Pickups/Hotshots todos excepto TX, WA, FL, GA, NJ. **EXC** garbage/refuse/sludge, frac sand, fresh water/brine, hydraulic fracking, well drilling, household movers, debris removal. Sand&Gravel/Livestock: sin pérdidas 3 años, drivers ≥25.
- **Canal**: estados AL, AR, AZ, CO, DE, FL, GA, IA, ID, IL, IN, KS, KY, MI, MN, MO, MS, NE, NM, NC, ND, OH, OK, OR, PA, SC, SD, TN, TX, UT, WA, WI, WY. Equipo ≤30 años; **ISS Score <85**; ≤1 alerta; Unsafe Alert = declina automático; explicación para violaciones severas CAB; Intermodal solo TX; Box Trucks no; 4 años Loss Runs; **restricción condados TX** Brazoria, Fort Bend, Galveston, Harris, Montgomery; IFTA; intrastate no elegible; condados fronterizos Cameron, Hidalgo, Starr; no radio local; **LA ≤25% millaje en LA** verificado con IFTA.

### 5.12 Canal Dump / DUEL / Navigators / IAT — slide 17
- Canal Dump general: ≥2 años; unidades ≤25 años; no Unsafe Driver Alert CAB; **EXC** dump que entra directamente a canteras/fosas (quarries/sand pits); **ACC** recoge/entrega en estaciones/puntos designados fuera de canteras.
- **DUEL – Distressed Auto**: CA, TX; 1–10 unidades.
- **Navigators**: todos donde licencia; primas mínimas Commercial Auto $50,000; Trucking $100,000.
- **IAT**: todos excepto AR, HI, NJ, MA, NY; 4 años loss runs; ≥3 años; no new ventures; IFTA obligatorio; MVRs; power units ≤25; trailers ≤30; prefiere cuentas limpias; **EXC** Sand&Gravel, Pickups/Hotshots/Straight, Garbage/Junk, Hazmat, Monoline; **DUI vehículo comercial = declina automático; DUI personal >5 años**.

### 5.13 NICO / Nirvana / Crum & Forster — slide 18
- **NICO**: estados AL, AR, AZ, CA, CO, DE, FL, GA, IL, IN, IA, KS, KY, LA, MI, MN, MO, MT, NC, ND, NE, NV, NM, OH, OK, OR, PA, SC, SD, TN, TX, UT, WA, WI, WY. Driver mín 2 años; **ELD obligatorio con 90 días de data**; 1–9 unidades; seguro previo ≥2 años; 2 años CDL; UIIA solo AZ, IA, IL, MI, NV, SC, TX, WI; commodities Dry Van/Flatbed/Reefer/Non-Hazmat Tanker; **EXC** Sand&Gravel, Farm Commodities Dump; Direct Bill solo, no financiamientos externos; TX solo Non-Admitted. (Distinto del NICO de slides 4–5 → programa/versión diferente, pendiente.)
- **Nirvana**: estados AL, AZ, CO, GA, IA, IL, IN, KS, MI, MN, MO, OH, OK, PA, SC, TN, TX, WA, WI. Trucking for hire 1–9; Pickups/Cargo Vans/Box Trucks/unidades más pesadas según negocio; **EXC** Last Mile, NEMT, Tow, Logging, Hazmat, Dump principalmente, Public Auto, TNC.
- **Crum & Forster**: todos excepto CA, KY, MA, NY; ≥3 años; no new ventures; no mid-term; **EXC** Fracking, Oilfield Equipment, Waste Haulers, Logging, Mobile Home Haulers, Towing; no MTC para Auto Haulers.

### 5.14 Berkley Small Business Solutions — slides 19–20
- Estados AL, AR, AZ, CO, DE, FL, GA, IA, ID, IL, IN, KS, KY, LA, MI, MN, MD, MO, MS, NC, ND, NE, NH, NM, NV, OH, OK, OR, RI, SC, SD, TN, TX, UT, WI, WV.
- Single state garaging; no alertas FL/LA/TX; 1–14 power units (hasta 40 trailers); <125,000 millas/camión/año; FL <50% millaje local; vehículos <25 años; ≥3 años (filing activo); no HOS/Unsafe alerts; ≤2 alertas CAB otras categorías; FL sin alertas.
- Vehículos ACC Flatbed/Dry Van/Reefer/Hopper Bottom (solo GRAIN)/Straight Trucks; **EXC** moving/storage, entregas residenciales.
- **Dump Trucks ACC estados**: AL, AZ, AR, CO, GA, ID, IL, IN, IA, KS, KY, LA, MD, MI, MN, MS, MO, NC, ND, NE, NM, NV, OH, OK, OR, SC, SD, TN, UT, WI, WV.
- Drivers: licencia USA; ≥23; 3 años historial verificable; 2 años CDL (o experiencia similar/militar); ≤3 minor o 1 major+2 minor en 36 meses.
- Submission: owner email/DOB; vehículos año/modelo/VIN/valor por estado; drivers nombre/DOB/contratación/experiencia/estado CDL; loss runs actual+4 años valuados ≤90 días; IFTA 4 trimestres si filings federales.
- Slide 20 **EXC**: Canadá/México; car/truck rental/leasing; crane/boom; couriers; drive-away; dump/waste en estados no autorizados; explosive; fuel/propane; hazmat que requiera $5M; household movers; intermodal; last-mile residencial; MC en bancarrota; pasajeros; garaging principal fuera USA; residential food delivery; tankers; tow/wreckers/auto haulers.
- 5–10 units: app completa (LSR 5-10 o similar); listados; loss runs; IFTA; target pricing; pricing por cobertura; info adicional si non-renewed/cancelado/lapse.

### 5.15 RPS Distressed Auto — slides 21–22
- Estados AL, AR, AZ, CO, CT, GA, IN, IL, KY, MN, MO, NC, NJ, NM, NV, OH, OR, PA, SC, TN, TX, UT, WI.
- 5–150 units; reporting por millaje o por unidad (mensual/trimestral según UW); carriers **Transverse Insurance Company / Transverse Specialty**; requisitos 3 años, "5 a 14 Power Units" (contradice 5–150 → pendiente), ≥90% flota propia; radios Local/Intermediate/Long-haul.
- Commodities ACC: Aggregates, Agricultural, Auto hauling, Boat hauling, Dry van, Flatbed, Oversize/Overweight, Reefer.
- Drivers ≥23, ≥2 años CDL; **cámaras obligatorias** (subsidio del programa).
- Slide 22 submission flota: direcciones terminales; histórico power units 5 años; commodities con porcentajes; pricing/target/expiring; confirmar si RPS controla la cuenta; 60 meses loss runs valuados ≤90 días; unidades y drivers Excel; IFTA 4 trimestres; MVRs.
- **EXC**: Fuel, Garbage/Refuse, Bulk gases, Household movers, Bulk liquids, Livestock, Mobile homes, Timber, Water in bulk.

### 5.16 P&C Team Support — slide 24
- Excess liability y GL. Excess app Intellistack; ACORD 125/126/131; dec/quote/binder subyacente; 5 años loss runs valuados; pérdidas >$25,000; MVRs; make/model/VIN; Truckers Supplemental; estimados revenue/mileage/payroll/max radius. GL: programa exclusivo LSR Truckers GL competitivo.

### 5.17 Precios por Unidades (GL) — slide 25 (interno, no distribuir)
- Tabla 1–25 unidades: Premium base $500 (1–5), luego +$100/unidad (6–10), +$50/unidad (11–25); **Premium New Jersey** = base+$500; Blanket Package incluido (1–5) / $150 (6+); Fee $100; Total before taxes; Total NJ; Taxes varían por estado; **TRIA 5%**; Named Additional Insured or Waiver $50. Fila "21" duplicada (debería ser 22) → typo.

### 5.18 Catálogo Transportation Markets (Market × LOB × States) — slides 26–32
- AIG: Fleet Auto (Trucking Fleet Only); 38 estados.
- Berkley Environmental: Environmental Liability, Physical Damage, GL; 38 estados.
- Berkley Prime Transportation: Fleet Auto 15–75 units; 33 estados.
- Century Surety: Motor Truck Cargo; 16 estados.
- Berkley Small Business Solutions: 1–14; AL, PD, Cargo, GL; 36 estados.
- Canal Insurance: Trucking Local/Intermediate/Long Haul; **CA solo flotas 1–10**; 34 estados.
- Crum & Forster: Excess Liability; 40 estados.
- DUEL: Distressed Auto; Fleet 11–25 / Non-Fleet 1–10; CA, TX.
- Arch/Freberg Environmental: Hazmat, AL, PD, Cargo; 38 estados.
- IAT Insurance Group: Trucking Local/Intermediate/Long Haul; 47 estados (incl AK, DC).
- Intact: Motor Truck Cargo, Physical Damage; 38 estados.
- Kinsale: Excess Liability; 38 estados.
- Lloyd's – Decus: Physical Damage, Cargo, Excess Cargo, **International Drivers**; 38 estados.
- National Indemnity (Fleet Program): Trucking & Bus Auto; 10+; 43 estados.
- Navigators: Commercial Auto & Trucking; **Minimum Premium Thresholds**; 49 estados.
- Nirvana: Trucking & Business Auto; 21 estados.
- Northland Fleet Program (11+): Trucking + GL; 44 estados.
- Northland Small Fleet (1–10): Trucking + GL; AZ, CO, IA, NM, TX, WI.
- Transverse – RPS Distressed Auto: Distressed Auto; 5–150 (Reporting Basis); 23 estados.
- Travelers: Motor Truck Cargo; 38 estados.
- LSR Exclusive Programs: Truckers GL, Physical Damage, NTL; 38 estados.
- Upland Specialty: Excess Auto Liability; 38 estados.

### 5.19 Property Insurance — slide 33 (referral, no nicho)
- Habitational (apartments/condos/student housing), vacant buildings, manufactures/warehouses, CAT-exposed, wind/hail buy-downs, challenging renewals/large losses.
- Contacto: **Parker Cumbo, Property Broker, 847-542-7107, Parker_Cumbo@rpsins.com** → categoría `contacts/referrals`.

### Casos especiales RPS
1. RPS = LSR (misma entidad) → no duplicar mercado; `aliases` + crossMarket.
2. Northland 6 años (s2) vs tiers NM/AZ (s3) vs Universal Guide grupos (s16) → override por estado y por programa (Small Fleet vs Fleet).
3. NICO dos versiones (s4–5 new ventures/hazmat vs s18 1–9/ELD/no sand&gravel) → programas distintos, pendiente.
4. Reglas por **condado** (Harris, Cameron, Hidalgo, Starr, Brazoria, Fort Bend, Galveston, Montgomery) y "Beaumont" (ciudad listada como condado) → geografía sub-estatal.
5. **% de millaje por estado** (Canal LA ≤25%; Test Drive Harris ≤60% TX; Berkley FL <50% local) → `mileageDistribution`.
6. **ISS Score <85**, alertas CAB/HOS/Unsafe, Out of Service inspections → `safetyScore`.
7. DUI comercial vs personal con antigüedad → drivers por tipo de violación.
8. Tabla precios GL con override NJ, fee, TRIA → `pricing.rateTable`.
9. Catálogo Market×LOB×States con acceso condicional por estado (CA 1–10) → `markets` con `stateRules`.
10. Distressed 5–150 vs "5 a 14"; Atrium ≤20 vs 1–25; fila 21 duplicada → pendientes.
11. Property = referral con contacto → no es mercado trucking; `referrals`.

---

## 6. Tabla comparativa de categorías por compañía

✔ = presente con valores; ◐ = presente parcial/implícito; — = no mencionado.

| Categoría | A-One | Progressive | Empire | AmWINS | RPS/LSR |
|---|---|---|---|---|---|
| accessStates | ✔ lista | ✔ 34 | ✔ 8 | ✔ por carrier + exclusiones MGA | ✔ por carrier + catálogo + grupos |
| coverages (type/limit/deductible) | ✔ +límite NJ | ✔ +TI $80k/$2k +tabla NM | ✔ MTC/GL/Garage/WC +tiers | ✔ por carrier +$250k/$5M | ✔ +GL límites +NTL límites |
| businessExperience | ✔ pref 3 +tiers NB | ✔ flotas 3 +NB radio | ✔ <3/≥3 +CA 2 +por estado | ✔ por carrier +tiers Canal | ✔ por carrier +grupos estado |
| commodities | ✔ acc/exc | ◐ (vía operationTypes) | ◐ auto haulers exc | ✔ acc/exc por carrier | ✔ acc/exc +hazmat lista +% |
| operationRadius | — | ✔ ilimitado/≥500/100 | — | ✔ >500/0–300/≤300/ilimitado | ✔ ilimitado/≤60%TX/≤25%LA/local no |
| vehicles (tipo/edad/GVW) | ✔ GVW/año 20 | ✔ counts/GVW 16k | — | ✔ año/GVW/tipos | ✔ año/tipos/inspección |
| drivers (edad/CDL/licencia/violaciones) | ✔ completo | ✔ mexicano por estado | ✔ violaciones | ✔ completo +tiers | ✔ completo +DUI +ISS |
| operationTypes | ✔ acc/exc | ✔ expediter/NTL/towing | ✔ local/inter/long | ✔ acc/exc | ✔ acc/exc |
| bor | ✔ 48h | ✔ AOR suspendido MD/TX/GA | — | ✔ 5/7/10 días | ✔ 10 días |
| additionalAuthorities | — | ◐ QC/no in-house | — | ✔ in-house IAT/Northland 1–10 | ✔ USLI 1–5 binder/same day NTL |
| others (free text) | ✔ endosos/fees | ✔ muchos | ✔ horario/financing | ✔ competitividad | ✔ muchos |
| lossHistory (extra) | ✔ loss ratio 50% | ✔ CP/PIP | ✔ 3 años | ✔ 3/4/5 años | ✔ 3/4/5/60m +excluidas rate |
| submission (extra) | ✔ apps/acord | ✔ EIN/forms | ✔ acord/diligent | ✔ apps/questionnaire | ✔ apps/Excel/checklist |
| pricing (extra) | ✔ $16–20K | ✔ descuentos | ✔ min prem | ✔ min prem/estimados | ✔ tabla GL/fee/TRIA/min |
| financing (extra) | ✔ FA 20% | ✔ no Amex | ✔ propia/First | ✔ FA/planes | ✔ FA 15%/direct bill |
| service (extra) | ✔ 1 semana | ✔ teléfonos | ✔ 24–48h/horario | ✔ 3–5 días | ✔ teléfonos/rater |
| technology (extra) | — | ✔ ELD/Snapshot/USDOT | — | ✔ ELD list/telematic | ✔ ELD 90d/cámaras/telematic |
| crossMarketRules (extra) | ◐ MTM appetite | ✔ UIIA/OUT OF SERVICE/Progresivo | — | ✔ NICO/BHHC/GreatAmerican | ✔ LSR=RPS/BHHC/Redwood/B++ |
| localGeography (extra) | — | ✔ garaging 15mi/NM | ✔ cerca Miami | ✔ cerca Miami/Houston | ✔ condados/ciudades/ZIP |
| classCodes (extra) | — | — | ✔ WC/NAIC/SIC | — | ✔ CG codes GL |
| contacts/referrals (extra) | — | ✔ teléfonos | ✔ rater | — | ✔ Parker Cumbo |

---

## 7. Inventario de patrones comunes (el esquema DEBE normalizarlos)

1. **Lista de estados** en 3 modos: lista explícita, "todos excepto", "todos donde tenemos licencia".
2. **Listas acc/exc/CBC** para commodities, operationTypes, unitTypes/trailerTypes, coverages.
3. **Rangos numéricos** min/max: años de negocio, edad de unidad, edad de driver, años CDL, nº unidades, nº trailers, millas, GVW, millas/año, loss ratio, % exposición, ISS score, alertas, violaciones por ventana de meses.
4. **Tiers condicionales** (años → max units / edad vehículo / límite / premium; estado × entidad × units → límite).
5. **Override por estado** y por **programa** dentro del mismo carrier.
6. **Override por carrier dentro de MGA** (Empire Diligent Effort; AmWINS NICO/Great American).
7. **Disposiciones especiales**: unlimited, no aplica, case-by-case/submit/refer/UW, "acc pero sin cobertura en claim", "suspendido", "preferible" (soft).
8. **Ventanas de tiempo** para violaciones/accidentes/loss runs (36 meses, 5 años, 90 días valuados, 4 trimestres IFTA).
9. **Requisitos de submission** (forms ACORD, apps, Excel con columnas, cuestionarios, MSDS, financials, fotos, bill of sale).
10. **BOR/AOR** con lead time, letterhead, firmante, mid-term, counter-BOR, scope por estado.
11. **Pricing**: min premium, rate por unidad, override por estado, fee, TRIA, descuentos, estimados.
12. **Cross-market / system checks** (BHHC, Redwood, UIIA, OUT OF SERVICE, USDOT match, RRG underlying, B++ rating, LSR=RPS).
13. **Geografía sub-estatal**: condado, ciudad, ZIP, % millaje por estado, garaging distance.
14. **Metadatos**: rating AM Best, admitted/non-admitted/non-rated, agency code, respuesta, binding, financiamiento, horarios, contactos, links.

## 8. Casos raros / excepciones que el esquema debe representar sin perder datos

- Contradicciones internas (A-One cereal/grain; Canal hotshot/pickups/radio; Nirvana 11+/cualquiera; NICO WA/LA; Distressed 5–150/5–14; Atrium 20/25) → conservar ambos + flag `needsReview`.
- Typos de estado/código (Arkansas (AK), North Carolina (CA), Washington DC (WA), fila 21 duplicada, Beaumont como condado, CLD por CDL, Smath Haul) → raw preservado + valor normalizado + flag.
- "ACC pero sin cobertura en claim" (Progressive TX mexicano) → disposition `accepted_without_coverage`.
- Reglas que se apagan al cumplir umbral (Canal 2 años "nada de lo anterior aplica") → `conditionalTiers` con `overridesPrevious`.
- Listas de códigos (WC class codes, CG GL codes, NAIC/SIC, ELD providers, hazmat classes) → catálogos tipados.
- Tablas de precio y de límite (GL por unidad; NM por entidad×units) → `rateTable` / `limitTiers`.
- Referral no-mercado (Property → Parker Cumbo) → `referrals`.
- Restricción de distribución (pricing interno "no distribuir") → `confidentiality`.
- Reglas de % millaje y condado → `geographicRestrictions`.
- Cuestionarios de submission (Spinnaker, NICO TX) → `submission.questionnaire`.
- MGA general que referencia carriers nombrados → `mgaGeneral.carrierSpecificNotes`.

## 9. Pendientes de confirmación (no asumidos)

1. Formato de fecha 01/12/2025 (DD/MM vs MM/DD).
2. A-One: cereal vs grain/feed/hay; edad unidad 15 vs 20; bullet truncado "Más de 4 unidades…".
3. Progressive: MO en licencia mexicana fuera de accessStates; descuentos ES vs EN.
4. AmWINS Canal: hotshot/pickups acc vs exc; radio dumps >500 vs ≤300; "Arkansas (AK)".
5. AmWINS NICO: excluidos WA vs LA.
6. AmWINS Nirvana: 11+ vs cualquier cantidad.
7. RPS Northland: 6 años vs tiers NM/AZ vs Universal (interpretado como override por estado/programa).
8. RPS NICO: dos versiones (programas) — confirmar si son programas distintos.
9. RPS Distressed: 5–150 vs 5–14; RPS Atrium ≤20 vs 1–25; fila 21 duplicada; Beaumont ciudad/condado.
10. RPS USLI: "Tow operations" en EXC y a la vez "towing ≥3 años" (¿CBC?).
11. Empire "North Carolina (CA)" → NC asumido solo para normalización, raw conservado.