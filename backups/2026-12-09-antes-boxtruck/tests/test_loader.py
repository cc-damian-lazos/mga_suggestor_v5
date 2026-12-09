"""Pruebas del cargador sin base de datos (validación, fusión, defaults, conversión)."""
from __future__ import annotations

import copy
import json
from datetime import datetime
from pathlib import Path

import pytest
from bson import ObjectId

from mga_suggestor.enums import enum
from mga_suggestor.loader.plan import build_plan, materialize
from mga_suggestor.paths import official_dir
from mga_suggestor.prefilter import project_additional_contracts
from mga_suggestor.schema import load_schemas

OFFICIAL = sorted(official_dir().glob("*.json"))


def _write(tmp: Path, name: str, data: dict) -> Path:
    p = tmp / name
    p.write_text(json.dumps(data, ensure_ascii=False))
    return p


def _progressive() -> dict:
    return json.loads((official_dir() / "progressive.json").read_text())


def test_official_documents_are_valid():
    plan = build_plan(OFFICIAL)
    assert plan.errors == []
    assert plan.count() == {"organizations": 51, "guidelineSets": 65, "markets": 60}


def test_enums_come_from_single_source():
    assert "FEDERAL_FILING" in enum("ADDITIONAL_CONTRACT_TYPES")
    gs = load_schemas()["guidelineSets"].schema
    item = gs["properties"]["additionalContracts"]["properties"]["items"]["items"]
    assert item["properties"]["type"]["enum"] == list(enum("ADDITIONAL_CONTRACT_TYPES"))


@pytest.mark.parametrize("mutate, expected", [
    (lambda d: d["guidelineSets"][0]["coverages"]["notes"].append(123), "is not of type 'string'"),
    (lambda d: d["guidelineSets"][0].__setitem__("unknownCategory", {}), "Additional properties"),
    (lambda d: d["guidelineSets"][0]["accessStates"]["states"]["states"].append("XX"), "'XX' is not one of"),
    (lambda d: d["guidelineSets"][0]["additionalContracts"]["items"].append(
        {"type": "BLANKET_AI", "raw": []}), "'BLANKET_AI' is not one of"),
    (lambda d: d["guidelineSets"][0]["coverages"]["offered"]["accepted"].append("BLANKET_AI"),
     "'BLANKET_AI' is not one of"),
    (lambda d: d["markets"][0]["prefilter"]["commodities"]["excluded"].append("PIZZA"), "'PIZZA' is not one of"),
    (lambda d: d["guidelineSets"][0].__setitem__("ownerOrg", "no-existe"), "no existe en organizations"),
    (lambda d: d["markets"][0]["guidelineSets"].append("set-fantasma"), "no existe en guidelineSets"),
    (lambda d: d["markets"][0]["prefilter"]["additionalContracts"]["offered"].remove("UIIA")
        if "UIIA" in d["markets"][0]["prefilter"]["additionalContracts"]["offered"]
        else d["markets"][0]["prefilter"]["additionalContracts"]["offered"].append("UIIA"),
     "desalineado"),
])
def test_invalid_documents_are_rejected(tmp_path, mutate, expected):
    data = _progressive()
    mutate(data)
    plan = build_plan([_write(tmp_path, "progressive.json", data)])
    assert not plan.ok
    assert any(expected in e for e in plan.errors), plan.errors


def test_duplicate_set_slug_across_files_is_error(tmp_path):
    a = _progressive()
    b = copy.deepcopy(a)
    plan = build_plan([_write(tmp_path, "a.json", a), _write(tmp_path, "b.json", b)])
    assert any("slug duplicado" in e for e in plan.errors)


def test_org_merge_unions_lists_and_records_conflicts(tmp_path):
    org1 = {"slug": "x", "name": "X Ins", "type": "carrier", "aliases": ["A"], "admittedStatus": "unknown"}
    org2 = {"slug": "x", "name": "X Insurance Co", "type": "carrier", "aliases": ["B"],
            "admittedStatus": "admitted", "amBestRating": "A"}
    plan = build_plan([_write(tmp_path, "1.json", {"organizations": [org1]}),
                       _write(tmp_path, "2.json", {"organizations": [org2]})])
    assert plan.errors == []
    org = plan.docs["organizations"]["x"]
    assert org["name"] == "X Ins"
    assert sorted(org["aliases"]) == ["A", "B", "X Insurance Co"]
    assert org["admittedStatus"] == "admitted"       # 'unknown' no cuenta como dato
    assert org["amBestRating"] == "A"
    assert len(plan.org_conflicts) == 1 and "X Insurance Co" in org["notes"][0]


def test_materialize_resolves_refs_dates_and_defaults():
    plan = build_plan(OFFICIAL)
    keep = ObjectId()
    docs = materialize(plan, {"organizations": {"amwins": {"_id": keep}}})
    orgs = {d["slug"]: d for d in docs["organizations"]}
    sets = {d["slug"]: d for d in docs["guidelineSets"]}
    markets = {d["slug"]: d for d in docs["markets"]}

    assert orgs["amwins"]["_id"] == keep                       # _id existente se reutiliza
    gs = sets["amwins-northland"]
    assert gs["ownerOrg"] == keep
    assert isinstance(gs["capturedAt"], datetime)
    m = markets["amwins-northland"]
    assert m["guidelineSets"] == [sets["amwins-mga-general"]["_id"], gs["_id"]]
    assert m["mgaGeneralSet"] == sets["amwins-mga-general"]["_id"]
    assert m["carrier"] == orgs["northland"]["_id"]
    # defaults de Mongoose solo donde falta la clave
    assert "pricing" in gs and isinstance(gs["pricing"]["fees"], list)
    for item in (gs.get("additionalContracts") or {}).get("items", []):
        assert "blanketDisposition" not in item or item["blanketDisposition"] is not None


def test_contract_without_disposition_keeps_it_absent():
    """additionalContracts: disposition ausente = el slide no lo dice; no se inventa default."""
    s = load_schemas()["guidelineSets"]
    doc = s.apply_defaults({"slug": "t", "scope": "carrier", "ownerOrg": "o",
                            "additionalContracts": {"items": [{"type": "UIIA", "raw": []}]}})
    item = doc["additionalContracts"]["items"][0]
    assert "disposition" not in item and "blanketDisposition" not in item
    assert item["issuance"] == "unknown"


def test_projection_rules():
    chain = [
        {"additionalContracts": {"items": [
            {"type": "ADDITIONAL_INSURED", "disposition": "accepted", "blanketDisposition": "excluded"},
            {"type": "BMC_34", "disposition": "excluded"},
        ]}},
        {"additionalContracts": {"items": [
            {"type": "WAIVER_OF_SUBROGATION", "issuance": "blanket"},
            {"type": "BMC_34", "disposition": "accepted"},   # el set posterior reemplaza
        ]}},
    ]
    p = project_additional_contracts(chain)
    assert p == {"offered": ["ADDITIONAL_INSURED", "BMC_34", "WAIVER_OF_SUBROGATION"],
                 "blanketOffered": ["WAIVER_OF_SUBROGATION"],
                 "blanketNotOffered": ["ADDITIONAL_INSURED"],
                 "notOffered": []}
