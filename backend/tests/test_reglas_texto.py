"""Reglas escritas en los guidelines que el buscador debe aplicar (auditoría texto vs. ficha).

Cada caso: cliente, market y el resultado esperado. El cliente base lleva 5 años y 3 unidades.
"""
from __future__ import annotations

import pytest

from test_casos import _estado, _motivos, cat  # noqa: F401  (cat es un fixture)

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
    ('pegaso cliente base', 'nexus-pegaso-rrg', 'elegible', {'state': 'TX', 'unitTypes': ['TRACTOR']}),
    ('pegaso estado fuera', 'nexus-pegaso-rrg', 'descartado', {'state': 'GA'}),
    ('pegaso más de 75 unidades', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'powerUnits': 80}),
    ('pegaso 5 unidades no pide reasegurador', 'nexus-pegaso-rrg', 'elegible', {'state': 'TX', 'powerUnits': 5}),
    ('pegaso 6 unidades pide reasegurador', 'nexus-pegaso-rrg', 'revisar', {'state': 'TX', 'powerUnits': 6}),
    ('pegaso NV 4 unidades', 'nexus-pegaso-rrg', 'elegible|revisar', {'state': 'TX', 'yearsInBusiness': 0, 'powerUnits': 4}),
    ('pegaso NV 5 unidades', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'yearsInBusiness': 0, 'powerUnits': 5}),
    ('pegaso NV 1 año de CDL', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'yearsInBusiness': 0, 'drivers': {'minCdlYears': 1}}),
    ('pegaso NV conductor 22', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'yearsInBusiness': 0, 'drivers': {'youngestAge': 22}}),
    ('pegaso conductor 20', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'drivers': {'youngestAge': 20}}),
    ('pegaso box truck licencia C', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'unitTypes': ['BOX_TRUCK'], 'drivers': {'lowestLicenseClass': 'C'}}),
    ('pegaso straight truck licencia C', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'unitTypes': ['STRAIGHT_TRUCK'], 'drivers': {'lowestLicenseClass': 'C'}}),
    ('pegaso box truck licencia B', 'nexus-pegaso-rrg', 'revisar', {'state': 'TX', 'unitTypes': ['BOX_TRUCK'], 'drivers': {'lowestLicenseClass': 'B'}}),
    ('pegaso pickup', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'unitTypes': ['PICKUP']}),
    ('pegaso hazmat', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'commodities': ['HAZMAT']}),
    ('pegaso private carrier arena', 'nexus-pegaso-rrg', 'revisar', {'state': 'TX', 'operationTypes': ['PRIVATE_CARRIER'], 'commodities': ['SAND_GRAVEL']}),
    ('pegaso private carrier tierra', 'nexus-pegaso-rrg', 'revisar', {'state': 'TX', 'operationTypes': ['PRIVATE_CARRIER'], 'commodities': ['DIRT']}),
    ('pegaso private carrier DSG', 'nexus-pegaso-rrg', 'revisar', {'state': 'TX', 'operationTypes': ['PRIVATE_CARRIER'], 'commodities': ['DSG']}),
    ('pegaso private carrier arena como operación', 'nexus-pegaso-rrg', 'revisar', {'state': 'TX', 'operationTypes': ['PRIVATE_CARRIER', 'SAND_GRAVEL']}),
    ('pegaso private carrier cemento', 'nexus-pegaso-rrg', 'revisar', {'state': 'TX', 'operationTypes': ['PRIVATE_CARRIER'], 'commodities': ['CEMENT']}),
    ('pegaso private carrier carga general', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'operationTypes': ['PRIVATE_CARRIER'], 'commodities': ['GENERAL_FREIGHT']}),
    ('pegaso troncos = logging', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'commodities': ['TIMBER_LOGS']}),
    ('pegaso logging', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'operationTypes': ['LOGGING']}),
    ('pegaso lumber', 'nexus-pegaso-rrg', 'elegible', {'state': 'TX', 'commodities': ['LUMBER']}),
    ('pegaso NV conductor 23', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'yearsInBusiness': 0, 'drivers': {'youngestAge': 23}}),
    ('pegaso NV conductor 24', 'nexus-pegaso-rrg', 'elegible|revisar', {'state': 'TX', 'yearsInBusiness': 0, 'drivers': {'youngestAge': 24}}),
    ('pegaso loss ratio 60%', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'lossRatioPct': 60}),
    ('pegaso solo TI', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'requestedCoverages': ['TI']}),
    ('pegaso IL intraestatal', 'nexus-pegaso-rrg', 'descartado', {'state': 'IL', 'interstate': False}),
    ('pegaso 4 violaciones menores', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'drivers': {'maxMinorViolations36m': 4}}),
    ('pegaso 2 accidentes', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'drivers': {'maxAccidents36m': 2}}),
    ('pegaso unidad de más de 35 años', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'oldestModelYear': 1985}),
    ('pegaso más unidades que drivers', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'drivers': {'count': 2}}),
    ('pegaso dueño excluido', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'drivers': {'ownerExcluded': True}}),
    ('pegaso UIIA', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'additionalContracts': ['UIIA']}),
    ('pegaso AI blanket', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'blanketContracts': ['ADDITIONAL_INSURED']}),
    ('troncos = logging excluido', 'rps-crum-forster', 'descartado', {'state': 'TX', 'commodities': ['TIMBER_LOGS']}),
    ('lumber no es logging', 'rps-crum-forster', 'elegible|revisar|alternativo', {'state': 'TX', 'commodities': ['LUMBER']}),
    ('excluye lumber products', 'rps-usli', 'descartado', {'state': 'TX', 'commodities': ['LUMBER']}),
    ('excluye lumber products', 'rps-lloyds-atrium', 'descartado', {'state': 'TX', 'commodities': ['LUMBER']}),
    ('troncos = logging excluido', 'rps-nirvana', 'descartado', {'state': 'TX', 'commodities': ['TIMBER_LOGS']}),
    ('lumber no es logging', 'rps-nirvana', 'elegible|revisar|alternativo', {'state': 'TX', 'commodities': ['LUMBER']}),
    ('arena como operación', 'a-one-direct', 'descartado', {'state': 'TX', 'operationTypes': ['SAND_GRAVEL']}),
    ('tierra entra al programa de dumps', 'rps-canal-dump', 'elegible|revisar', {'state': 'TX', 'commodities': ['DIRT']}),
    ('pegaso lapso se revisa', 'nexus-pegaso-rrg', 'revisar', {'state': 'TX', 'coverageLapse': True}),
    ('pegaso sin lapso', 'nexus-pegaso-rrg', 'elegible', {'state': 'TX', 'coverageLapse': False}),
    ('pegaso unidad liviana', 'nexus-pegaso-rrg', 'revisar', {'state': 'TX', 'unitTypes': ['MIXER'], 'minGvwLbs': 15000}),
    ('pegaso flota liviana', 'nexus-pegaso-rrg', 'revisar', {'state': 'TX', 'maxGvwLbs': 15000}),
    ('pegaso unidad pesada', 'nexus-pegaso-rrg', 'elegible', {'state': 'TX', 'unitTypes': ['MIXER'], 'minGvwLbs': 33000}),
    ('pegaso más drivers que unidades', 'nexus-pegaso-rrg', 'revisar', {'state': 'TX', 'drivers': {'count': 5}}),
    ('pegaso TI sin MTC', 'nexus-pegaso-rrg', 'revisar', {'state': 'TX', 'requestedCoverages': ['AL', 'TI']}),
    ('pegaso TI con MTC', 'nexus-pegaso-rrg', 'elegible', {'state': 'TX', 'requestedCoverages': ['AL', 'TI', 'MTC']}),
    ('pegaso TI con cargo', 'nexus-pegaso-rrg', 'elegible', {'state': 'TX', 'requestedCoverages': ['AL', 'TI', 'CARGO']}),
    ('pegaso DUI hace 2 años', 'nexus-pegaso-rrg', 'descartado', {'state': 'TX', 'drivers': {'monthsSinceDrugAlcoholViolation': 24}}),
    ('pegaso DUI hace 6 años', 'nexus-pegaso-rrg', 'elegible', {'state': 'TX', 'drivers': {'drugAlcoholViolation': True, 'monthsSinceDrugAlcoholViolation': 72}}),
    ('pegaso sin DUI', 'nexus-pegaso-rrg', 'elegible', {'state': 'TX', 'drivers': {'drugAlcoholViolation': False}}),
    ('nat indemnity TX con lapso', 'amwins-national-indemnity', 'descartado', {'state': 'TX', 'yearsInBusiness': 8, 'coverageLapse': True}),
    ('nat indemnity dumps con lapso', 'amwins-national-indemnity', 'descartado', {'state': 'OK', 'yearsInBusiness': 8, 'operationTypes': ['DUMP'], 'coverageLapse': True}),
    ('nat indemnity lapso fuera de TX sin dumps', 'amwins-national-indemnity', 'elegible|revisar|alternativo', {'state': 'CA', 'yearsInBusiness': 8, 'commodities': ['GENERAL_FREIGHT'], 'coverageLapse': True}),
    ('a-one box truck liviano', 'a-one-direct', 'descartado', {'state': 'TX', 'unitTypes': ['BOX_TRUCK'], 'minGvwLbs': 18000}),
    ('a-one box truck 20k', 'a-one-direct', 'elegible|revisar', {'state': 'TX', 'unitTypes': ['BOX_TRUCK'], 'minGvwLbs': 20000}),
    ('a-one van liviana', 'a-one-direct', 'descartado', {'state': 'TX', 'unitTypes': ['VAN'], 'minGvwLbs': 20000}),
    ('iat rps DUI reciente', 'rps-iat', 'descartado', {'state': 'TX', 'drivers': {'monthsSinceDrugAlcoholViolation': 12}}),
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


@pytest.mark.parametrize("extra", [
    {}, {"yearsInBusiness": 0}, {"operationTypes": ["PRIVATE_CARRIER"]},
    {"operationTypes": ["DUMP"], "unitTypes": ["DUMP_TRUCK"]},
], ids=["solo carga", "new venture", "private carrier", "dump"])
def test_tierra_arena_grava_y_dsg_dan_lo_mismo(cat, extra):
    """DSG, dirt y sand & gravel son la misma carga: ningún market puede responder distinto."""
    base = {"yearsInBusiness": 5, "powerUnits": 1, **extra}
    for state in ("TX", "CA", "FL", "GA", "OH"):
        for slug in [m["slug"] for m in cat.markets]:
            estados = {c: _estado(cat, slug, state=state, commodities=[c], **base)
                       for c in ("SAND_GRAVEL", "DIRT", "DSG")}
            assert len(set(estados.values())) == 1, f"{slug} en {state}: {estados}"


@pytest.mark.parametrize("market,perfil,motivo", [
    ("amwins-canal", {"yearsInBusiness": 1.5, "powerUnits": 1, "drivers": {"count": 2}}, "igual al de drivers"),
    ("amwins-canal-test-drive", {"yearsInBusiness": 1.5, "powerUnits": 1, "drivers": {"count": 2}}, "igual al de drivers"),
    ("rps-iat", {"drivers": {"monthsSinceDrugAlcoholViolation": 72}}, "vehículo comercial"),
    ("nexus-pegaso-rrg", {}, "confirmar violaciones por drogas o alcohol"),
    ("nexus-pegaso-rrg", {"unitTypes": ["MIXER"]}, "peso (GVW) de la unidad más liviana"),
], ids=["canal", "canal test drive", "iat DUI antiguo", "pegaso pregunta DUI", "pegaso pregunta peso"])
def test_regla_explica_el_motivo(cat, market, perfil, motivo):
    assert motivo in _motivos(cat, market, **{"state": "TX", "yearsInBusiness": 5, "powerUnits": 3, **perfil})


def test_a_un_tracto_no_se_le_pregunta_el_peso(cat):
    motivos = _motivos(cat, "nexus-pegaso-rrg", state="TX", yearsInBusiness=5, powerUnits=3, unitTypes=["TRACTOR"])
    assert "GVW" not in motivos
