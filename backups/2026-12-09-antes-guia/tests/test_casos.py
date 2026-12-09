"""Los 20 casos de cotización de `pruebas/casos.py` como pruebas automáticas (sin Mongo).

Mide el prefiltro con el perfil ideal de cada caso, contra la clave de respuestas del script:

- `ok`: markets que podrían cotizar. Ninguno puede salir descartado (exigido). Desde la regla de
  "información no especificada" (2026-12-09) algunos salen como *alternativos*: se cuentan, no se listan.
- `no`: markets que NO se deben recomendar (y, en los casos sin market, cualquiera que aparezca).
  Hoy el buscador muestra algunos de más. Esas brechas están en `BRECHAS_CONOCIDAS` y funcionan
  como un trinquete: una brecha NUEVA hace fallar la prueba, y corregir una existente también
  (para obligarte a quitarla de la lista y que no vuelva).
"""
from __future__ import annotations

import importlib.util
from datetime import date
from pathlib import Path

import pytest

from mga_suggestor import tools
from mga_suggestor.catalog import Catalog
from mga_suggestor.loader.plan import build_plan, materialize
from mga_suggestor.paths import official_dir
from mga_suggestor.profile import PerfilRiesgo

CASOS_PY = Path(__file__).resolve().parents[2] / "pruebas" / "casos.py"
if not CASOS_PY.exists():
    pytest.skip("falta pruebas/casos.py", allow_module_level=True)
_spec = importlib.util.spec_from_file_location("casos_cotizacion", CASOS_PY)
casos = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(casos)

CON_PERFIL = [c for c in casos.CASOS if c["perfil"] is not None]

# La clave de pruebas/casos.py es anterior a las decisiones de la agencia (2026-12-09,
# guidelines/docs/10). Estos markets SÍ deben verse ahora, aunque la clave los marque como "no".
_NV = "D1: RPS acepta new ventures bajo revisión"
_NAV = "D18 + D1: Navigators sale siempre a revisión, con su prima mínima"
DECIDIDO: dict[str, dict[str, str]] = {
    "A01": {"rps-nico-tx": "D11: rps_5 es un aviso de competitividad, no restringe"},
    "A02": {s: _NV for s in ("rps-berkley-environmental", "rps-century-surety", "rps-intact",
                             "rps-lloyds-decus", "rps-nirvana", "rps-travelers")} | {"rps-navigators": _NAV},
    "A04": {"rps-navigators": _NAV},
    "A06": {"rps-nico-tx": "D11"},
    "A07": {"progressive-direct": "D3: hasta 40 unidades completas (cada una con su trailer)"},
    "A09": {"rps-navigators": _NAV},
    "N01": {"rps-duel": _NV},
    "N02": {"rps-duel": _NV},
    "N03": {"rps-navigators": _NAV},
    "N04": {"rps-navigators": _NAV},
    "N05": {"rps-duel": _NV},
    "N07": {"rps-navigators": _NAV},
    "N08": {"rps-navigators": _NAV},
    "N09": {"rps-navigators": _NAV, "rps-nirvana": _NV},
}

# Brechas conocidas del prefiltro (market que se muestra de más) por caso. Vacíalas poco a poco.
BRECHAS_CONOCIDAS: dict[str, set[str]] = {
    "A01": {"rps-duel"},
    "A07": {"rps-distressed-auto"},
    "A10": {"amwins-canal", "amwins-canal-test-drive"},
    "N09": {"amwins-canal", "amwins-canal-test-drive"},
}


@pytest.fixture(scope="module")
def cat() -> Catalog:
    return Catalog.from_docs(materialize(build_plan(sorted(official_dir().glob("*.json"))), {}))


def _buscar(cat: Catalog, perfil: dict, hoy: date = date(2026, 12, 9)) -> dict[str, dict[str, dict]]:
    r = tools.buscar_mercados(cat, PerfilRiesgo(**perfil), True, hoy, incluir_alternativos=True)
    grupos = {"elegible": r["elegibles"], "revisar": r["revisar"],
              "alternativo": r["alternativos"].get("markets", []), "descartado": r["descartados"]}
    return {g: {x["market"]: x for x in xs} for g, xs in grupos.items()}


def _visibles(cat: Catalog, caso: dict) -> set[str]:
    """Lo que se le ofrece al vendedor como opción (los alternativos no cuentan)."""
    g = _buscar(cat, caso["perfil"], casos.HOY)
    return set(g["elegible"]) | set(g["revisar"])


def test_la_clave_de_respuestas_apunta_a_markets_reales(cat):
    slugs = {m["slug"] for m in cat.markets}
    for c in casos.CASOS:
        assert set(c.get("ok", []) + c.get("no", [])) <= slugs, c["id"]


@pytest.mark.parametrize("caso", [c for c in CON_PERFIL if c["id"].startswith("A")], ids=lambda c: c["id"])
def test_ningun_market_esperado_sale_descartado(cat, caso):
    descartados = set(caso["ok"]) & set(_buscar(cat, caso["perfil"], casos.HOY)["descartado"])
    assert not descartados, f"{caso['id']} ({caso['titulo']}): el buscador descarta {sorted(descartados)}"


@pytest.mark.parametrize("caso", CON_PERFIL, ids=lambda c: c["id"])
def test_markets_de_mas_solo_los_conocidos(cat, caso):
    vistos = _visibles(cat, caso)
    de_mas = vistos & set(caso["no"]) if caso["id"].startswith("A") else vistos
    de_mas -= set(DECIDIDO.get(caso["id"], {}))
    conocidos = BRECHAS_CONOCIDAS.get(caso["id"], set())
    nuevos, corregidos = de_mas - conocidos, conocidos - de_mas
    assert not nuevos, f"{caso['id']}: aparecen markets que no deberían: {sorted(nuevos)}"
    assert not corregidos, (f"{caso['id']}: ya se corrigió {sorted(corregidos)}; "
                            "quítalo de BRECHAS_CONOCIDAS para que no vuelva")


# ---------------------------------------------------------------- regresiones puntuales

@pytest.mark.parametrize("extra", [
    dict(),
    dict(operationTypes=["FOR_HIRE"], commodities=["GENERAL_FREIGHT"]),
    dict(oldestModelYear=2020, unitTypes=["TRACTOR"]),
])
def test_pedir_cargo_es_lo_mismo_que_pedir_mtc(cat, extra):
    def busca(cobertura):
        g = _buscar(cat, dict(state="TX", yearsInBusiness=5, powerUnits=3, requestedCoverages=cobertura, **extra))
        return {k: sorted(v) for k, v in g.items()}
    assert busca(["MTC"]) == busca(["CARGO"])


def test_markets_que_solo_dicen_cargo_siguen_apareciendo(cat):
    """4 markets de RPS listan CARGO y no MTC: quien pide MTC también debe verlos."""
    g = _buscar(cat, dict(state="TX", yearsInBusiness=5, powerUnits=3, requestedCoverages=["MTC"]))
    vistos = set(g["elegible"]) | set(g["revisar"])
    assert vistos & {"rps-westchester", "rps-freberg-arch", "rps-berkley-sbs", "rps-lloyds-decus"}


@pytest.mark.parametrize("operacion", ["BUSES", "CHARTER_BUS", "SCHOOL_BUS"])
def test_nico_amwins_no_ofrece_buses(cat, operacion):
    g = _buscar(cat, dict(state="TX", yearsInBusiness=5, powerUnits=3, operationTypes=[operacion],
                          requestedCoverages=["AL"]))
    assert "amwins-nico" in g["descartado"]


# ---------------------------------------------------------------- decisiones de la agencia

def _estado(cat, market: str, **perfil) -> str:
    return next(g for g, ms in _buscar(cat, perfil).items() if market in ms)


def _motivos(cat, market: str, **perfil) -> str:
    x = next(ms[market] for ms in _buscar(cat, perfil).values() if market in ms)
    return " ".join(x.get("motivos", []) + x.get("casoPorCaso", []) + x.get("faltaConfirmar", [])
                    + x.get("noEspecificado", []))


_PG = dict(state="TN", yearsInBusiness=10, requestedCoverages=["AL"])
_CANAL = dict(state="TX", requestedCoverages=["AL"], unitTypes=["PICKUP"], operationTypes=["HOTSHOT"])


@pytest.mark.parametrize("market,perfil,esperado", [
    # D1: new venture en RPS no se descarta salvo que el propio carrier lo exija
    ("rps-travelers", dict(state="TX", yearsInBusiness=0.5, powerUnits=2), "revisar"),
    ("rps-iat", dict(state="TX", yearsInBusiness=0.5, powerUnits=2), "descartado"),
    # D12: NICO vía RPS acepta new ventures solo en ID y MS
    ("rps-nico", dict(state="ID", yearsInBusiness=0.5, powerUnits=2), "revisar"),
    ("rps-nico", dict(state="CO", yearsInBusiness=0.5, powerUnits=2), "descartado"),
    # D8: Canal vía AmWINS, hotshot/pickup solo con 2 años o más
    ("amwins-canal", dict(**_CANAL, yearsInBusiness=1), "descartado"),
    ("amwins-canal", dict(**_CANAL, yearsInBusiness=4), "revisar"),
    # D9: los topes de la lámina 7 son solo de dumps
    ("amwins-canal", dict(state="TX", yearsInBusiness=5, powerUnits=3, operationTypes=["DUMP"]), "descartado"),
    # D15: Nirvana vía AmWINS solo flotas de 11+
    ("amwins-nirvana", dict(state="TX", yearsInBusiness=5, powerUnits=10), "descartado"),
])
def test_decisiones(cat, market, perfil, esperado):
    assert _estado(cat, market, **perfil) == esperado


def test_d2_progressive_licencia_mexicana_solo_en_estados_listados(cat):
    mx = dict(yearsInBusiness=5, powerUnits=2, drivers={"mexicanLicense": True})
    assert "No acepta licencias mexicanas" in _motivos(cat, "progressive-direct", state="AZ", **mx)
    assert "mexicanas" not in _motivos(cat, "progressive-direct", state="TN", **mx)
    assert "sin cobertura" in _motivos(cat, "progressive-direct", state="TX", **mx)


def test_d3_progressive_hasta_40_solo_con_unidades_completas(cat):
    assert "Máximo 20" in _motivos(cat, "progressive-direct", **_PG, powerUnits=25, trailers=0)
    assert "unidades" not in _motivos(cat, "progressive-direct", **_PG, powerUnits=40, trailers=40)
    assert "confirmar trailers" in _motivos(cat, "progressive-direct", **_PG, powerUnits=25)
    assert "Máximo" in _motivos(cat, "progressive-direct", **_PG, powerUnits=41, trailers=41)


def test_d6_a_one_unidades_de_16_a_20_anios_las_revisa_el_uw(cat):
    base = dict(state="TX", yearsInBusiness=5, powerUnits=2)
    assert "underwriter" not in _motivos(cat, "a-one-direct", **base, oldestModelYear=2011)
    assert "underwriter" in _motivos(cat, "a-one-direct", **base, oldestModelYear=2008)
    assert _estado(cat, "a-one-direct", **base, oldestModelYear=2005) == "descartado"


def test_d7_canal_rps_condados_de_texas(cat):
    base = dict(state="TX", county="Harris", powerUnits=2, radius="UNLIMITED", interstate=True)
    assert _estado(cat, "rps-canal", **base, yearsInBusiness=0.5) == "descartado"
    assert _estado(cat, "rps-canal", **base, yearsInBusiness=5) == "revisar"


def test_d14_distressed_auto_de_15_en_adelante_a_revision(cat):
    base = dict(state="TX", yearsInBusiness=8)
    assert "5 a 14" not in _motivos(cat, "rps-distressed-auto", **base, powerUnits=14)
    assert "5 a 14" in _motivos(cat, "rps-distressed-auto", **base, powerUnits=15)


def test_ante_dudas_sugiere_consultar_con_qc(cat):
    r = tools.buscar_mercados(cat, PerfilRiesgo(state="TX", yearsInBusiness=0.5), True, date(2026, 12, 9))
    assert "QC" in r["siHayDudas"]


# ---------------------------------------------------------------- información no especificada

def test_silencio_sobre_un_rasgo_sensible_no_es_opcion(cat):
    """DUEL no dice nada de buses ni de dumps: no se ofrece como opción para ese riesgo."""
    base = dict(state="TX", yearsInBusiness=5, powerUnits=3)
    assert _estado(cat, "rps-duel", **base) in ("elegible", "revisar")
    assert _estado(cat, "rps-duel", **base, operationTypes=["DUMP"]) == "alternativo"
    assert "dumps" in _motivos(cat, "rps-duel", **base, operationTypes=["DUMP"])


def test_licencia_mexicana_no_documentada_no_es_opcion(cat):
    mx = dict(state="TX", yearsInBusiness=5, powerUnits=3, drivers={"mexicanLicense": True})
    assert _estado(cat, "amwins-northland", **mx) == "alternativo"
    assert _estado(cat, "progressive-direct", **mx) != "alternativo"


def test_navigators_ya_tiene_estados_y_sale_a_revision(cat):
    """D18: siempre a revisión, con la prima mínima a la vista."""
    assert _estado(cat, "rps-navigators", state="TX", yearsInBusiness=5) == "revisar"
    assert "prima mínima" in _motivos(cat, "rps-navigators", state="TX", yearsInBusiness=5)


def test_de_los_alternativos_solo_se_da_la_cantidad(cat):
    p = PerfilRiesgo(state="TX", yearsInBusiness=5, powerUnits=3, operationTypes=["DUMP"])
    r = tools.buscar_mercados(cat, p, True, date(2026, 12, 9))
    assert r["alternativos"]["cantidad"] > 0 and "markets" not in r["alternativos"]
    assert "Analista del departamento de QC" in r["alternativos"]["aviso"]


@pytest.mark.parametrize("anios,extra,esperado", [
    (2.5, {"operationTypes": ["FOR_HIRE"]}, "descartado"),    # pickup sin hotshot: exige 3 años
    (2.5, {}, "revisar"),                                     # sin saber la operación no se descarta
    (2.5, {"operationTypes": ["HOTSHOT"]}, "revisar"),        # hotshot: bastan 2
    (3, {"operationTypes": ["FOR_HIRE"]}, "revisar"),
])
def test_d8_pickups_en_canal(cat, anios, extra, esperado):
    perfil = dict(state="TX", yearsInBusiness=anios, unitTypes=["PICKUP"], requestedCoverages=["AL"], **extra)
    assert _estado(cat, "amwins-canal", **perfil) == esperado


def test_d1_operaciones_prohibidas_solo_en_new_venture(cat):
    base = dict(state="TX", powerUnits=1, operationTypes=["HOTSHOT"])
    assert _estado(cat, "rps-travelers", **base, yearsInBusiness=0.5) == "descartado"
    assert _estado(cat, "rps-travelers", **base, yearsInBusiness=5) == "alternativo"


# ---------------------------------------------------------------- estados de la agencia

@pytest.mark.parametrize("estado", ["NY", "HI", "AK", "DC"])
def test_fuera_de_los_estados_de_la_agencia_no_se_cotiza(cat, estado):
    r = tools.buscar_mercados(cat, PerfilRiesgo(state=estado, yearsInBusiness=5), True, date(2026, 12, 9))
    assert estado in r["fueraDeLicencia"]
    assert not r["elegibles"] and not r["revisar"] and r["alternativos"]["cantidad"] == 0


def test_donde_tenemos_licencia_son_los_estados_de_la_agencia(cat):
    base = dict(state="TX", yearsInBusiness=5, powerUnits=3)
    for market in ("amwins-nico", "rps-navigators", "rps-usli"):
        assert "[estados]" not in _motivos(cat, market, **base)
    # amwins_8/9 excluyen estados aunque la agencia tenga licencia
    assert _estado(cat, "amwins-nico", **{**base, "state": "MI"}) == "descartado"


# ---------------------------------------------------------------- NICO: una lámina por lista de estados

_NICO = dict(yearsInBusiness=5, powerUnits=3)


@pytest.mark.parametrize("estado,extra,esperado", [
    ("TX", {"operationTypes": ["AUTO_HAULER"]}, "revisar|elegible"),
    ("LA", {"interstate": True, "radius": "UNLIMITED"}, "revisar|elegible"),
    ("LA", {"operationTypes": ["AUTO_HAULER"]}, "alternativo"),     # solo lo dice amwins_9
    ("LA", {"interstate": False}, "descartado"),                    # AmWINS general
    ("WA", {"operationTypes": ["AUTO_HAULER"]}, "revisar|elegible"),
    ("WA", {"unitTypes": ["PICKUP"]}, "alternativo"),               # solo lo dice amwins_8
    ("WA", {"drivers": {"mexicanLicense": True}}, "alternativo"),
    ("MI", {}, "descartado"),
])
def test_nico_cada_lamina_rige_en_sus_estados(cat, estado, extra, esperado):
    assert _estado(cat, "amwins-nico", state=estado, **_NICO, **extra) in esperado.split("|")
