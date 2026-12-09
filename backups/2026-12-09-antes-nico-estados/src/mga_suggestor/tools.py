"""Lógica de las tools, independiente del transporte MCP (se prueba sin servidor ni Mongo)."""
from __future__ import annotations

from datetime import date
from typing import Any

from .catalog import META_SET_FIELDS, Catalog
from .matching import evaluar
from .profile import PerfilRiesgo

PRECEDENCIA = ("Los sets van de lo general a lo específico (MGA general → carrier → programa). Un set "
               "posterior manda sobre el anterior dentro de su alcance; las exclusiones se suman; las "
               "condiciones por estado o paquete se agregan a la regla general, no la contradicen.")


CONSULTAR_QC = ("Si un guideline resulta confuso o contradictorio, o no hay certeza de que el filtro sea "
                "correcto, sugiere al vendedor comparar contra la lista de Guidelines o consultar con un "
                "asesor del departamento de QC.")


AVISO_ALTERNATIVOS = ("Hay {n} markets alternativos que quizá puedan cotizar este riesgo, pero sus guidelines "
                      "no especifican algo que podría descartarlo. Conviene leer los guidelines y evaluar "
                      "manualmente, o consultar con un Analista del departamento de QC.")


FUERA_DE_LICENCIA = ("La agencia no tiene licencia para vender en {state}: no se puede cotizar este riesgo "
                     "con ningún market.")


_NO_INFO = (None, "", "not_applicable", "unknown")


def documented(v: Any) -> bool:
    """¿Tiene algún dato real? Los objetos que solo traen defaults de Mongoose (listas vacías,
    'not_applicable', 'unknown', null) no cuentan como documentados."""
    if isinstance(v, dict):
        return any(documented(x) for x in v.values())
    if isinstance(v, list):
        return any(documented(x) for x in v)
    if isinstance(v, bool):
        return v
    return v not in _NO_INFO


def _strip_raw(v: Any) -> Any:
    if isinstance(v, dict):
        return {k: _strip_raw(x) for k, x in v.items() if k != "raw"}
    if isinstance(v, list):
        return [_strip_raw(x) for x in v]
    return v


def _ident(cat: Catalog, m: dict) -> dict[str, Any]:
    return {
        "market": m["slug"],
        "nombre": m.get("displayName"),
        "mga": cat.org_name(m.get("mga")),
        "carrier": cat.org_name(m.get("carrier")),
        "programa": (m.get("program") or {}).get("name"),
        "directo": bool(m.get("isDirect")),
    }


# ---------------------------------------------------------------- buscar_mercados

def buscar_mercados(cat: Catalog, perfil: PerfilRiesgo, incluir_descartados: bool = True,
                    today: date | None = None, incluir_alternativos: bool = False) -> dict[str, Any]:
    grupos: dict[str, list] = {"elegible": [], "revisar": [], "alternativo": [], "descartado": []}
    agencia = cat.agency_states()
    if agencia and perfil.state not in agencia:
        return {
            "perfilUsado": perfil.model_dump(exclude_none=True, exclude_defaults=True) | {"state": perfil.state},
            "faltantesCriticos": perfil.missing_critical(),
            "fueraDeLicencia": FUERA_DE_LICENCIA.format(state=perfil.state),
            "resumen": {k: 0 for k in grupos},
            "elegibles": [], "revisar": [], "alternativos": {"cantidad": 0}, "descartados": [],
        }
    for m in cat.markets:
        if m.get("status", "active") != "active":
            continue
        carrier = cat.orgs.get(m.get("carrier")) or {}
        ev = evaluar(m, perfil, carrier.get("licensedStates") or agencia, today)
        if ev.estado == "descartado":
            grupos["descartado"].append({"market": m["slug"], "nombre": m.get("displayName"),
                                         "motivos": ev.de("excluye")})
            continue
        pf = m.get("prefilter") or {}
        if ev.estado == "alternativo":
            grupos["alternativo"].append({
                **_ident(cat, m),
                "noEspecificado": ev.de("sin_especificar") or ["[coberturas] No hay coberturas documentadas"],
                "casoPorCaso": ev.de("caso_por_caso"),
                "guidelineSets": [cat.plain(i) for i in m.get("guidelineSets", [])],
            })
            continue
        grupos[ev.estado].append({
            **_ident(cat, m),
            "amBestRating": m.get("amBestRating"),
            "admittedStatus": m.get("admittedStatus"),
            "coberturasCubiertas": ev.coberturasCubiertas,
            "coberturasNoOfrecidas": ev.coberturasNoOfrecidas,
            "casoPorCaso": ev.de("caso_por_caso"),
            "faltaConfirmar": ev.de("falta_dato"),
            "notasEstado": ev.notasEstado,
            "alertas": pf.get("reviewFlags") or [],
            "datosEnRevision": (m.get("reviewNotes") or []) if m.get("needsReview") else [],
            "guidelineSets": [cat.plain(i) for i in m.get("guidelineSets", [])],
        })
    order = lambda c: (-len(c["coberturasCubiertas"]), len(c["casoPorCaso"]), len(c["faltaConfirmar"]), c["market"])
    grupos["elegible"].sort(key=order)
    grupos["revisar"].sort(key=order)

    faltantes = perfil.missing_critical()
    alternativos: dict[str, Any] = {"cantidad": len(grupos["alternativo"])}
    if grupos["alternativo"]:
        alternativos["aviso"] = AVISO_ALTERNATIVOS.format(n=len(grupos["alternativo"]))
        if incluir_alternativos:
            alternativos["markets"] = sorted(grupos["alternativo"],
                                             key=lambda c: (len(c["noEspecificado"]), c["market"]))
    con_dudas = any(c["casoPorCaso"] or c["datosEnRevision"] for c in grupos["elegible"] + grupos["revisar"])
    out: dict[str, Any] = {
        "perfilUsado": perfil.model_dump(exclude_none=True, exclude_defaults=True) | {"state": perfil.state},
        "faltantesCriticos": faltantes,
        "resumen": {k: len(v) for k, v in grupos.items()},
        "elegibles": grupos["elegible"],
        "revisar": grupos["revisar"],
        "alternativos": alternativos,
        "comoLeer": ("Prefiltro determinista sobre markets.prefilter. 'elegibles' no chocan con ninguna regla "
                     "conocida (pueden tener 'faltaConfirmar'); 'revisar' se pueden cotizar sujetos a una "
                     "condición o al underwriter; 'alternativos' son markets cuyos guidelines no especifican "
                     "algo que podría descartar al cliente: NO son opciones, di cuántos hay y lista sus "
                     "nombres solo si el vendedor lo pide (incluir_alternativos=true); 'descartados' chocan "
                     "con una regla clara. Antes de recomendar, confirma con obtener_guidelines y cita el "
                     "texto (raw)."),
    }
    if con_dudas:
        out["siHayDudas"] = CONSULTAR_QC
    if faltantes:
        out["advertencia"] = ("Faltan datos críticos: " + "; ".join(faltantes) +
                              ". Sin ellos casi nada se puede descartar; pídelos al vendedor.")
    if incluir_descartados:
        out["descartados"] = grupos["descartado"]
    return out


# ---------------------------------------------------------------- guidelines

def obtener_guidelines(cat: Catalog, market: str, categorias: list[str] | None = None,
                       incluir_raw: bool = True) -> dict[str, Any]:
    m = cat.market(market)
    sets = []
    for s in cat.chain(m):
        contenido = {k: v for k, v in s.items()
                     if k not in META_SET_FIELDS and (not categorias or k in categorias) and documented(v)}
        if not incluir_raw:
            contenido = _strip_raw(contenido)
        sets.append({
            "set": s["slug"], "alcance": s.get("scope"), "nombre": s.get("displayName"),
            "programa": (s.get("program") or {}).get("name"),
            "capturado": cat.plain(s.get("capturedAt")), "version": s.get("sourceVersion"),
            "enRevision": s.get("reviewNotes") if s.get("needsReview") else [],
            "contenido": cat.plain(contenido),
        })
    return {**_ident(cat, m), "precedencia": PRECEDENCIA, "sets": sets}


def consultar_endosos(cat: Catalog, market: str, tipo: str | None = None) -> dict[str, Any]:
    m = cat.market(market)
    por_set = []
    for s in cat.chain(m):
        e = s.get("endorsements")
        if not documented(e):
            continue
        e = cat.plain(e)
        if tipo:
            e["rules"] = [r for r in e.get("rules") or [] if r.get("type") in (tipo, "GENERAL")]
        por_set.append({"set": s["slug"], "alcance": s.get("scope"), "endosos": e})
    out = {**_ident(cat, m), "precedencia": PRECEDENCIA, "porSet": por_set}
    if not por_set:
        out["aviso"] = "Los guidelines de este market no documentan endosos. No asumas reglas: consúltalo con la MGA."
    return out


def consultar_contratos_adicionales(cat: Catalog, market: str, tipo: str | None = None) -> dict[str, Any]:
    m = cat.market(market)
    por_set = []
    for s in cat.chain(m):
        items = ((s.get("additionalContracts") or {}).get("items")) or []
        if tipo:
            items = [i for i in items if i.get("type") == tipo]
        if items:
            por_set.append({"set": s["slug"], "alcance": s.get("scope"), "items": cat.plain(items)})
    resumen = cat.plain(((m.get("prefilter") or {}).get("additionalContracts")) or {})
    out = {**_ident(cat, m), "resumen": resumen, "precedencia": PRECEDENCIA, "porSet": por_set}
    if not por_set:
        out["aviso"] = (f"Los guidelines no mencionan {tipo or 'contratos adicionales'} para este market. "
                        "Que no se mencione no significa que no se ofrezca: confirmar con la MGA.")
    return out


# ---------------------------------------------------------------- catálogo

def listar_mercados(cat: Catalog, mga: str | None = None, carrier: str | None = None,
                    estado: str | None = None) -> dict[str, Any]:
    mga_id = cat.org(mga)["_id"] if mga else None
    carrier_id = cat.org(carrier)["_id"] if carrier else None
    out = []
    for m in cat.markets:
        if mga_id and m.get("mga") != mga_id or carrier_id and m.get("carrier") != carrier_id:
            continue
        pf = m.get("prefilter") or {}
        excluidos = pf.get("excludedStates") or []
        if estado and (estado in excluidos or
                       pf.get("statesMode") != "all_licensed" and estado not in (pf.get("states") or [])):
            continue
        out.append({**_ident(cat, m), "estatus": m.get("status"),
                    "estados": "donde la agencia tiene licencia" + (f" (excepto {', '.join(excluidos)})" if excluidos else "")
                    if pf.get("statesMode") == "all_licensed"
                    else pf.get("states") or []})
    return {"total": len(out), "markets": out}


def consultar_organizacion(cat: Catalog, slug: str) -> dict[str, Any]:
    o = cat.org(slug)
    rel = [{"market": m["slug"], "nombre": m.get("displayName"),
            "rol": "mga" if m.get("mga") == o["_id"] else "carrier"}
           for m in cat.markets if o["_id"] in (m.get("mga"), m.get("carrier"))]
    return {**cat.plain(o), "markets": rel}
