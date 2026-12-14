"""Pruebas del perfil, el evaluador y las tools MCP con el catálogo oficial en memoria (sin Mongo)."""
from __future__ import annotations

import asyncio
import json
from datetime import date

import pytest
from pydantic import ValidationError

from mga_suggestor import tools
from mga_suggestor.catalog import Catalog
from mga_suggestor.loader.plan import build_plan, materialize
from mga_suggestor.matching import evaluar
from mga_suggestor.paths import official_dir
from mga_suggestor.profile import PerfilRiesgo
from mga_suggestor.server import build_server
from mga_suggestor.loader.plan import _excluded_states_leaked

TODAY = date(2026, 12, 4)


@pytest.fixture(scope="module")
def cat() -> Catalog:
    return Catalog.from_docs(materialize(build_plan(sorted(official_dir().glob("*.json"))), {}))


def _eval(cat, slug, **perfil):
    m = cat.market(slug)
    return evaluar(m, PerfilRiesgo(**perfil), (cat.orgs.get(m["carrier"]) or {}).get("licensedStates"), TODAY)


def _motivos(ev):
    return " | ".join(f"{h.tipo}:{h.detalle}" for h in ev.hallazgos)


# ---------------------------------------------------------------- perfil

def test_profile_uses_shared_vocabularies():
    with pytest.raises(ValidationError):
        PerfilRiesgo(state="XX")
    with pytest.raises(ValidationError):
        PerfilRiesgo(state="TX", commodities=["PIZZA"])
    with pytest.raises(ValidationError):
        PerfilRiesgo(state="TX", campoInventado=1)


def test_missing_critical_and_new_venture():
    p = PerfilRiesgo(state="TX")
    assert len(p.missing_critical()) == 4
    assert p.is_new_venture() is None
    assert PerfilRiesgo(state="TX", yearsInBusiness=0.5).is_new_venture() is True
    # los años mandan: con meses de experiencia sigue siendo nuevo negocio, diga lo que diga la casilla
    assert PerfilRiesgo(state="TX", yearsInBusiness=0.5, newVenture=False).is_new_venture() is True
    assert PerfilRiesgo(state="TX", yearsInBusiness=1.5, newVenture=True).is_new_venture() is False


# ---------------------------------------------------------------- evaluador

def test_unknown_data_never_discards(cat):
    """Solo con el estado, lo único que puede descartar es la geografía."""
    r = tools.buscar_mercados(cat, PerfilRiesgo(state="TX"), today=TODAY)
    for d in r["descartados"]:
        assert all(m.startswith(("[estados]", "[geografía]")) for m in d["motivos"]), d
    assert r["advertencia"].startswith("Faltan datos críticos")


def test_state_outside_list_is_excluded(cat):
    ev = _eval(cat, "amwins-northland", state="NY")
    assert ev.estado == "descartado" and "No opera en NY" in _motivos(ev)


def test_all_licensed_without_licenses_is_alternative(cat):
    ev = _eval(cat, "amwins-nico", state="TX")
    assert ev.estado == "alternativo"
    assert any("[estados]" in x for x in ev.de("sin_especificar"))


def test_excluded_commodity_and_operation(cat):
    ev = _eval(cat, "a-one-direct", state="TX", operationTypes=["DUMP"], commodities=["SAND_GRAVEL"])
    assert ev.estado == "descartado"
    assert "DUMP excluido" in _motivos(ev) and "SAND_GRAVEL excluido" in _motivos(ev)


def test_allow_list_miss_is_alternative_not_discard(cat):
    ev = _eval(cat, "amwins-parkwood-rrg", state="TX", commodities=["GENERAL_FREIGHT"])
    assert "excluye" not in {h.tipo for h in ev.hallazgos if h.campo == "commodities"}
    assert any("no está entre los aceptados" in x for x in ev.de("sin_especificar"))


def test_years_below_minimum_is_excluded(cat):
    ev = _eval(cat, "amwins-northland", state="TX", yearsInBusiness=2)
    assert ev.estado == "descartado" and "Mínimo 3 años" in _motivos(ev)


def test_state_rule_relaxing_minimum_turns_discard_into_review(cat):
    """Canal Test Drive: mínimo general 2 años, pero en su paquete de estados acepta 0-1 año."""
    ev = _eval(cat, "rps-canal-test-drive", state="TX", yearsInBusiness=1, powerUnits=3)
    assert ev.estado == "revisar", _motivos(ev)
    assert any("[experiencia]" in x for x in ev.de("caso_por_caso"))


def test_coverages_partial_vs_none(cat):
    ev = _eval(cat, "amwins-gl-installations-burlington", state="TX", requestedCoverages=["AL", "APD"])
    assert ev.estado == "descartado" and "No ofrece ninguna" in _motivos(ev)
    ev = _eval(cat, "amwins-gl-installations-burlington", state="TX", requestedCoverages=["AL", "GL"])
    assert ev.coberturasCubiertas == ["GL"] and ev.coberturasNoOfrecidas == ["AL"]
    assert not any(h.campo == "coberturas" and h.tipo == "excluye" for h in ev.hallazgos)


def test_mexican_licenses(cat):
    excluded = [m["slug"] for m in cat.markets if (m["prefilter"].get("drivers") or {}).get("mexican") == "excluded"]
    assert excluded
    slug = excluded[0]
    state = cat.market(slug)["prefilter"]["states"][0]
    ev = _eval(cat, slug, state=state, drivers={"mexicanLicense": True})
    assert ev.estado == "descartado" and "licencias mexicanas" in _motivos(ev)
    ev = _eval(cat, slug, state=state)
    assert any("conductores" in x for x in ev.de("falta_dato"))


def test_vehicle_age(cat):
    m = next(m for m in cat.markets if (m["prefilter"].get("vehicleAge") or {}).get("maxYears"))
    lim = m["prefilter"]["vehicleAge"]["maxYears"]
    st = m["prefilter"]["states"][0]
    old = _eval(cat, m["slug"], state=st, oldestModelYear=TODAY.year - lim - 1)
    new = _eval(cat, m["slug"], state=st, oldestModelYear=TODAY.year - lim)
    assert "Edad máxima" in _motivos(old) and "Edad máxima" not in _motivos(new)


def test_search_groups_and_reasons(cat):
    p = PerfilRiesgo(state="TX", yearsInBusiness=2, powerUnits=5, operationTypes=["DUMP"],
                     commodities=["SAND_GRAVEL"], requestedCoverages=["AL", "APD", "MTC"])
    r = tools.buscar_mercados(cat, p, today=TODAY)
    assert r["faltantesCriticos"] == []
    total = sum(r["resumen"].values())
    assert total == len([m for m in cat.markets if m.get("status") == "active"])
    assert all(d["motivos"] for d in r["descartados"])
    for c in r["elegibles"] + r["revisar"]:
        assert c["guidelineSets"]
        assert c["coberturasCubiertas"] or any("[coberturas]" in x for x in c["faltaConfirmar"])
    assert all(not c["casoPorCaso"] for c in r["elegibles"])
    assert all(c["casoPorCaso"] for c in r["revisar"])
    json.dumps(r, ensure_ascii=False)  # serializable


# ---------------------------------------------------------------- tools de detalle

def test_guidelines_follow_chain_order(cat):
    r = tools.obtener_guidelines(cat, "rps-nico", categorias=["drivers"], incluir_raw=False)
    assert [s["set"] for s in r["sets"]] == ["rps-mga-general", "rps-nico", "rps-nico-additional"]
    text = json.dumps(r, ensure_ascii=False)
    assert '"raw"' not in text and "ObjectId" not in text
    assert all(set(s["contenido"]) <= {"drivers"} for s in r["sets"])
    full = tools.obtener_guidelines(cat, "amwins-northland")
    assert all("endorsements" not in s["contenido"] for s in full["sets"])   # solo defaults: se omite


def test_contracts_and_endorsements(cat):
    r = tools.consultar_contratos_adicionales(cat, "amwins-northland", "PRIMARY_NON_CONTRIBUTORY")
    assert r["porSet"] and r["porSet"][0]["items"][0]["type"] == "PRIMARY_NON_CONTRIBUTORY"
    r = tools.consultar_contratos_adicionales(cat, "amwins-northland", "UIIA")
    assert r["porSet"] == [] and "no significa que no se ofrezca" in r["aviso"]
    r = tools.consultar_endosos(cat, "a-one-direct", "ADD_DRIVER")
    assert {x["type"] for x in r["porSet"][0]["endosos"]["rules"]} <= {"ADD_DRIVER", "GENERAL"}
    assert "aviso" in tools.consultar_endosos(cat, "amwins-northland")


def test_catalog_tools(cat):
    r = tools.listar_mercados(cat, mga="rps")
    assert r["total"] > 10 and all(m["mga"] for m in r["markets"])
    org = tools.consultar_organizacion(cat, "northland")
    assert {m["rol"] for m in org["markets"]} == {"carrier"} and "_id" not in org


# ---------------------------------------------------------------- servidor MCP

def test_mcp_server_contract(cat):
    srv = build_server(lambda: cat)

    async def go():
        names = {t.name for t in await srv.list_tools()}
        assert names == {"buscar_mercados", "obtener_guidelines", "consultar_contratos_adicionales",
                         "consultar_endosos", "listar_mercados", "consultar_organizacion"}
        r = await srv.call_tool("buscar_mercados", {"perfil": {"state": "TX", "powerUnits": 3}})
        assert not r.is_error and "resumen" in json.loads(r.content[0].text)
        with pytest.raises(Exception, match="Quisiste decir: amwins-northland"):
            await srv.call_tool("obtener_guidelines", {"market": "amwins-northlnd"})

    asyncio.run(go())


# ---------------------------------------------------------------- reglas heredadas y condicionales

def _market(**prefilter):
    base = {"statesMode": "listed", "states": ["IL", "TX"], "coverages": {"offered": ["AL"]}}
    return {"slug": "x", "prefilter": base | prefilter}


def test_excluded_states_win_over_all_licensed():
    m = _market(statesMode="all_licensed", states=[], excludedStates=["MA"])
    assert evaluar(m, PerfilRiesgo(state="MA")).estado == "descartado"
    assert evaluar(m, PerfilRiesgo(state="TX"), ["TX", "MA"]).estado == "elegible"


def test_niche_program_needs_a_matching_signal():
    m = _market(requiresAny={"unitTypes": ["DUMP_TRUCK"], "operationTypes": ["DUMP"]})
    assert evaluar(m, PerfilRiesgo(state="TX", commodities=["GENERAL_FREIGHT"])).estado == "descartado"
    assert evaluar(m, PerfilRiesgo(state="TX", unitTypes=["DUMP_TRUCK"])).estado == "elegible"
    sin_dato = evaluar(m, PerfilRiesgo(state="TX", unitTypes=["TRACTOR"]))
    assert sin_dato.estado == "elegible" and sin_dato.de("falta_dato")


def test_charter_bus_counts_as_public_auto():
    m = _market(operationTypes={"allowAny": True, "excluded": ["PUBLIC_AUTO"]})
    assert evaluar(m, PerfilRiesgo(state="TX", operationTypes=["CHARTER_BUS"])).estado == "descartado"
    assert evaluar(m, PerfilRiesgo(state="TX", unitTypes=["BUS"])).estado == "descartado"


def test_conditional_rule_needs_every_condition():
    m = _market(yearsInBusiness={"newBusiness": "accepted"},
                conditionalRules=[{"states": ["IL"], "underYears": 2, "effect": "excluded", "note": "NV no en IL"}])
    assert evaluar(m, PerfilRiesgo(state="IL", yearsInBusiness=1)).estado == "descartado"
    assert evaluar(m, PerfilRiesgo(state="IL", yearsInBusiness=3)).estado == "elegible"
    assert evaluar(m, PerfilRiesgo(state="TX", newVenture=True)).estado == "elegible"
    sin_dato = evaluar(m, PerfilRiesgo(state="IL"))
    assert sin_dato.estado == "elegible" and sin_dato.de("falta_dato")


def test_conditional_rule_can_remove_only_one_coverage():
    m = _market(coverages={"offered": ["AL", "MTC"]},
                conditionalRules=[{"unitsUnder": 10, "removesCoverages": ["AL"], "effect": "excluded", "note": "sin AL"}])
    both = evaluar(m, PerfilRiesgo(state="TX", powerUnits=2, requestedCoverages=["AL", "MTC"]))
    assert both.estado == "revisar" and both.coberturasCubiertas == ["MTC"] and "AL" in both.coberturasNoOfrecidas
    assert evaluar(m, PerfilRiesgo(state="TX", powerUnits=2, requestedCoverages=["AL"])).estado == "descartado"
    assert evaluar(m, PerfilRiesgo(state="TX", powerUnits=2, requestedCoverages=["MTC"])).estado == "elegible"


def test_loader_rejects_excluded_state_left_in_prefilter():
    general = {"slug": "mga", "accessStates": {"states": {"excluded": ["MA"]}}}
    assert _excluded_states_leaked({"states": ["MA", "TX"]}, [general])
    assert _excluded_states_leaked({"statesMode": "all_licensed"}, [general])
    assert not _excluded_states_leaked({"states": ["TX"]}, [general])
    specific = {"slug": "carrier", "accessStates": {"states": {"states": ["MA"]}}}
    assert not _excluded_states_leaked({"states": ["MA"]}, [general, specific])


def test_market_without_coverages_is_not_offered_as_option(cat):
    r = tools.buscar_mercados(cat, PerfilRiesgo(state="TX", requestedCoverages=["AL"]), today=TODAY,
                              incluir_alternativos=True)
    assert "amwins-spinnaker" in [x["market"] for x in r["alternativos"]["markets"]]
    assert "amwins-spinnaker" not in [x["market"] for x in r["elegibles"] + r["revisar"]]


def test_freberg_needs_hazmat_and_a_listed_state(cat):
    assert _eval(cat, "rps-freberg-arch", state="OH", commodities=["GENERAL_FREIGHT"]).estado == "descartado"
    assert _eval(cat, "rps-freberg-arch", state="OH", commodities=["HAZMAT"]).estado != "descartado"
    assert _eval(cat, "rps-freberg-arch", state="HI", commodities=["HAZMAT"]).estado == "descartado"
    assert _eval(cat, "rps-freberg-arch", state="CA", commodities=["FUEL"]).estado == "descartado"
