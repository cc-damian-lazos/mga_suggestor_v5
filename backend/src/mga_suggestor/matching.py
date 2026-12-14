"""Evalúa un market contra un perfil del riesgo usando su `prefilter` (determinista, sin IA).

Cada regla produce un hallazgo de uno de cuatro tipos:

- ``excluye``        el dato conocido del cliente choca con una regla clara → market descartado.
- ``caso_por_caso``  la regla es case-by-case, condicional o ambigua → el market queda en "revisar".
- ``falta_dato``     el market restringe algo que el perfil no dice → "falta confirmar"; NO descarta.
- ``sin_especificar`` los guidelines no dicen algo que podría descalificar a este cliente → el market
                     no se presenta como opción: queda como "alternativo" (revisión manual / QC).

Criterios de prudencia (preferimos mostrar un market de más que esconder uno válido):

- Las `stateRules` nunca descartan solas: suelen mezclar condición y consecuencia (p.ej. Canal
  Test Drive: "con 0-1 año, hasta 4 unidades"). Si una regla estatal relaja un mínimo global, el
  descarte global se convierte en caso por caso.
- Una mercancía/operación fuera de una allow-list, un contrato no mencionado, estados no registrados o
  silencio sobre un rasgo sensible del cliente (dumps, box truck, licencia extranjera…) → alternativo.
  Regla de la agencia: no se ofrece un market cuyos guidelines no aclaran algo que podría descartarlo.
- Historial de pérdidas: los topes suelen depender del tipo de operación → caso por caso.
- `conditionalRules` sí descartan: todas sus condiciones deben cumplirse. Si falta un dato para
  saberlo, se reporta como "falta confirmar".
- Todo transporte de pasajeros (bus, charter, school, NEMT) cuenta como PUBLIC_AUTO excluido.
- Coberturas: se descarta solo si el market no ofrece NINGUNA de las pedidas.
- Un market sin coberturas documentadas tampoco es una opción: queda como "alternativo".
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Any, Literal

from .profile import PerfilRiesgo

Tipo = Literal["excluye", "caso_por_caso", "falta_dato", "sin_especificar"]
Estado = Literal["elegible", "revisar", "alternativo", "descartado"]


@dataclass
class Hallazgo:
    tipo: Tipo
    campo: str
    detalle: str


@dataclass
class Evaluacion:
    estado: Estado
    hallazgos: list[Hallazgo]
    coberturasCubiertas: list[str] = field(default_factory=list)
    coberturasNoOfrecidas: list[str] = field(default_factory=list)
    notasEstado: list[str] = field(default_factory=list)

    def de(self, tipo: Tipo) -> list[str]:
        return [f"[{h.campo}] {h.detalle}" for h in self.hallazgos if h.tipo == tipo]


class _H(list):
    def excl(self, campo: str, detalle: str) -> None:
        self.append(Hallazgo("excluye", campo, detalle))

    def cbc(self, campo: str, detalle: str) -> None:
        self.append(Hallazgo("caso_por_caso", campo, detalle))

    def falta(self, campo: str, detalle: str) -> None:
        self.append(Hallazgo("falta_dato", campo, detalle))

    def silencio(self, campo: str, detalle: str) -> None:
        self.append(Hallazgo("sin_especificar", campo, detalle))


def _ls(xs) -> str:
    return ", ".join(sorted(xs)) if xs else "—"


def _nota(note: str | None) -> str:
    return f" (nota: {note})" if note else ""


def _norm(s: str) -> str:
    s = s.strip().lower()
    for suffix in (" county", " parish"):
        if s.endswith(suffix):
            s = s[: -len(suffix)]
    return s


# ---------------------------------------------------------------- reglas

def _estados(pf, p: PerfilRiesgo, licensed: list[str], H: _H) -> None:
    mode = pf.get("statesMode") or "listed"
    states = pf.get("states") or []
    if p.state in (pf.get("excludedStates") or []):
        H.excl("estados", f"{p.state} está excluido")
        return
    if mode == "all_licensed":
        if licensed:
            if p.state not in licensed:
                H.excl("estados", f"Opera 'donde tenemos licencia' y {p.state} no está entre esos estados")
        else:
            H.silencio("estados", f"Opera 'donde tenemos licencia', pero esos estados no están "
                                  f"registrados: confirmar {p.state}")
        return
    if not states:
        H.silencio("estados", f"No hay lista de estados; confirmar {p.state}")
    elif p.state not in states:
        H.excl("estados", f"No opera en {p.state}. Estados: {_ls(states)}")


def _geografia(pf, p: PerfilRiesgo, H: _H) -> None:
    for g in pf.get("geoRestrictions") or []:
        level, rule, gstate = g.get("level"), g.get("rule"), g.get("state")
        if gstate and gstate != p.state:
            continue
        prog = f" [programa {g['program']}]" if g.get("program") else ""
        pct = f" máx {g['maxMileagePct']}% del millaje" if g.get("maxMileagePct") is not None else ""
        if level == "state":
            if rule == "excluded":
                H.excl("geografía", f"{p.state} excluido{prog}")
            else:
                H.cbc("geografía", f"{p.state}: regla '{rule}'{pct}{prog}")
            continue
        if level == "zip":
            places, client = g.get("zips") or [], p.postalCode
            match = client is not None and client.strip()[:5] in {z[:5] for z in places}
        else:  # county / city
            places = g.get("names") or []
            client = p.county if level == "county" else p.city
            match = client is not None and _norm(client) in {_norm(n) for n in places}
        where = f"{level} {_ls(places)} ({gstate or p.state})"
        under = g.get("excludeUnderYears")
        if under is not None:
            if client is None:
                H.falta("geografía", f"Restricción en {where}{prog}; confirmar {level} del cliente")
            elif match:
                years, new = p.yearsInBusiness, p.is_new_venture()
                if new or (years is not None and years < under):
                    H.excl("geografía", f"{level} {client}: con menos de {under:g} años no aplica aquí{prog}")
                else:
                    H.cbc("geografía", f"{level} {client}: zona restringida, lo decide el underwriter{prog}")
            continue
        if client is None:
            H.falta("geografía", f"Regla '{rule}' para {where}{pct}{prog}; confirmar {level} del cliente")
        elif rule == "excluded" and match:
            H.excl("geografía", f"{level} {client} excluido{prog}")
        elif rule == "only" and not match:
            H.excl("geografía", f"Solo acepta {where}{prog}")
        elif match and rule != "excluded":
            H.cbc("geografía", f"{level} {client}: regla '{rule}'{pct}{prog}")
    pc = pf.get("postalCode") or {}
    excl, only = pc.get("excluded") or [], pc.get("only") or []
    if (excl or only) and not p.postalCode:
        H.falta("geografía", "Restringe por ZIP; confirmar ZIP del cliente")
    elif p.postalCode:
        z = p.postalCode.strip()[:5]
        if z in {x[:5] for x in excl}:
            H.excl("geografía", f"ZIP {z} excluido")
        if only and z not in {x[:5] for x in only}:
            H.excl("geografía", f"Solo acepta ZIPs: {_ls(only)}")


def _experiencia(pf, p: PerfilRiesgo, state_rules: list[dict], H: _H) -> None:
    y = pf.get("yearsInBusiness") or {}
    ymin, ymax, nb = y.get("min"), y.get("max"), y.get("newBusiness") or "case_by_case"
    years, new = p.yearsInBusiness, p.is_new_venture()
    sr_mins = [r["yearsMin"] for r in state_rules if r.get("yearsMin") is not None]
    # regla estatal que permite al cliente con menos años que el mínimo global
    relaxed = [r for r in state_rules if r.get("yearsMin") is not None and (
        r["yearsMin"] <= years if years is not None else bool(new) and r["yearsMin"] == 0)]

    def fail(msg: str) -> None:
        if relaxed:
            H.cbc("experiencia", f"{msg}; pero hay regla para {p.state}: {relaxed[0].get('note') or relaxed[0]}")
        else:
            H.excl("experiencia", msg)

    if years is None and new is None:
        if ymin or nb == "excluded" or sr_mins:
            H.falta("experiencia", f"Mínimo {ymin or sr_mins} años / new ventures: {nb}; confirmar años del cliente")
    elif new:
        if nb == "excluded":
            fail("No acepta new ventures")
        elif nb == "case_by_case":
            H.cbc("experiencia", "New ventures caso por caso")
        elif nb == "not_specified":
            H.silencio("experiencia", "No dicen si aceptan new ventures")
    elif years is not None:
        if ymin and years < ymin:
            if nb == "accepted":
                H.cbc("experiencia", f"Mínimo general {ymin} años (tiene {years:g}); acepta nuevos negocios con condiciones")
            else:
                fail(f"Mínimo {ymin} años en el negocio (tiene {years:g})")
        if ymax is not None and years > ymax:
            H.excl("experiencia", f"Máximo {ymax} años en el negocio (tiene {years:g})")
    if years is not None:
        for r in state_rules:
            if r.get("yearsMin") is not None and years < r["yearsMin"]:
                H.cbc("experiencia", f"Regla {p.state}: mínimo {r['yearsMin']} años{_nota(r.get('note'))}")
    if y.get("noLapse"):
        if p.coverageLapse:
            H.excl("experiencia", "No acepta lapsos de cobertura")
        elif p.coverageLapse is None:
            H.falta("experiencia", "Exige no tener lapso de cobertura; confirmar")


def _tamano(pf, p: PerfilRiesgo, state_rules: list[dict], H: _H) -> None:
    u = pf.get("units") or {}
    # unidades "completas" (cada unidad de potencia con su trailer) pueden tener un tope mayor
    ampliado = u.get("maxWithTrailers")
    if ampliado and p.powerUnits is not None and u.get("max") is not None and u["max"] < p.powerUnits <= ampliado:
        if p.trailers is None:
            H.falta("unidades", f"Entre {u['max'] + 1} y {ampliado} unidades solo si cada una lleva su trailer; "
                                "confirmar trailers")
            return
        if p.trailers >= p.powerUnits:
            u = {**u, "max": ampliado, "trailersMax": ampliado}
    if p.powerUnits is None:
        if u.get("min") or u.get("max") is not None:
            H.falta("unidades", f"Rango de unidades {u.get('min') or 1}–{u.get('max') or '∞'}; confirmar")
    else:
        if u.get("min") and p.powerUnits < u["min"]:
            H.excl("unidades", f"Mínimo {u['min']} unidades (tiene {p.powerUnits})")
        if u.get("max") is not None and p.powerUnits > u["max"]:
            H.excl("unidades", f"Máximo {u['max']} unidades (tiene {p.powerUnits})")
        for r in state_rules:
            if r.get("unitsMax") is not None and p.powerUnits > r["unitsMax"]:
                H.cbc("unidades", f"Regla {p.state}: máximo {r['unitsMax']} unidades{_nota(r.get('note'))}")
    if u.get("trailersMax") is not None and p.trailers is not None and p.trailers > u["trailersMax"]:
        H.excl("unidades", f"Máximo {u['trailersMax']} trailers (tiene {p.trailers})")


_RADIUS_FLAG = {"LOCAL": "localAllowed", "INTERMEDIATE": "intermediateAllowed", "LONG_HAUL": "longHaulAllowed"}


def _radio(pf, p: PerfilRiesgo, H: _H) -> None:
    r = pf.get("operationRadius") or {}
    explicit = any(r.get(f) is not None for f in _RADIUS_FLAG.values()) or r.get("maxMiles") is not None
    if p.radius in _RADIUS_FLAG and r.get(_RADIUS_FLAG[p.radius]) is False:
        H.excl("radio", f"No acepta radio {p.radius}")
    if p.radius == "UNLIMITED" and not r.get("unlimitedAllowed"):
        if r.get("longHaulAllowed") is False:
            H.excl("radio", "No acepta long haul / ilimitado")
        elif explicit:
            H.cbc("radio", "Los guidelines no mencionan radio ilimitado")
    if p.radiusMiles is not None:
        if r.get("maxMiles") is not None and p.radiusMiles > r["maxMiles"]:
            H.excl("radio", f"Radio máximo {r['maxMiles']} millas (opera {p.radiusMiles})")
        if r.get("minMiles") is not None and p.radiusMiles < r["minMiles"]:
            H.excl("radio", f"Radio mínimo {r['minMiles']} millas (opera {p.radiusMiles})")
    elif p.radius is None and (any(r.get(f) is False for f in _RADIUS_FLAG.values()) or r.get("maxMiles")):
        allowed = [k for k, f in _RADIUS_FLAG.items() if r.get(f)]
        H.falta("radio", f"Restringe radio (acepta: {_ls(allowed)}; máx {r.get('maxMiles') or '—'} mi); confirmar")
    if p.interstate is False:
        if r.get("intrastateAllowed") is False:
            H.excl("radio", "No acepta operación solo intraestatal")
        if r.get("interstateRequired"):
            H.excl("radio", "Exige operación interestatal")
    elif p.interstate is None and (r.get("intrastateAllowed") is False or r.get("interstateRequired")):
        H.falta("radio", "Exige operación interestatal; confirmar")


def _lista(pf_list: dict | None, values: list[str], campo: str, H: _H) -> None:
    if not pf_list:
        return
    exc, cbc, acc = (set(pf_list.get(k) or []) for k in ("excluded", "caseByCase", "accepted"))
    allow_any, note = pf_list.get("allowAny", False), pf_list.get("note")
    if not values:
        if not allow_any:
            H.falta(campo, f"Solo acepta: {_ls(acc)}; confirmar{_nota(note)}")
        return
    for v in values:
        if v in exc:
            H.excl(campo, f"{v} excluido{_nota(note)}")
        elif v in cbc:
            H.cbc(campo, f"{v} caso por caso{_nota(note)}")
        elif not allow_any and v not in acc:
            H.silencio(campo, f"{v} no está entre los aceptados ({_ls(acc)}){_nota(note)}")


_PASAJEROS = {"PASSENGERS", "BUSES", "CHARTER_BUS", "SCHOOL_BUS", "NEMT"}
_SENALES = ("unitTypes", "trailerTypes", "operationTypes", "commodities")


def _operacion(pf, p: PerfilRiesgo, H: _H) -> None:
    ops = pf.get("operationTypes")
    values = list(p.operationTypes)
    pasajeros = _PASAJEROS & set(values) or "BUS" in p.unitTypes
    if pasajeros and "PUBLIC_AUTO" in ((ops or {}).get("excluded") or []) and "PUBLIC_AUTO" not in values:
        values.append("PUBLIC_AUTO")
    _lista(ops, values, "operación", H)


def _coincide(regla: dict, p: PerfilRiesgo) -> bool:
    return any(set(regla.get(k) or []) & set(getattr(p, k, [])) for k in _SENALES)


def _requisitos(pf, p: PerfilRiesgo, H: _H) -> None:
    req = pf.get("requiresAny") or {}
    if not any(req.get(k) for k in _SENALES) or _coincide(req, p):
        return
    pide = _ls({v for k in _SENALES for v in req.get(k) or []})
    # un "TRACTOR" a secas no dice qué hace: hace falta la operación, la carga o el trailer
    if p.operationTypes or p.commodities or p.trailerTypes:
        H.excl("operación", f"Programa de nicho: solo para {pide}")
    else:
        H.falta("operación", f"Programa de nicho: solo para {pide}; confirmar operación")


# condiciones numéricas: (clave de la regla, dato del cliente, "menor"/"mayor", cómo preguntarlo)
_NUMERICAS = (
    ("radiusMilesUnder", lambda p: p.radiusMiles, "menor", "millas de radio"),
    ("driverAgeUnder", lambda p: p.drivers and p.drivers.youngestAge, "menor", "edad del conductor más joven"),
    ("cdlYearsUnder", lambda p: p.drivers and p.drivers.minCdlYears, "menor", "años de CDL"),
    ("minorOver", lambda p: p.drivers and p.drivers.maxMinorViolations36m, "mayor", "violaciones menores"),
    ("majorOver", lambda p: p.drivers and p.drivers.maxMajorViolations36m, "mayor", "violaciones mayores"),
    ("accidentsOver", lambda p: p.drivers and p.drivers.maxAccidents36m, "mayor", "accidentes"),
    ("modelYearBefore", lambda p: p.oldestModelYear, "menor", "año-modelo de la unidad más vieja"),
    ("lossFreeYearsUnder", lambda p: p.yearsWithoutLosses, "menor", "años sin pérdidas"),
)


def _peso_bajo(p: PerfilRiesgo, lim: int) -> bool | None:
    """¿Alguna unidad pesa menos de `lim` lbs? None = no se sabe."""
    if p.minGvwLbs is not None:
        return p.minGvwLbs < lim
    if p.maxGvwLbs is not None and p.maxGvwLbs < lim:
        return True
    if lim <= 26000 and p.unitTypes and set(p.unitTypes) <= {"TRACTOR"}:
        return False   # un tracto es clase 7 u 8: no hace falta preguntar su peso
    return None


def _drogas_alcohol(p: PerfilRiesgo, meses: int) -> bool | None:
    """¿Hay una violación por drogas o alcohol de hace menos de `meses`? None = no se sabe."""
    d = p.drivers
    if d and d.monthsSinceDrugAlcoholViolation is not None:
        return d.monthsSinceDrugAlcoholViolation < meses
    return False if d and d.drugAlcoholViolation is False else None


def _condiciones(r: dict, p: PerfilRiesgo, today: date) -> list[tuple[str, bool | None]]:
    """(dato, se cumple) por cada condición de la regla; None = el perfil no lo dice."""
    out: list[tuple[str, bool | None]] = []
    if r.get("underYears") is not None:
        y, new = p.yearsInBusiness, p.is_new_venture()
        if new or (y is not None and y < r["underYears"]):
            v: bool | None = True
        else:
            v = None if y is None and new is None else False
        out.append(("años en el negocio", v))
    if r.get("unitsUnder") is not None:
        out.append(("número de unidades", None if p.powerUnits is None else p.powerUnits < r["unitsUnder"]))
    if r.get("unitsOver") is not None:
        out.append(("número de unidades", None if p.powerUnits is None else p.powerUnits > r["unitsOver"]))
    if r.get("lossRatioOver") is not None:
        lr = p.lossRatioPct
        out.append(("loss ratio", None if lr is None else lr > r["lossRatioOver"]))
    if r.get("radiusMilesOver") is not None:
        mi = p.radiusMiles
        out.append(("millas de radio", None if mi is None else mi > r["radiusMilesOver"]))
    for clave, dato, sentido, nombre in _NUMERICAS:
        lim = r.get(clave)
        if lim is not None:
            v = dato(p)
            out.append((nombre, None if v is None else (v < lim if sentido == "menor" else v > lim)))
    if r.get("vehicleAgeOver") is not None:
        y = p.oldestModelYear
        out.append(("año-modelo de la unidad más vieja", None if y is None else today.year - y > r["vehicleAgeOver"]))
    if r.get("licenseClassBelow"):
        x = p.drivers.lowestLicenseClass if p.drivers else None   # A es la más alta: "C" queda por debajo de "B"
        out.append(("clase de licencia", None if x is None else x > r["licenseClassBelow"]))
    if r.get("unitsOverDrivers"):
        n = p.drivers.count if p.drivers else None
        out.append(("número de unidades y de conductores",
                    None if n is None or p.powerUnits is None else p.powerUnits > n))
    if r.get("driversOverUnits"):
        n = p.drivers.count if p.drivers else None
        out.append(("número de unidades y de conductores",
                    None if n is None or p.powerUnits is None else n > p.powerUnits))
    if r.get("driversUnder") is not None:
        n = p.drivers.count if p.drivers else None
        out.append(("número de conductores", None if n is None else n < r["driversUnder"]))
    if r.get("coverageLapse") is not None:
        x = p.coverageLapse
        out.append(("si tuvo lapso de cobertura", None if x is None else x == r["coverageLapse"]))
    if r.get("gvwUnder") is not None:
        out.append(("peso (GVW) de la unidad más liviana", _peso_bajo(p, r["gvwUnder"])))
    if r.get("drugAlcoholUnderMonths") is not None:
        out.append(("violaciones por drogas o alcohol y hace cuántos meses",
                    _drogas_alcohol(p, r["drugAlcoholUnderMonths"])))
    if r.get("drugAlcoholViolation") is not None:
        d = p.drivers
        x = d.drugAlcoholViolation if d else None
        if x is None and d and d.monthsSinceDrugAlcoholViolation is not None:
            x = True
        out.append(("violaciones por drogas o alcohol", None if x is None else x == r["drugAlcoholViolation"]))
    if r.get("ownerExcluded") is not None:
        x = p.drivers.ownerExcluded if p.drivers else None
        out.append(("si se excluye al dueño", None if x is None else x == r["ownerExcluded"]))
    if r.get("coveragesBeyond"):
        req = _canon_set(p.requestedCoverages)
        out.append(("coberturas que busca", None if not req else bool(req - _canon_set(r["coveragesBeyond"]))))
    if r.get("interstate") is not None:
        out.append(("si cruza estados", None if p.interstate is None else p.interstate == r["interstate"]))
    if r.get("limitedRadius"):
        if p.interstate is False or p.radius in ("LOCAL", "INTERMEDIATE"):
            v = True
        else:
            v = None if p.radius is None and p.interstate is None else False
        out.append(("radio de operación", v))
    if r.get("ownerDrives") is not None:
        d = p.drivers.ownerDrives if p.drivers else None
        out.append(("si el dueño maneja", None if d is None else d == r["ownerDrives"]))
    salvo = r.get("unless") or {}
    if any(salvo.get(k) for k in _SENALES) and not _coincide(salvo, p):
        # sin el dato que activaría la excepción no se puede saber si la regla aplica
        claves = ["operationTypes"] if salvo.get("operationTypes") else [k for k in _SENALES if salvo.get(k)]
        if not any(getattr(p, k) for k in claves):
            out.append(("operación / unidad", None))
    if any(r.get(k) for k in _SENALES):
        if _coincide(r, p):
            v = True
        else:
            v = False if any(getattr(p, k) for k in _SENALES) else None
        out.append(("operación / carga / unidad", v))
    return out


def _condicionales(pf, p: PerfilRiesgo, cubiertas: list[str], no: list[str], today: date, H: _H) -> None:
    for r in pf.get("conditionalRules") or []:
        if r.get("states") and p.state not in r["states"]:
            continue
        if r.get("unless") and _coincide(r["unless"], p):
            continue
        conds = _condiciones(r, p, today)
        # si la regla es de cierta operación/carga y no sabemos cuál es la del cliente, y además
        # depende de un número que tampoco aplica, no hay nada que preguntar
        if r.get("unitsOver") is not None and any(r.get(k) for k in _SENALES) \
                and not any(getattr(p, k) for k in _SENALES):
            continue
        if (r.get("lossRatioOver") is not None or r.get("radiusMilesOver") is not None) \
                and any(v is None for _, v in conds):
            continue  # topes de un tipo de operación: solo se aplican con el dato a la vista
        if any(v is False for _, v in conds):
            continue
        quita = r.get("removesCoverages") or []
        if quita and p.requestedCoverages and not _canon_set(quita) & _canon_set(cubiertas):
            continue  # el cliente no pide lo que la regla quita
        nota = r.get("note") or "regla condicional"
        faltan = [dato for dato, v in conds if v is None]
        if faltan:
            H.falta("regla", f"{nota}; confirmar {', '.join(faltan)}")
        elif quita:
            for c in [c for c in cubiertas if _canon(c) in _canon_set(quita)]:
                cubiertas.remove(c)
                no.append(c)
            if p.requestedCoverages and not cubiertas:
                H.excl("coberturas", nota)
            else:
                H.cbc("coberturas", nota)
        elif r["effect"] == "excluded":
            H.excl("regla", nota)
        else:
            H.cbc("regla", nota)


def _vehiculos(pf, p: PerfilRiesgo, today: date, H: _H) -> None:
    va = pf.get("vehicleAge") or {}
    if va.get("maxYears") is not None or va.get("minModelYear") is not None:
        if p.oldestModelYear is None:
            lim = [f"edad máx {va['maxYears']} años" if va.get("maxYears") is not None else "",
                   f"modelo mín {va['minModelYear']}" if va.get("minModelYear") is not None else ""]
            H.falta("vehículos", f"Unidades: {' / '.join(x for x in lim if x)}; confirmar año de la unidad más vieja")
        else:
            age = today.year - p.oldestModelYear
            if va.get("maxYears") is not None and age > va["maxYears"]:
                H.excl("vehículos", f"Edad máxima {va['maxYears']} años (la más vieja tiene {age})")
            elif va.get("reviewOverYears") is not None and age > va["reviewOverYears"]:
                H.cbc("vehículos", f"Con más de {va['reviewOverYears']} años (la más vieja tiene {age}) "
                                   "lo revisa el underwriter")
            if va.get("minModelYear") is not None and p.oldestModelYear < va["minModelYear"]:
                H.excl("vehículos", f"Modelo mínimo {va['minModelYear']} (tiene {p.oldestModelYear})")
    g = pf.get("gvwLbs") or {}
    if p.maxGvwLbs is not None:
        if g.get("max") is not None and p.maxGvwLbs > g["max"]:
            H.excl("vehículos", f"GVW máximo {g['max']} lbs")
        if g.get("min") is not None and p.maxGvwLbs < g["min"]:
            H.excl("vehículos", f"GVW mínimo {g['min']} lbs")
    elif g.get("max") is not None or g.get("min") is not None:
        H.falta("vehículos", f"Restringe GVW ({g.get('min') or 0}–{g.get('max') or '∞'} lbs); confirmar")
    mx = pf.get("annualMileagePerUnitMax")
    if mx is not None:
        if p.annualMileagePerUnit is None:
            H.falta("vehículos", f"Máximo {mx} millas/año por unidad; confirmar")
        elif p.annualMileagePerUnit > mx:
            H.excl("vehículos", f"Máximo {mx} millas/año por unidad (tiene {p.annualMileagePerUnit})")


def _perdidas(pf, p: PerfilRiesgo, H: _H) -> None:
    lh = pf.get("lossHistory") or {}
    lr, nl = lh.get("lossRatioMaxPct"), lh.get("noLossesYears")
    if lr is not None:
        if p.lossRatioPct is None:
            H.falta("pérdidas", f"Loss ratio máximo {lr}%; confirmar loss runs")
        elif p.lossRatioPct > lr:
            H.cbc("pérdidas", f"Loss ratio máximo {lr}% (tiene {p.lossRatioPct:g}%); verificar si aplica a su operación")
    if nl is not None:
        if p.yearsWithoutLosses is None:
            H.falta("pérdidas", f"Pide {nl} años sin pérdidas (según operación); confirmar")
        elif p.yearsWithoutLosses < nl:
            H.cbc("pérdidas", f"Pide {nl} años sin pérdidas (tiene {p.yearsWithoutLosses:g}); verificar si aplica a su operación")


# MTC (motor truck cargo) y "cargo" son la misma cobertura: el vendedor dice "cargo" y los
# guidelines casi siempre dicen MTC. EXCESS_CARGO y CONTINGENT_CARGO son otra cosa.
_SINONIMOS = {"CARGO": "MTC"}


def _canon(c: str) -> str:
    return _SINONIMOS.get(c, c)


def _canon_set(xs) -> set[str]:
    return {_canon(x) for x in xs or []}


def _coberturas(pf, p: PerfilRiesgo, H: _H) -> tuple[list[str], list[str]]:
    cov = pf.get("coverages") or {}
    offered, notoff = _canon_set(cov.get("offered")), _canon_set(cov.get("notOffered"))
    req = list(dict.fromkeys(p.requestedCoverages))   # con el nombre que usó el vendedor
    if not req:
        return [], []
    if not offered:
        no = [c for c in req if _canon(c) in notoff]
        if no and len(no) == len(req):
            H.excl("coberturas", f"No ofrece {_ls(no)}")
        else:
            H.silencio("coberturas", "No hay lista de coberturas ofrecidas")
        return [], no
    cubiertas = [c for c in req if _canon(c) in offered and _canon(c) not in notoff]
    no = [c for c in req if c not in cubiertas]
    if not cubiertas:
        H.excl("coberturas", f"No ofrece ninguna de las pedidas; ofrece: {_ls(offered)}")
    if cov.get("monolineAllowed") is False and len(req) == 1:
        H.cbc("coberturas", "No acepta monoline (una sola cobertura)")
    if len(req) == 1 and _canon(req[0]) in _canon_set(cov.get("monolineNotAllowed")):
        H.excl("coberturas", f"{req[0]} no se vende como única cobertura")
    pedidas = _canon_set(req)
    for r in cov.get("requiresWith") or []:
        if _canon(r["coverage"]) in pedidas & offered and _canon(r["needs"]) not in pedidas:
            H.cbc("coberturas", f"{r['coverage']} debe cotizarse junto con {r['needs']}: agregar {r['needs']}")
    for r in cov.get("review") or []:
        if _canon(r["coverage"]) in pedidas & offered:
            H.cbc("coberturas", r["note"])
    return cubiertas, no


def _contratos(pf, p: PerfilRiesgo, H: _H) -> None:
    ac = pf.get("additionalContracts") or {}
    offered, notoff = set(ac.get("offered") or []), set(ac.get("notOffered") or [])
    b_ok, b_no = set(ac.get("blanketOffered") or []), set(ac.get("blanketNotOffered") or [])
    for t in dict.fromkeys(p.additionalContracts):
        if t in notoff:
            H.excl("contratos", f"No ofrece {t}")
        elif t not in offered and t not in b_ok:
            H.silencio("contratos", f"{t} no aparece en los guidelines")
    for t in dict.fromkeys(p.blanketContracts):
        if t in b_no or t in notoff:
            H.excl("contratos", f"No emite {t} blanket" + (" (sí individual)" if t in offered else ""))
        elif t not in b_ok:
            H.silencio("contratos", f"No dicen si emiten {t} blanket")


_DRIVER_LIMITS = (  # (campo prefilter, campo perfil, comparador, texto)
    ("minAge", "youngestAge", lambda c, lim: c < lim, "Edad mínima {lim} (conductor más joven: {c})"),
    ("maxAge", "oldestAge", lambda c, lim: c > lim, "Edad máxima {lim} (conductor mayor: {c})"),
    ("minCdlYears", "minCdlYears", lambda c, lim: c < lim, "Mínimo {lim} años de CDL (tiene {c:g})"),
    ("maxMinor36m", "maxMinorViolations36m", lambda c, lim: c > lim, "Máximo {lim} violaciones menores 36m (tiene {c})"),
    ("maxMajor36m", "maxMajorViolations36m", lambda c, lim: c > lim, "Máximo {lim} violaciones mayores 36m (tiene {c})"),
    ("maxAccidents36m", "maxAccidents36m", lambda c, lim: c > lim, "Máximo {lim} accidentes 36m (tiene {c})"),
)


def _disposicion(disp: str, has: bool | None, pct: float | None, max_pct, que: str, H: _H) -> None:
    if has and max_pct is not None and pct is not None and pct > max_pct:
        H.excl("conductores", f"Máximo {max_pct}% de {que} (tiene {pct:g}%)")
        return
    if disp in (None, "not_applicable", "accepted", "preferred"):
        if has and max_pct is not None and pct is None:
            H.falta("conductores", f"Máximo {max_pct}% de {que}; confirmar porcentaje")
        return
    if has is None:
        H.falta("conductores", f"{que}: {disp}; confirmar si hay")
    elif has:
        if disp in ("excluded", "suspended"):
            H.excl("conductores", f"No acepta {que}")
        elif disp == "accepted_without_coverage":
            H.cbc("conductores", f"{que}: se agregan pero sin cobertura de claims")
        else:
            H.cbc("conductores", f"{que}: caso por caso")


def _conductores(pf, p: PerfilRiesgo, H: _H) -> None:
    d = pf.get("drivers") or {}
    c = p.drivers
    restr = [k for k, v in d.items() if v not in (None, False, "not_applicable")]
    if c is None:
        if restr:
            H.falta("conductores", f"Restringe conductores ({_ls(restr)}); confirmar datos de conductores")
        return
    for pf_key, c_key, bad, txt in _DRIVER_LIMITS:
        lim, val = d.get(pf_key), getattr(c, c_key)
        if lim is None:
            continue
        if val is None:
            H.falta("conductores", txt.split(" (")[0].format(lim=lim) + "; confirmar")
        elif bad(val, lim):
            H.excl("conductores", txt.format(lim=lim, c=val))
    for clave, valor, bajo, texto in (
            ("reviewUnderAge", c.youngestAge, True, "conductor de menos de {lim} años"),
            ("reviewOverAge", c.oldestAge, False, "conductor de más de {lim} años"),
            ("reviewUnderCdlYears", c.minCdlYears, True, "conductor con menos de {lim} años de CDL")):
        lim = d.get(clave)
        if lim is not None and valor is not None and (valor < lim if bajo else valor > lim):
            H.cbc("conductores", f"Lo revisa el underwriter: {texto.format(lim=lim)}")
    mx_has = c.mexicanLicense if c.mexicanLicense is not None else (
        c.mexicanLicensePct > 0 if c.mexicanLicensePct is not None else None)
    in_has = c.internationalLicense if c.internationalLicense is not None else (
        c.internationalLicensePct > 0 if c.internationalLicensePct is not None else None)
    mexican = d.get("mexican")
    if d.get("mexicanStates"):
        mexican = ("accepted_without_coverage" if p.state in (d.get("mexicanNoCoverageStates") or [])
                   else "accepted" if p.state in d["mexicanStates"] else "excluded")
    _disposicion(mexican, mx_has, c.mexicanLicensePct, d.get("maxMexicanPct"), "licencias mexicanas", H)
    _disposicion(d.get("international"), in_has, c.internationalLicensePct, d.get("maxInternationalPct"),
                 "licencias internacionales", H)
    _disposicion(d.get("outOfStateLicense"), c.outOfStateLicense, None, None, "licencias de otro estado", H)
    if d.get("ownerMustDrive"):
        if c.ownerDrives is False:
            H.excl("conductores", "El dueño debe manejar")
        elif c.ownerDrives is None:
            H.falta("conductores", "El dueño debe manejar; confirmar")
    if c.ownerExcluded and d.get("ownerExcludable") in ("excluded", "case_by_case"):
        _disposicion(d["ownerExcludable"], True, None, None, "excluir al dueño", H)


# ---------------------------------------------------------------- silencios

# Nombres distintos para lo mismo (confirmado por la agencia): deben dar el mismo resultado.
_NOMBRES_SINONIMOS = {
    "unitTypes": {"BOX_TRUCK": "STRAIGHT_TRUCK"},
    "commodities": {"DSG": "SAND_GRAVEL", "DIRT": "SAND_GRAVEL"},   # tierra, arena y grava
}
# Lo mismo escrito como mercancía o como tipo de operación: (commodity, operationType)
_CARGA_Y_OPERACION = (("SAND_GRAVEL", "SAND_GRAVEL"), ("TIMBER_LOGS", "LOGGING"))   # troncos en bruto = logging; lumber no


def _unificar_nombres(x, clave: str = ""):
    """Copia de la ficha (o del perfil) con un solo nombre en sus listas `unitTypes` y `commodities`."""
    if isinstance(x, dict):
        dentro_de_lista = clave in _NOMBRES_SINONIMOS
        return {k: _unificar_nombres(v, clave if dentro_de_lista else k) for k, v in x.items()}
    if isinstance(x, list):
        nombres = _NOMBRES_SINONIMOS.get(clave)
        if nombres:
            return list(dict.fromkeys(nombres.get(v, v) for v in x))
        return [_unificar_nombres(v, clave) for v in x]
    return x


def _ficha_nombra(pf, clave: str, nombre: str) -> bool:
    lista = pf.get(clave) or {}
    if any(nombre in (lista.get(c) or []) for c in ("accepted", "excluded", "caseByCase")):
        return True
    grupos = [pf.get("requiresAny") or {}]
    for r in pf.get("conditionalRules") or []:
        grupos += [r, r.get("unless") or {}]
    return any(nombre in (g.get(clave) or []) for g in grupos)


def _completar_perfil(pf, p: PerfilRiesgo) -> PerfilRiesgo:
    """Añade el otro nombre (mercancía ↔ operación) cuando la ficha habla usando ese nombre."""
    cargas, ops = list(p.commodities), list(p.operationTypes)
    for carga, op in _CARGA_Y_OPERACION:
        if carga in p.commodities and op not in ops and _ficha_nombra(pf, "operationTypes", op):
            ops.append(op)
        if op in p.operationTypes and carga not in cargas and _ficha_nombra(pf, "commodities", carga):
            cargas.append(carga)
    return p.model_copy(update={"commodities": cargas, "operationTypes": ops})


def _rasgo(op="", carga="", unidad="", trailer="") -> dict[str, set[str]]:
    return {"operationTypes": set(op.split()), "commodities": set(carga.split()),
            "unitTypes": set(unidad.split()), "trailerTypes": set(trailer.split())}


# Rasgos del cliente que suelen descalificar. Cada uno agrupa los valores que hablan de lo mismo.
_RASGOS = {
    "hotshot": _rasgo(op="HOTSHOT", unidad="HOTSHOT_RIG"),
    "dumps / arena y grava": _rasgo(op="DUMP SAND_GRAVEL FRAC_SAND", carga="SAND_GRAVEL FRAC_SAND STONE DIRT",
                                    unidad="DUMP_TRUCK BELLY_DUMP", trailer="BELLY_DUMP"),
    "auto hauler": _rasgo(op="AUTO_HAULER", carga="AUTOS_NEW AUTOS_USED AUTOS_SCRAP"),
    "mudanzas": _rasgo(op="HOUSEHOLD_GOODS", carga="HOUSEHOLD_GOODS"),
    "materiales peligrosos / combustible": _rasgo(
        op="HAZMAT FUEL_HAULING", carga="HAZMAT CHEMICALS EXPLOSIVES FUEL DIESEL PROPANE BULK_GASES PETROLEUM"),
    "pasajeros": _rasgo(op="PASSENGERS PUBLIC_AUTO BUSES CHARTER_BUS SCHOOL_BUS NEMT", unidad="BUS"),
    "grúas": _rasgo(op="TOWING REPOSSESSION", unidad="TOW_FLATBED TOW_ROLLBACK TOW_HOOK_CHAIN TOW_TILT_BED WRECKER"),
    "ganado": _rasgo(op="LIVESTOCK", carga="LIVESTOCK"),
    "madera / logging": _rasgo(op="LOGGING", carga="TIMBER_LOGS PULPWOOD"),
    "carga sobredimensionada": _rasgo(op="OVERSIZE_OVERWEIGHT", carga="OVERSIZE_OVERWEIGHT"),
    "casas móviles": _rasgo(op="MOBILE_HOME", carga="MOBILE_HOMES", unidad="MOBILE_HOME_TOTTER"),
    "basura / escombros": _rasgo(op="GARBAGE_WASTE CONSTRUCTION_DEBRIS", carga="GARBAGE_REFUSE DEBRIS"),
    "oilfield": _rasgo(op="OILFIELD FRACKING"),
    "reparto / última milla": _rasgo(op="AMAZON_DELIVERY LAST_MILE COURIER APP_BASED", carga="AMAZON_PACKAGES"),
    "box / straight trucks": _rasgo(unidad="STRAIGHT_TRUCK"),
    "pickups": _rasgo(unidad="PICKUP DUALLY"),
    "cargo vans": _rasgo(unidad="CARGO_VAN"),
    "RVs": _rasgo(op="RV_TRAVEL_TRAILER", carga="RV_TRAVEL_TRAILER"),
}


def _menciona(pf, p: PerfilRiesgo, rasgo: dict[str, set[str]]) -> bool:
    """¿Los guidelines dicen algo sobre este rasgo que aplique a ESTE cliente?"""
    for k in _SENALES:
        lista = pf.get(k) or {}
        if rasgo[k] & {x for c in ("accepted", "excluded", "caseByCase") for x in lista.get(c) or []}:
            return True
    req = pf.get("requiresAny") or {}
    if any(rasgo[k] & set(req.get(k) or []) for k in _SENALES):
        return True
    for r in pf.get("conditionalRules") or []:
        if r.get("states") and p.state not in r["states"]:
            continue
        if not any(rasgo[k] & set((r.get(k) or []) + ((r.get("unless") or {}).get(k) or [])) for k in _SENALES):
            continue
        # una regla de new venture no dice nada sobre un negocio establecido
        if r.get("underYears") is not None:
            y = p.yearsInBusiness
            if not (p.is_new_venture() or (y is not None and y < r["underYears"])):
                continue
        return True
    return False


def _silencios(pf, p: PerfilRiesgo, H: _H) -> None:
    ya = {h.campo for h in H if h.tipo == "sin_especificar"}
    if not ya & {"operación", "commodities", "tipos de unidad", "tipos de trailer"}:
        mudos = [nombre for nombre, rasgo in _RASGOS.items()
                 if any(rasgo[k] & set(getattr(p, k)) for k in _SENALES) and not _menciona(pf, p, rasgo)]
        if mudos:
            H.silencio("apetito", f"Los guidelines no dicen nada sobre: {', '.join(mudos)}")
    c, d = p.drivers, pf.get("drivers") or {}
    if c is None:
        return
    mx = c.mexicanLicense or bool(c.mexicanLicensePct)
    if mx and d.get("mexican") in (None, "not_applicable") and not d.get("mexicanStates") \
            and not d.get("usLicenseRequired"):
        H.silencio("conductores", "Los guidelines no dicen si aceptan licencias mexicanas")
    intl = c.internationalLicense or bool(c.internationalLicensePct)
    if intl and d.get("international") in (None, "not_applicable") and not d.get("usLicenseRequired"):
        H.silencio("conductores", "Los guidelines no dicen si aceptan licencias internacionales")


# ---------------------------------------------------------------- evaluación

def evaluar(market: dict[str, Any], perfil: PerfilRiesgo, carrier_licensed_states: list[str] | None = None,
            today: date | None = None) -> Evaluacion:
    pf = _unificar_nombres(market.get("prefilter") or {})
    perfil = perfil.model_copy(update=_unificar_nombres(
        {"unitTypes": list(perfil.unitTypes), "commodities": list(perfil.commodities)}))
    today = today or date.today()
    variantes = [v for v in pf.get("stateVariants") or [] if perfil.state in (v.get("states") or [])]
    for v in variantes:
        pf = {**pf, **(v.get("replace") or {})}
    perfil = _completar_perfil(pf, perfil)
    state_rules = [r for r in pf.get("stateRules") or [] if perfil.state in (r.get("states") or [])]
    H = _H()
    _estados(pf, perfil, carrier_licensed_states or [], H)
    _geografia(pf, perfil, H)
    _experiencia(pf, perfil, state_rules, H)
    _tamano(pf, perfil, state_rules, H)
    _radio(pf, perfil, H)
    _operacion(pf, perfil, H)
    _requisitos(pf, perfil, H)
    _lista(pf.get("commodities"), perfil.commodities, "commodities", H)
    _lista(pf.get("unitTypes"), perfil.unitTypes, "tipos de unidad", H)
    _lista(pf.get("trailerTypes"), perfil.trailerTypes, "tipos de trailer", H)
    _vehiculos(pf, perfil, today, H)
    _perdidas(pf, perfil, H)
    cubiertas, no = _coberturas(pf, perfil, H)
    _condicionales(pf, perfil, cubiertas, no, today, H)
    _contratos(pf, perfil, H)
    _conductores(pf, perfil, H)
    _silencios(pf, perfil, H)
    for v in variantes:
        mudos = sorted({x for k, xs in (v.get("notDocumented") or {}).items()
                        for x in set(xs) & set(getattr(perfil, k))})
        if mudos:
            H.silencio("estado", f"{', '.join(mudos)}: {v['note']}")

    tipos = {h.tipo for h in H}
    cov = pf.get("coverages") or {}
    sin_coberturas = not cov.get("offered") and not cov.get("notOffered")
    estado: Estado = ("descartado" if "excluye" in tipos
                      else "alternativo" if sin_coberturas or "sin_especificar" in tipos
                      else "revisar" if "caso_por_caso" in tipos else "elegible")
    notas = [x["note"] for x in state_rules + variantes if x.get("note")]
    return Evaluacion(estado, list(H), cubiertas, no, notas)
