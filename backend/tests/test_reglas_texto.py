"""Reglas escritas en los guidelines que el buscador debe aplicar (auditoría texto vs. ficha).

Cada caso: cliente, market y el resultado esperado. El cliente base lleva 5 años y 3 unidades.
"""
from __future__ import annotations

import pytest

from test_casos import _estado, cat  # noqa: F401  (cat es un fixture)

CASOS = [
    ('iat box truck = straight truck', 'amwins-iat-specialty', 'descartado', {'state': 'TX', 'unitTypes': ['BOX_TRUCK']}),
    ('iat rps box truck = straight truck', 'rps-iat', 'descartado', {'state': 'TX', 'unitTypes': ['BOX_TRUCK']}),
    ('berkley sbs box truck = straight truck', 'rps-berkley-sbs', 'elegible|revisar', {'state': 'TX', 'unitTypes': ['BOX_TRUCK']}),
    ('progresive mudanza AL', 'progressive-direct', 'elegible|revisar', {'state': 'TX', 'operationTypes': ['HOUSEHOLD_GOODS'], 'requestedCoverages': ['AL', 'MTC']}),
    ('progresive monoline AL', 'progressive-direct', 'elegible', {'state': 'TX', 'requestedCoverages': ['AL']}),
    ('a-one tractor 80k (D5)', 'a-one-direct', 'descartado', {'state': 'TX', 'maxGvwLbs': 80000, 'unitTypes': ['TRACTOR']}),
    ('nico owner no maneja, establecido', 'amwins-nico', 'elegible|revisar', {'state': 'TX', 'drivers': {'ownerDrives': False}}),
    ('nico mudanza intraestatal', 'amwins-nico', 'revisar|alternativo|elegible', {'state': 'TX', 'interstate': False, 'operationTypes': ['HOUSEHOLD_GOODS']}),
    ('parkwood driver 68', 'amwins-parkwood-rrg', 'revisar|alternativo', {'state': 'TX', 'drivers': {'oldestAge': 68}}),
    ('parkwood unidad 18 años', 'amwins-parkwood-rrg', 'revisar|alternativo', {'state': 'TX', 'oldestModelYear': 2008}),
    ('northland small driver 22', 'rps-northland-small-fleet', 'revisar|alternativo', {'state': 'NM', 'drivers': {'youngestAge': 22}, 'yearsInBusiness': 7}),
    ('northland small 3u owner no maneja', 'rps-northland-small-fleet', 'elegible|revisar', {'state': 'TX', 'drivers': {'ownerDrives': False}, 'yearsInBusiness': 7}),
    ('iat amwins 2 años', 'amwins-iat-specialty', 'revisar|alternativo', {'state': 'TX', 'yearsInBusiness': 2, 'unitTypes': ['TRACTOR']}),
    ('iat amwins NV NTL', 'amwins-iat-specialty', 'revisar|alternativo', {'state': 'TX', 'requestedCoverages': ['NTL'], 'yearsInBusiness': 0, 'newVenture': True}),
    ('iat amwins belly dump 6a', 'amwins-iat-specialty', 'revisar|alternativo', {'state': 'TX', 'yearsInBusiness': 6, 'trailerTypes': ['BELLY_DUMP'], 'operationTypes': ['DUMP']}),
    ('nirvana pickup sin CDL', 'amwins-nirvana', 'elegible|revisar|alternativo', {'state': 'TX', 'powerUnits': 12, 'unitTypes': ['PICKUP'], 'drivers': {'minCdlYears': 0}}),
    ('nico-tx owner excluido tracto', 'rps-nico-tx', 'elegible|revisar|alternativo', {'state': 'TX', 'unitTypes': ['TRACTOR'], 'drivers': {'ownerExcluded': True}}),
    ('nat indemnity NV TX', 'amwins-national-indemnity', 'descartado', {'state': 'TX', 'yearsInBusiness': 0, 'newVenture': True}),
    ('nat indemnity 5 años TX', 'amwins-national-indemnity', 'descartado', {'state': 'TX', 'yearsInBusiness': 5}),
    ('C&F amwins NV', 'amwins-crum-forster', 'descartado', {'state': 'TX', 'yearsInBusiness': 0, 'newVenture': True}),
    ('northland FL NV', 'amwins-northland', 'descartado', {'state': 'FL', 'interstate': True, 'yearsInBusiness': 0, 'newVenture': True}),
    ('northland GA 5 años', 'amwins-northland', 'descartado', {'state': 'GA', 'yearsInBusiness': 5}),
    ('northland FL hazmat', 'amwins-northland', 'descartado', {'state': 'FL', 'interstate': True, 'yearsInBusiness': 8, 'commodities': ['HAZMAT']}),
    ('empire WC CA 1 año', 'empire-state-national-wc', 'descartado', {'state': 'CA', 'yearsInBusiness': 1, 'requestedCoverages': ['WC']}),
    ('empire WC CA 1 año', 'empire-aig-wc', 'descartado', {'state': 'CA', 'yearsInBusiness': 1, 'requestedCoverages': ['WC']}),
    ('progressive flota 12, 2 años', 'progressive-direct', 'descartado', {'state': 'TX', 'yearsInBusiness': 2, 'powerUnits': 12}),
    ('a-one NV 5 unidades', 'a-one-direct', 'descartado', {'state': 'TX', 'powerUnits': 5, 'yearsInBusiness': 0, 'newVenture': True}),
    ('canal 1 año 3 unidades', 'amwins-canal', 'descartado', {'state': 'TX', 'yearsInBusiness': 1, 'powerUnits': 3, 'unitTypes': ['TRACTOR']}),
    ('canal NV radio local', 'amwins-canal', 'descartado', {'state': 'TX', 'powerUnits': 1, 'radius': 'LOCAL', 'unitTypes': ['TRACTOR'], 'yearsInBusiness': 0, 'newVenture': True}),
    ('canal NV dump', 'amwins-canal', 'descartado', {'state': 'TX', 'powerUnits': 1, 'operationTypes': ['DUMP'], 'yearsInBusiness': 0, 'newVenture': True}),
    ('canal 1.5 años arena', 'amwins-canal', 'descartado', {'state': 'TX', 'yearsInBusiness': 1.5, 'powerUnits': 1, 'commodities': ['SAND_GRAVEL']}),
    ('canal 1 año 3 unidades', 'amwins-canal-test-drive', 'descartado', {'state': 'TX', 'yearsInBusiness': 1, 'powerUnits': 3, 'unitTypes': ['TRACTOR']}),
    ('canal NV radio local', 'amwins-canal-test-drive', 'descartado', {'state': 'TX', 'powerUnits': 1, 'radius': 'LOCAL', 'unitTypes': ['TRACTOR'], 'yearsInBusiness': 0, 'newVenture': True}),
    ('canal NV dump', 'amwins-canal-test-drive', 'descartado', {'state': 'TX', 'powerUnits': 1, 'operationTypes': ['DUMP'], 'yearsInBusiness': 0, 'newVenture': True}),
    ('canal 1.5 años arena', 'amwins-canal-test-drive', 'descartado', {'state': 'TX', 'yearsInBusiness': 1.5, 'powerUnits': 1, 'commodities': ['SAND_GRAVEL']}),
    ('canal rps NV 3 unidades', 'rps-canal', 'descartado', {'state': 'TX', 'powerUnits': 3, 'yearsInBusiness': 0, 'newVenture': True}),
    ('test drive 1 año 4 unidades', 'rps-canal-test-drive', 'revisar|elegible', {'state': 'TX', 'yearsInBusiness': 1, 'powerUnits': 4}),
    ('test drive 1 año 5 unidades', 'rps-canal-test-drive', 'descartado', {'state': 'TX', 'yearsInBusiness': 1, 'powerUnits': 5}),
    ('freberg NV 6 unidades hazmat', 'rps-freberg-arch', 'descartado', {'state': 'OH', 'powerUnits': 6, 'commodities': ['HAZMAT'], 'yearsInBusiness': 0, 'newVenture': True}),
    ('progressive charter bus', 'progressive-direct', 'descartado', {'state': 'TX', 'operationTypes': ['CHARTER_BUS']}),
    ('nico amwins bus', 'amwins-nico', 'descartado', {'state': 'TX', 'operationTypes': ['BUSES']}),
    ('dump 2 años TX', 'amwins-northland', 'descartado', {'state': 'TX', 'yearsInBusiness': 2, 'operationTypes': ['DUMP']}),
    ('dump 5 años TX (pide 6)', 'amwins-northland', 'descartado', {'state': 'TX', 'yearsInBusiness': 5, 'operationTypes': ['DUMP']}),
    ('dump driver 23', 'amwins-northland', 'descartado', {'state': 'OK', 'yearsInBusiness': 8, 'operationTypes': ['DUMP'], 'drivers': {'youngestAge': 23}}),
    ('dump 2 años TX', 'amwins-national-indemnity', 'descartado', {'state': 'TX', 'yearsInBusiness': 2, 'operationTypes': ['DUMP']}),
    ('dump 5 años TX (pide 6)', 'amwins-national-indemnity', 'descartado', {'state': 'TX', 'yearsInBusiness': 5, 'operationTypes': ['DUMP']}),
    ('dump driver 23', 'amwins-national-indemnity', 'descartado', {'state': 'OK', 'yearsInBusiness': 8, 'operationTypes': ['DUMP'], 'drivers': {'youngestAge': 23}}),
    ('northland 4 años unidad 10 años', 'amwins-northland', 'descartado', {'state': 'TX', 'yearsInBusiness': 4, 'oldestModelYear': 2016}),
    ('northland flota 12 en FL', 'amwins-northland', 'descartado', {'state': 'FL', 'interstate': True, 'yearsInBusiness': 8, 'powerUnits': 12}),
    ('northland small dump 2 años', 'rps-northland-small-fleet', 'descartado', {'state': 'NM', 'yearsInBusiness': 2, 'operationTypes': ['DUMP']}),
    ('northland small pickup 8 años', 'rps-northland-small-fleet', 'descartado|revisar', {'state': 'TX', 'yearsInBusiness': 7, 'unitTypes': ['PICKUP'], 'oldestModelYear': 2018}),
    ('nm hotshot 1 año', 'rps-northland-small-fleet', 'descartado', {'state': 'NM', 'yearsInBusiness': 1, 'powerUnits': 1, 'operationTypes': ['HOTSHOT']}),
    ('berkley sbs dump CA', 'rps-berkley-sbs', 'descartado|revisar', {'state': 'CA', 'operationTypes': ['DUMP']}),
    ('westchester van 12 u', 'rps-westchester', 'revisar|descartado|alternativo', {'state': 'TX', 'powerUnits': 12, 'trailerTypes': ['DRY_VAN'], 'requestedCoverages': ['AL']}),
    ('C&F rps auto hauler MTC solo', 'rps-crum-forster', 'descartado', {'state': 'TX', 'operationTypes': ['AUTO_HAULER'], 'requestedCoverages': ['MTC']}),
    ('nirvana hazmat', 'amwins-nirvana', 'revisar|alternativo|descartado', {'state': 'TX', 'powerUnits': 12, 'commodities': ['HAZMAT']}),
    ('nirvana rps uber', 'rps-nirvana', 'descartado', {'state': 'TX', 'operationTypes': ['APP_BASED']}),
    ('a-one más unidades que drivers (n/e)', 'a-one-direct', 'elegible|revisar|alternativo', {'state': 'TX'}),
    ('a-one major violation', 'a-one-direct', 'descartado', {'state': 'TX', 'drivers': {'maxMajorViolations36m': 1}}),
    ('<2 años experiencia driver', 'amwins-nico', 'revisar|alternativo', {'state': 'TX', 'drivers': {'minCdlYears': 1}}),
    ('<2 años experiencia driver', 'rps-nico', 'revisar|alternativo', {'state': 'ID', 'drivers': {'minCdlYears': 1}}),
    ('usli driver 1 año', 'rps-usli', 'descartado', {'state': 'TX', 'drivers': {'minCdlYears': 1}}),
    ('northland amwins major', 'amwins-northland', 'descartado', {'state': 'TX', 'drivers': {'maxMajorViolations36m': 1}}),
    ('canal major violation', 'rps-canal-test-drive', 'descartado', {'state': 'TX', 'operationTypes': [], 'drivers': {'maxMajorViolations36m': 1}}),
    ('canal major violation', 'rps-canal-dump', 'descartado', {'state': 'TX', 'operationTypes': ['DUMP'], 'drivers': {'maxMajorViolations36m': 1}}),
    ('rps NV 2 majors', 'rps-travelers', 'descartado', {'state': 'TX', 'drivers': {'maxMajorViolations36m': 2}, 'yearsInBusiness': 0, 'newVenture': True}),
    ('NTL en CA', 'amwins-canopius', 'descartado', {'state': 'CA', 'requestedCoverages': ['NTL']}),
    ('NTL en IL', 'amwins-national-indemnity', 'descartado', {'state': 'IL', 'requestedCoverages': ['NTL']}),
    ('canopius GL en IL', 'amwins-canopius', 'descartado', {'state': 'IL', 'requestedCoverages': ['GL']}),
    ('canopius NTL en MI', 'amwins-canopius', 'descartado', {'state': 'MI', 'requestedCoverages': ['NTL']}),
    ('progressive blanket AI en GA', 'progressive-direct', 'descartado|alternativo', {'state': 'GA', 'blanketContracts': ['ADDITIONAL_INSURED']}),
    ('progressive blanket AI en TX', 'progressive-direct', 'elegible|revisar', {'state': 'TX', 'blanketContracts': ['ADDITIONAL_INSURED']}),
    ('nico hazmat ID (rps_4)', 'rps-nico', 'elegible|revisar', {'state': 'ID', 'commodities': ['HAZMAT']}),
    ('C&F rps RV amwins', 'amwins-northland', 'alternativo', {'state': 'TX', 'commodities': ['RV_TRAVEL_TRAILER']}),
    ('nico 2 de 2 licencias internacionales', 'amwins-nico', 'descartado', {'state': 'TX', 'drivers': {'internationalLicense': True, 'internationalLicensePct': 100}}),
    ('nico 60% mexicanos', 'amwins-nico', 'descartado', {'state': 'TX', 'drivers': {'mexicanLicense': True, 'mexicanLicensePct': 60}}),
    ('progressive solo TI', 'progressive-direct', 'descartado', {'state': 'TX', 'requestedCoverages': ['TI']}),
    ('progressive 3 unidades 2 drivers', 'progressive-direct', 'descartado', {'state': 'TX', 'powerUnits': 3, 'drivers': {'count': 2}}),
    ('canal straight = box truck', 'amwins-canal', 'descartado', {'state': 'TX', 'unitTypes': ['STRAIGHT_TRUCK']}),
    ('test drive acepta straight', 'rps-canal-test-drive', 'elegible|revisar', {'state': 'TX', 'unitTypes': ['STRAIGHT_TRUCK'], 'yearsInBusiness': 1, 'powerUnits': 1}),
    ('canal 1 año ya no es new venture', 'amwins-canal', 'elegible|revisar', {'state': 'TX', 'unitTypes': ['TRACTOR'], 'yearsInBusiness': 1, 'powerUnits': 1, 'radius': 'UNLIMITED', 'radiusMiles': 300, 'interstate': True}),
    ('canal 6 meses sí es new venture', 'amwins-canal', 'descartado', {'state': 'TX', 'unitTypes': ['TRACTOR'], 'yearsInBusiness': 0.5, 'powerUnits': 1, 'radius': 'UNLIMITED', 'radiusMiles': 300, 'interstate': True}),
    ('dump limpio en TX', 'amwins-northland', 'elegible|revisar', {'state': 'TX', 'operationTypes': ['DUMP'], 'unitTypes': ['DUMP_TRUCK'], 'yearsInBusiness': 8, 'powerUnits': 2, 'yearsWithoutLosses': 3, 'coverageLapse': False, 'drivers': {'youngestAge': 30, 'lowestLicenseClass': 'B'}}),
    ('dump con pérdidas en 36m', 'amwins-northland', 'descartado', {'state': 'OK', 'operationTypes': ['DUMP'], 'unitTypes': ['DUMP_TRUCK'], 'yearsInBusiness': 8, 'powerUnits': 2, 'yearsWithoutLosses': 2}),
    ('dump con lapso', 'amwins-northland', 'descartado', {'state': 'NM', 'operationTypes': ['DUMP'], 'unitTypes': ['DUMP_TRUCK'], 'yearsInBusiness': 8, 'powerUnits': 2, 'coverageLapse': True}),
    ('dump licencia clase C', 'amwins-northland', 'descartado', {'state': 'AR', 'operationTypes': ['DUMP'], 'unitTypes': ['DUMP_TRUCK'], 'yearsInBusiness': 8, 'powerUnits': 2, 'drivers': {'lowestLicenseClass': 'C'}}),
    ('dump fuera de los 4 estados', 'amwins-northland', 'revisar|alternativo', {'state': 'OH', 'operationTypes': ['DUMP'], 'unitTypes': ['DUMP_TRUCK'], 'yearsInBusiness': 8, 'powerUnits': 2, 'yearsWithoutLosses': 1}),
    ('rps: con 1 año sigue siendo new venture (rps_1)', 'rps-travelers', 'descartado', {'state': 'TX', 'unitTypes': ['HOTSHOT_RIG'], 'yearsInBusiness': 1}),
]


@pytest.mark.parametrize("nombre,market,esperado,perfil", CASOS, ids=[f"{c[0]} · {c[1]}" for c in CASOS])
def test_regla_del_texto(cat, nombre, market, esperado, perfil):
    base = dict(yearsInBusiness=5, powerUnits=3)
    assert _estado(cat, market, **{**base, **perfil}) in esperado.split("|")


@pytest.mark.parametrize("extra", [
    {}, {"yearsInBusiness": 0}, {"commodities": ["GENERAL_FREIGHT"], "requestedCoverages": ["AL", "MTC"]},
    {"operationTypes": ["AMAZON_DELIVERY"], "radius": "LOCAL", "interstate": False},
], ids=["solo vehículo", "new venture", "carga y coberturas", "reparto local"])
def test_box_truck_y_straight_truck_dan_lo_mismo(cat, extra):
    """Son sinónimos: ningún market puede responder distinto según cómo lo nombre el vendedor."""
    base = {"yearsInBusiness": 5, "powerUnits": 1, **extra}
    for state in ("TX", "CA", "FL", "GA", "OH"):
        for slug in [m["slug"] for m in cat.markets]:
            a, b = (_estado(cat, slug, state=state, unitTypes=[u], **base) for u in ("BOX_TRUCK", "STRAIGHT_TRUCK"))
            assert a == b, f"{slug} en {state}: box={a}, straight={b}"
