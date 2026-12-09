"""Los 20 casos de cotización de `pruebas/casos.py` como pruebas automáticas (sin Mongo).

Mide el prefiltro con el perfil ideal de cada caso, contra la clave de respuestas del script:

- `ok`: markets que el vendedor DEBE ver. Ninguno puede quedar oculto (exigido, sin excepciones).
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

# Brechas conocidas del prefiltro (market que se muestra de más) por caso. Vacíalas poco a poco.
BRECHAS_CONOCIDAS: dict[str, set[str]] = {
    "A01": {"rps-nico-tx", "rps-duel"},
    "A03": {"rps-duel"},
    "A04": {"a-one-direct"},
    "A05": {"amwins-northland", "rps-nico"},
    "A06": {"amwins-national-indemnity", "amwins-northland", "rps-nico-tx", "rps-duel"},
    "A07": {"rps-distressed-auto"},
    "A08": {"amwins-nirvana"},
    "A10": {"amwins-canal", "amwins-canal-test-drive"},
    "N09": {"amwins-canal", "amwins-canal-test-drive"},
}


@pytest.fixture(scope="module")
def cat() -> Catalog:
    return Catalog.from_docs(materialize(build_plan(sorted(official_dir().glob("*.json"))), {}))


def _visibles(cat: Catalog, caso: dict) -> set[str]:
    r = tools.buscar_mercados(cat, PerfilRiesgo(**caso["perfil"]), True, casos.HOY)
    return {x["market"] for x in r["elegibles"] + r["revisar"]}


def test_la_clave_de_respuestas_apunta_a_markets_reales(cat):
    slugs = {m["slug"] for m in cat.markets}
    for c in casos.CASOS:
        assert set(c.get("ok", []) + c.get("no", [])) <= slugs, c["id"]


@pytest.mark.parametrize("caso", [c for c in CON_PERFIL if c["id"].startswith("A")], ids=lambda c: c["id"])
def test_ningun_market_esperado_queda_oculto(cat, caso):
    ocultos = [s for s in caso["ok"] if s not in _visibles(cat, caso)]
    assert not ocultos, f"{caso['id']} ({caso['titulo']}): el buscador oculta {ocultos}"


@pytest.mark.parametrize("caso", CON_PERFIL, ids=lambda c: c["id"])
def test_markets_de_mas_solo_los_conocidos(cat, caso):
    vistos = _visibles(cat, caso)
    de_mas = vistos & set(caso["no"]) if caso["id"].startswith("A") else vistos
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
        p = PerfilRiesgo(state="TX", yearsInBusiness=5, powerUnits=3, requestedCoverages=cobertura, **extra)
        r = tools.buscar_mercados(cat, p, True, date(2026, 12, 9))
        return {k: sorted(x["market"] for x in r[k]) for k in ("elegibles", "revisar", "sinInformacion")}
    assert busca(["MTC"]) == busca(["CARGO"])


def test_markets_que_solo_dicen_cargo_siguen_apareciendo(cat):
    """4 markets de RPS listan CARGO y no MTC: quien pide MTC también debe verlos."""
    p = PerfilRiesgo(state="TX", yearsInBusiness=5, powerUnits=3, requestedCoverages=["MTC"])
    r = tools.buscar_mercados(cat, p, True, date(2026, 12, 9))
    vistos = {x["market"] for x in r["elegibles"] + r["revisar"]}
    assert vistos & {"rps-westchester", "rps-freberg-arch", "rps-berkley-sbs", "rps-lloyds-decus"}


@pytest.mark.parametrize("operacion", ["BUSES", "CHARTER_BUS", "SCHOOL_BUS"])
def test_nico_amwins_no_ofrece_buses(cat, operacion):
    p = PerfilRiesgo(state="TX", yearsInBusiness=5, powerUnits=3, operationTypes=[operacion],
                     requestedCoverages=["AL"])
    r = tools.buscar_mercados(cat, p, True, date(2026, 12, 9))
    assert "amwins-nico" not in {x["market"] for x in r["elegibles"] + r["revisar"]}
    assert "amwins-nico" in {d["market"] for d in r["descartados"]}
