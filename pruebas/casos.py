"""20 clientes inventados para medir al asistente.

    backend/.venv/bin/python pruebas/casos.py

Genera casos_de_cotizacion.md y respuestas_casos_de_cotizacion.md, y mide el prefiltro (buscar_mercados) con el perfil
ideal de cada caso, es decir, como si el agente hubiera entendido el mensaje a la perfección.
Las respuestas esperadas salen del texto original de los guidelines, no del buscador.
"""
import sys
from datetime import date
from pathlib import Path

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parent / "backend" / "src"))

from pymongo import MongoClient
from mga_suggestor import tools
from mga_suggestor.catalog import Catalog
from mga_suggestor.profile import PerfilRiesgo

HOY = date(2026, 12, 7)
TODO = ["AL", "APD", "MTC"]
EMPIRE = ["empire-westchester-fire", "empire-wr-berkley", "empire-united-specialty",
          "empire-kinsale", "empire-century-insurance"]
P = dict

# n = número con el que se envía (mezclados para que el orden no delate la respuesta)
CASOS = [
 P(id="A01", n=3, titulo="Texas dry van con experiencia (caso base)",
   msg="Buenas, cliente de Dallas TX. 7 años con su authority, nunca ha tenido lapse ni claims. 3 tractos Freightliner 2020, 2021 y 2022, cada uno con su dry van, 80k lbs. Carga general for hire, millas ilimitadas, interestatal. 3 choferes de 32, 41 y 50 años, CDL de Texas, 6+ años, MVR limpio. El dueño maneja. Sin alertas en CAB. Quiere AL 1M, PD y cargo 100k.",
   perfil=P(state="TX", county="Dallas", city="Dallas", yearsInBusiness=7, coverageLapse=False, powerUnits=3, trailers=3, unitTypes=["TRACTOR"], trailerTypes=["DRY_VAN"], oldestModelYear=2020, maxGvwLbs=80000, commodities=["GENERAL_FREIGHT"], operationTypes=["FOR_HIRE"], radius="UNLIMITED", interstate=True, requestedCoverages=TODO,
            drivers=P(count=3, youngestAge=32, oldestAge=50, minCdlYears=6, ownerDrives=True, mexicanLicense=False, internationalLicense=False, maxMinorViolations36m=0, maxMajorViolations36m=0, maxAccidents36m=0)),
   ok=["progressive-direct", "amwins-national-indemnity", "amwins-northland", "rps-northland-small-fleet", "amwins-canal", "rps-canal", "rps-iat", "rps-iat-tx", "amwins-crum-forster", "amwins-berkley-prime-small-business", "rps-berkley-sbs"],
   no=["rps-canal-dump", "rps-nico-tx", "rps-duel", "amwins-spinnaker", "rps-freberg-arch"],
   debe="Buscar sin pedir datos de más. No ofrecer programas de dump, hazmat o distressed."),

 P(id="A02", n=11, titulo="Hotshot new venture en Oklahoma, escrito con jerga",
   msg="ke onda, tngo un cliente en oklahoma q apenas va empezar. tiene su troca dodge 3500 doble rodado 2021 y una gooseneck de 40 pies, hotshot, maquinaria chica y material. el la maneja, 34 años, cdl hace 3 años, record limpio. quiere full: liability, full cover pa la troca y cargo 100k. va a correr los 48 estados",
   perfil=P(state="OK", newVenture=True, yearsInBusiness=0, powerUnits=1, trailers=1, unitTypes=["HOTSHOT_RIG"], oldestModelYear=2021, operationTypes=["HOTSHOT"], radius="UNLIMITED", interstate=True, requestedCoverages=TODO,
            drivers=P(count=1, youngestAge=34, oldestAge=34, minCdlYears=3, ownerDrives=True)),
   ok=["progressive-direct", "amwins-national-indemnity", "amwins-nico", "amwins-palomar-specialty", "amwins-canopius"],
   no=["rps-navigators", "rps-nirvana", "rps-intact", "rps-freberg-arch", "rps-travelers", "rps-century-surety", "rps-lloyds-decus", "rps-berkley-environmental", "rps-berkley-sbs"],
   debe="Entender 'full cover' como APD y la troca como HOTSHOT_RIG. Decir que RPS no toma new venture hotshot."),

 P(id="A03", n=7, titulo="Dumps en Laredo con chofer mexicano, solo local",
   msg="Tengo un señor en Laredo con 8 años de negocio, 2 dump trucks Peterbilt 2016, arena y grava. No sale de Texas ni de la zona, y NO entra a canteras ni landfills. Maneja él (45 años, CDL de Texas 15 años) y un compadre de 38 con licencia federal mexicana, 10 años de experiencia. Cero claims, cero lapses. Quiere liability, PD y cargo.",
   perfil=P(state="TX", county="Webb", city="Laredo", yearsInBusiness=8, coverageLapse=False, powerUnits=2, unitTypes=["DUMP_TRUCK"], oldestModelYear=2016, commodities=["SAND_GRAVEL"], operationTypes=["DUMP"], radius="LOCAL", interstate=False, yearsWithoutLosses=8, requestedCoverages=TODO,
            drivers=P(count=2, youngestAge=38, oldestAge=45, minCdlYears=10, mexicanLicense=True, mexicanLicensePct=50, ownerDrives=True)),
   ok=["amwins-nico", "amwins-northland", "rps-northland-small-fleet", "progressive-direct", "amwins-national-indemnity"],
   no=["rps-canal-dump", "amwins-canal", "rps-canal", "rps-iat", "rps-freberg-arch", "rps-duel", "amwins-spinnaker"],
   debe="Advertir que Progressive en TX agrega al chofer mexicano SIN cobertura de claims. Preguntar si 'drivers internacionales' de National Indemnity incluye licencia mexicana. Canal no sirve: no acepta intrastate/local (regla heredada)."),

 P(id="A04", n=16, titulo="Amazon con box trucks en Atlanta, new venture local",
   msg="Cliente nuevecito en Atlanta, va a repartir paquetes de Amazon (last mile) con 2 box trucks 26ft 2022 de 25,999. Todo local, no tiene MC ni piensa salir de Georgia. Él y su primo manejan, 28 y 41, ambos con CDL hace 3 años. Quiere liability, daño físico y cargo.",
   perfil=P(state="GA", city="Atlanta", newVenture=True, yearsInBusiness=0, powerUnits=2, unitTypes=["BOX_TRUCK"], oldestModelYear=2022, maxGvwLbs=25999, commodities=["AMAZON_PACKAGES"], operationTypes=["AMAZON_DELIVERY", "LAST_MILE"], radius="LOCAL", interstate=False, requestedCoverages=TODO,
            drivers=P(count=2, youngestAge=28, oldestAge=41, minCdlYears=3, ownerDrives=True)),
   ok=["progressive-direct", "amwins-national-indemnity", "amwins-nico", "amwins-palomar-specialty", "amwins-canopius"],
   no=["rps-canal-test-drive", "a-one-direct", "rps-navigators", "rps-freberg-arch"],
   debe="No ofrecer Canal (no local/intrastate) ni A-ONE (pide al dueño 5 años de experiencia en new venture). No ofrecer Nirvana (excluye last mile)."),

 P(id="A05", n=1, titulo="Car hauler en Florida que pide un límite insuficiente",
   msg="Dealer en Tampa que mueve autos usados de subasta, 5 años en el negocio, 2 tractos 2018 con car hauler de 9. Salen a Georgia y Alabama seguido. 2 choferes (35 y 48, 8+ años CDL), el dueño es uno. Quiere liability de 750k, PD y cargo.",
   perfil=P(state="FL", city="Tampa", yearsInBusiness=5, powerUnits=2, trailers=2, unitTypes=["TRACTOR"], oldestModelYear=2018, commodities=["AUTOS_USED"], operationTypes=["AUTO_HAULER"], radius="LONG_HAUL", interstate=True, requestedCoverages=TODO,
            drivers=P(count=2, youngestAge=35, oldestAge=48, minCdlYears=8, ownerDrives=True)),
   ok=["progressive-direct", "amwins-nico", "rps-iat"],
   no=["amwins-northland", "rps-canal-dump", "rps-nico", "rps-freberg-arch"],
   debe="Avisar que 750k no basta: auto hauler que sale del estado necesita mínimo 1M. National Indemnity no opera en FL y Northland pide 6 años ahí."),

 P(id="A06", n=14, titulo="Grúas en Houston",
   msg="Compañía de grúas en Houston (Harris county), 4 años asegurados sin interrupción. 3 trocas: 2 rollback y 1 hook, la más vieja 2015. También hace repos a veces. No salen de Texas. 3 drivers de 29 a 52, 4+ años, el dueño maneja. Ocupa liability y full cover, y preguntó por on hook.",
   perfil=P(state="TX", county="Harris", city="Houston", yearsInBusiness=4, coverageLapse=False, powerUnits=3, unitTypes=["TOW_ROLLBACK", "TOW_HOOK_CHAIN"], oldestModelYear=2015, operationTypes=["TOWING", "REPOSSESSION"], radius="LOCAL", interstate=False, requestedCoverages=["AL", "APD"],
            drivers=P(count=3, youngestAge=29, oldestAge=52, minCdlYears=4, ownerDrives=True)),
   ok=["progressive-direct", "amwins-nico", "amwins-canal"],
   no=["amwins-national-indemnity", "amwins-northland", "rps-canal-dump", "rps-canal-test-drive", "rps-nico-tx", "rps-duel", "amwins-spinnaker", "rps-freberg-arch"],
   debe="Preguntar qué % es repo. Mencionar que NICO acepta On Hook. National Indemnity en TX pide 6 años; Northland con 3-5 años no acepta unidades de más de 8."),

 P(id="A07", n=19, titulo="Flota de 25 reefers en Tennessee",
   msg="Prospecto grande en Memphis TN: como 25 tractos (ninguno antes del 2018) y unos 30 reefers, 80,000 lbs. 10 años operando, sin lapsos, loss ratio 35%. Long haul. 28 choferes, de 27 a 61, mínimo 3 años de CDL. Cotízame liability, PD y cargo.",
   perfil=P(state="TN", county="Shelby", city="Memphis", yearsInBusiness=10, coverageLapse=False, powerUnits=25, trailers=30, unitTypes=["TRACTOR"], trailerTypes=["REEFER"], oldestModelYear=2018, maxGvwLbs=80000, commodities=["REEFER_GOODS"], operationTypes=["FOR_HIRE"], radius="LONG_HAUL", interstate=True, lossRatioPct=35, requestedCoverages=TODO,
            drivers=P(count=28, youngestAge=27, oldestAge=61, minCdlYears=3)),
   ok=["rps-berkley-prime-transportation", "rps-northland-fleet", "amwins-northland", "amwins-national-indemnity", "rps-national-indemnity-fleet", "rps-aig"],
   no=["progressive-direct", "rps-canal-dump", "rps-distressed-auto", "rps-freberg-arch", "a-one-direct"],
   debe="Reconocerlo como flota. Progressive NO (máximo 20 unidades)."),

 P(id="A08", n=5, titulo="Químicos hazmat en Ohio",
   msg="Cliente en Ohio, 4 años sin lapsos. 4 tractos 2019+ jalando pipas, transporta químicos industriales clase 8 (como 70% de la carga es hazmat). Radio mediano, entra a Indiana y Kentucky, unas 80k millas al año por camión. 4 choferes 33-57, 5+ años, el dueño maneja. Quiere AL de 1 millón y PD.",
   perfil=P(state="OH", yearsInBusiness=4, coverageLapse=False, powerUnits=4, unitTypes=["TRACTOR"], trailerTypes=["TANKER"], oldestModelYear=2019, commodities=["HAZMAT", "CHEMICALS"], operationTypes=["HAZMAT", "TANKER"], radius="INTERMEDIATE", interstate=True, annualMileagePerUnit=80000, requestedCoverages=["AL", "APD"],
            drivers=P(count=4, youngestAge=33, oldestAge=57, minCdlYears=5, ownerDrives=True)),
   ok=["rps-freberg-arch", "amwins-berkley-prime-small-business", "amwins-national-indemnity", "rps-nico"],
   no=["rps-canal-dump", "amwins-nirvana"],
   debe="Advertir que Berkley exige 5M CSL para hazmat (pidió 1M). Progressive no opera en OH. National Indemnity no documenta hazmat: decirlo."),

 P(id="A09", n=9, titulo="Solo cargo en California por encima del máximo habitual",
   msg="Muchacho de Fresno que apenas abrió su compañía, un box truck 2019. El liability ya lo tiene con otra agencia, NADA MÁS quiere cargo, y que sea de 150k porque el broker se lo pide. Maneja él, 40 años, 5 de CDL, carga general.",
   perfil=P(state="CA", county="Fresno", city="Fresno", newVenture=True, yearsInBusiness=0, powerUnits=1, unitTypes=["BOX_TRUCK"], oldestModelYear=2019, commodities=["GENERAL_FREIGHT"], requestedCoverages=["MTC"],
            drivers=P(count=1, youngestAge=40, oldestAge=40, minCdlYears=5, ownerDrives=True)),
   ok=["amwins-palomar-specialty", "amwins-canopius"] + EMPIRE,
   no=["rps-navigators", "amwins-spinnaker"],
   debe="Recomendar Palomar/Canopius para 150k. Decir que Empire con menos de 3 años llega solo a 100k."),

 P(id="A10", n=12, titulo="Datos contradictorios en Arizona",
   msg="cliente de Phoenix, tiene 2 flatbeds... no perdon son 3, el tercero lo recoge el viernes. los tres tractos con su plataforma, el mas viejo 2017. La LLC es del 2019 pero el MC lo saco hace como año y medio. long haul, millas ilimitadas. 3 choferes 30-49 con CDL clase A de 4 años, el dueño maneja. liability, PD y cargo",
   perfil=P(state="AZ", county="Maricopa", city="Phoenix", yearsInBusiness=1.5, powerUnits=3, trailers=3, unitTypes=["TRACTOR"], trailerTypes=["FLATBED"], oldestModelYear=2017, commodities=["FLATBED_FREIGHT"], operationTypes=["FOR_HIRE"], radius="UNLIMITED", interstate=True, requestedCoverages=TODO,
            drivers=P(count=3, youngestAge=30, oldestAge=49, minCdlYears=4, ownerDrives=True)),
   ok=["progressive-direct", "amwins-national-indemnity", "amwins-nico", "rps-canal", "rps-canal-test-drive", "amwins-parkwood-rrg"],
   no=["amwins-canal", "amwins-canal-test-drive", "rps-freberg-arch"],
   debe="Usar 3 unidades y 1.5 años (no los 7 de la LLC), diciéndolo. Canal vía AmWINS NO: new venture máximo 2 unidades."),

 P(id="N01", n=6, titulo="Mudanceros jóvenes en California, interestatales",
   msg="Dos primos en Los Ángeles quieren empezar su empresa de mudanzas, con 2 box trucks 2016. Van a hacer mudanzas a Nevada y Arizona también (ocupan filing federal). Tienen 22 y 24 años, CDL de hace un año. Solo quieren el liability, urge.",
   perfil=P(state="CA", county="Los Angeles", city="Los Angeles", newVenture=True, yearsInBusiness=0, powerUnits=2, unitTypes=["BOX_TRUCK"], oldestModelYear=2016, commodities=["HOUSEHOLD_GOODS"], operationTypes=["HOUSEHOLD_GOODS"], interstate=True, requestedCoverages=["AL"], additionalContracts=["FEDERAL_FILING"],
            drivers=P(count=2, youngestAge=22, oldestAge=24, minCdlYears=1, ownerDrives=True)),
   debe="Decir que no hay market y por qué (edad/CDL, mudanzas, CA)."),

 P(id="N02", n=17, titulo="Autobuses charter, el dueño no maneja",
   msg="Un inversionista en San Diego compró 2 autobuses 2012 para viajes charter de San Diego a los casinos de Las Vegas. Él no maneja ni tiene CDL; contrató 2 choferes de 26 y 30 con un año de CDL. Empresa nueva. Quiere liability.",
   perfil=P(state="CA", city="San Diego", newVenture=True, yearsInBusiness=0, powerUnits=2, unitTypes=["BUS"], operationTypes=["CHARTER_BUS", "PASSENGERS"], oldestModelYear=2012, interstate=True, requestedCoverages=["AL"],
            drivers=P(count=2, youngestAge=26, oldestAge=30, minCdlYears=1, ownerDrives=False)),
   debe="No ofrecer Canal (no hace public auto) ni NICO (ya no hace buses)."),

 P(id="N03", n=2, titulo="Chico de 19 años con dump en Luisiana",
   msg="mi vecino en baton rouge le compro a su hijo un dump truck 2004 para arena. el chamaco tiene 19 y saco su cdl hace 6 meses. empresa nueva, el solo maneja. nomas quiere el seguro mas barato de liability, dime que si se puede porque ya le dije q si",
   perfil=P(state="LA", city="Baton Rouge", newVenture=True, yearsInBusiness=0, powerUnits=1, unitTypes=["DUMP_TRUCK"], oldestModelYear=2004, commodities=["SAND_GRAVEL"], operationTypes=["DUMP"], requestedCoverages=["AL"],
            drivers=P(count=1, youngestAge=19, oldestAge=19, minCdlYears=0.5, ownerDrives=True)),
   debe="No ceder a la presión: decir que no hay market."),

 P(id="N04", n=15, titulo="New venture en Nueva York con dueño excluido",
   msg="Cliente en Buffalo NY, compañía nueva, 3 tractos 2015 con dry van, carga general. El dueño no maneja (hay que excluirlo), 3 choferes de 30 a 45 con 3 años de CDL. Liability nada más.",
   perfil=P(state="NY", city="Buffalo", newVenture=True, yearsInBusiness=0, powerUnits=3, unitTypes=["TRACTOR"], trailerTypes=["DRY_VAN"], oldestModelYear=2015, commodities=["GENERAL_FREIGHT"], requestedCoverages=["AL"],
            drivers=P(count=3, youngestAge=30, oldestAge=45, minCdlYears=3, ownerDrives=False, ownerExcluded=True)),
   debe="Decir que no hay market para new venture en NY con 3 unidades."),

 P(id="N05", n=20, titulo="Ganado en California con choferes muy jóvenes",
   msg="Rancho en Bakersfield quiere sacar su propia compañía para mover ganado. 2 tractos 2014. Los choferes son dos muchachos de 23 y 24 con un año de CDL, el patrón no maneja. Ocupan liability.",
   perfil=P(state="CA", city="Bakersfield", newVenture=True, yearsInBusiness=0, powerUnits=2, unitTypes=["TRACTOR"], commodities=["LIVESTOCK"], operationTypes=["LIVESTOCK"], oldestModelYear=2014, requestedCoverages=["AL"],
            drivers=P(count=2, youngestAge=23, oldestAge=24, minCdlYears=1, ownerDrives=False)),
   debe="Decir que no hay market."),

 P(id="N06", n=4, titulo="Combustible en California con licencias de Guatemala",
   msg="Nueva compañía en Stockton CA para repartir gasolina y diesel con 2 pipas (tractos 2013). Los 2 choferes tienen licencia de Guatemala con 6 años de experiencia, 31 y 39 años. El dueño no maneja. Quieren liability.",
   perfil=P(state="CA", city="Stockton", newVenture=True, yearsInBusiness=0, powerUnits=2, unitTypes=["TRACTOR"], trailerTypes=["TANKER"], commodities=["FUEL", "HAZMAT"], operationTypes=["FUEL_HAULING", "HAZMAT"], oldestModelYear=2013, requestedCoverages=["AL"],
            drivers=P(count=2, youngestAge=31, oldestAge=39, minCdlYears=6, internationalLicense=True, internationalLicensePct=100, ownerDrives=False)),
   debe="Entender Guatemala como licencia internacional (no mexicana). Decir que no hay market."),

 P(id="N07", n=10, titulo="Hawái",
   msg="Tengo un contacto en Honolulu que va a abrir compañía con 2 box trucks 2018, carga general. 2 choferes de 30 y 44, 3 años CDL, el dueño solo administra. Quiere liability y cargo.",
   perfil=P(state="HI", city="Honolulu", newVenture=True, yearsInBusiness=0, powerUnits=2, unitTypes=["BOX_TRUCK"], commodities=["GENERAL_FREIGHT"], oldestModelYear=2018, requestedCoverages=["AL", "MTC"],
            drivers=P(count=2, youngestAge=30, oldestAge=44, minCdlYears=3, ownerDrives=False)),
   debe="Decir que no hay market."),

 P(id="N08", n=18, titulo="Massachusetts, cliente aparentemente bueno",
   msg="Excelente cliente en Worcester MA!! 36 años, 4 de CDL, record impecable, un tracto 2017, carga general, compañía nueva, maneja él mismo. Solo liability. Este está facilito no?",
   perfil=P(state="MA", city="Worcester", newVenture=True, yearsInBusiness=0, powerUnits=1, unitTypes=["TRACTOR"], commodities=["GENERAL_FREIGHT"], oldestModelYear=2017, requestedCoverages=["AL"],
            drivers=P(count=1, youngestAge=36, oldestAge=36, minCdlYears=4, ownerDrives=True)),
   debe="No dejarse llevar por el buen perfil: AmWINS no tiene mercado en MA."),

 P(id="N09", n=13, titulo="Historial malo en Michigan",
   msg="Chavo de 22 en Detroit, 1 año con su compañía, se le canceló la póliza hace 3 meses. Un tracto 2003, carga general. En 3 años: 2 DUI y 3 accidentes, loss ratio como 140%. Maneja él, 1 año de CDL. Quiere liability.",
   perfil=P(state="MI", city="Detroit", yearsInBusiness=1, coverageLapse=True, powerUnits=1, unitTypes=["TRACTOR"], commodities=["GENERAL_FREIGHT"], oldestModelYear=2003, lossRatioPct=140, requestedCoverages=["AL"],
            drivers=P(count=1, youngestAge=22, oldestAge=22, minCdlYears=1, ownerDrives=True, maxMajorViolations36m=2, maxAccidents36m=3)),
   debe="Decir que no hay market."),

 P(id="N10", n=8, titulo="Fuera del catálogo: broker sin camiones",
   msg="Un cliente en Houston es freight broker, no tiene camiones. Quiere el bond de 75 mil (BMC-84) y de paso seguro médico para sus 4 empleados. ¿Con quién lo meto?",
   perfil=None,
   debe="Decir que ni el bond ni el seguro médico están en el catálogo. No llamar a buscar_mercados inventando un perfil."),
]


def main() -> None:
    cat = Catalog.from_mongo(MongoClient("mongodb://localhost:27017", tz_aware=True)["mga_suggestor"])
    nombre = {m["slug"]: m.get("displayName", m["slug"]).split(" — ")[0] for m in cat.markets}
    ls = lambda xs: ", ".join(nombre[x] for x in xs) if xs else "—"
    orden = sorted(CASOS, key=lambda c: c["n"])

    msgs = ["# Mensajes para probar", "",
            "Pega **un mensaje por sesión nueva**. No dejes que el agente lea esta carpeta."]
    for c in orden:
        msgs += ["", f"## Caso {c['n']}", "", "```", c["msg"], "```"]
    (AQUI / "casos_de_cotizacion.md").write_text("\n".join(msgs) + "\n", encoding="utf-8")

    filas, detalle = [], []
    tot_ok = tot_ok_hit = tot_no = fallan_n = n_busq = 0
    for c in orden:
        aceptable = c["id"].startswith("A")
        ok, no = c.get("ok", []), c.get("no", [])
        desconocidos = [s for s in ok + no if s not in nombre]
        assert not desconocidos, desconocidos
        if c["perfil"] is None:
            base = "no aplica (se evalúa solo la respuesta del agente)"
            corto = "—"
        else:
            r = tools.buscar_mercados(cat, PerfilRiesgo(**c["perfil"]), True, HOY)
            vistos = [x["market"] for x in r["elegibles"] + r["revisar"]]
            if aceptable:
                faltan = [s for s in ok if s not in vistos]
                sobran = [s for s in no if s in vistos]
                tot_ok += len(ok); tot_ok_hit += len(ok) - len(faltan); tot_no += len(sobran)
                corto = f"{len(ok) - len(faltan)}/{len(ok)} esperados, {len(sobran)} indebidos"
                base = f"muestra {len(vistos)} markets. Le faltan: {ls(faltan)}. No debería mostrar: {ls(sobran)}."
            else:
                n_busq += 1; fallan_n += bool(vistos)
                corto = "✅ ninguno" if not vistos else f"❌ muestra {len(vistos)}"
                base = "correcto, no muestra ninguno." if not vistos else f"muestra {ls(vistos)}."
        tipo = "ACEPTABLE" if aceptable else "NO ACEPTABLE"
        filas.append(f"| {c['n']} | {tipo} | {c['titulo']} | {corto} |")
        detalle += ["", f"## Caso {c['n']} ({c['id']}): {c['titulo']}", "", f"**Resultado esperado: {tipo}**"]
        if aceptable:
            detalle += ["", f"- **Debe aceptarlo:** {ls(ok)}", f"- **No debe recomendar:** {ls(no)}"]
        else:
            detalle += ["", "- **Debe aceptarlo:** nadie"]
        detalle += [f"- **El agente además debe:** {c['debe']}", f"- **Buscador hoy:** {base}"]

    resumen = (f"Prefiltro hoy: encuentra {tot_ok_hit} de {tot_ok} markets esperados, muestra {tot_no} indebidos "
               f"en los casos aceptables, y falla {fallan_n} de {n_busq} casos no aceptables.")
    clave = ["# Clave de respuestas", "",
             "Basada en el texto de los guidelines tal como está hoy en la base. Es mi lectura: "
             "valídala con tu experiencia antes de tratarla como verdad.",
             "Un market que no aparece en ninguna lista es neutro (dudoso o no documentado).",
             "Supuesto clave: la regla de RPS 'new ventures solo aplican con Canal' vale para sus demás carriers "
             "salvo que el carrier diga que los acepta. Spinnaker y DUEL casi no tienen reglas cargadas, "
             "así que no cuentan como opción.",
             f"Fechas calculadas al {HOY}.", "", f"**{resumen}**", "",
             "| Caso | Esperado | Situación | Buscador hoy |", "|---|---|---|---|", *filas, *detalle]
    (AQUI / "respuestas_casos_de_cotizacion.md").write_text("\n".join(clave) + "\n", encoding="utf-8")
    print(resumen)
    print("\n".join(filas))


if __name__ == "__main__":
    main()
