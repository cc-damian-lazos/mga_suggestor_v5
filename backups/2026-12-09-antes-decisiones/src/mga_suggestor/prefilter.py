"""Proyecciones deterministas guidelineSets -> markets.prefilter.

Hoy solo `prefilter.additionalContracts` se calcula de forma automática; el resto del
prefilter está redactado a mano en los documentos oficiales y el cargador lo respeta.
El cargador usa estas funciones para VERIFICAR que lo guardado coincide con la cadena.
"""
from __future__ import annotations

from typing import Any, Iterable, Mapping

OK = {"accepted", "case_by_case", "preferred"}


def project_additional_contracts(chain: Iterable[Mapping[str, Any]]) -> dict[str, list[str]]:
    """Reglas (aprobadas 2026-12-03, ver docs/08 y docs/07):

    - Se juntan los items por `type` a lo largo de la cadena; un set posterior reemplaza
      los items del mismo `type` de los anteriores.
    - offered: disposition accepted/case_by_case/preferred, o disposition ausente con
      scheduledDisposition OK, o se ofrece blanket.
    - blanketOffered: blanketDisposition OK, o issuance blanket/both sin blanket ni
      disposition excluidos.
    - blanketNotOffered: blanketDisposition excluded y no se ofrece blanket.
    - notOffered: no se ofrece y disposition excluded.
    """
    merged: dict[str, list[Mapping[str, Any]]] = {}
    for gs in chain:
        by_type: dict[str, list[Mapping[str, Any]]] = {}
        for item in (gs.get("additionalContracts") or {}).get("items") or []:
            by_type.setdefault(item["type"], []).append(item)
        merged.update(by_type)

    out: dict[str, list[str]] = {"offered": [], "blanketOffered": [], "blanketNotOffered": [], "notOffered": []}
    for t, items in merged.items():
        blanket = any(
            i.get("blanketDisposition") in OK
            or (i.get("issuance") in ("blanket", "both")
                and i.get("blanketDisposition") != "excluded"
                and i.get("disposition") != "excluded")
            for i in items
        )
        offered = blanket or any(
            i.get("disposition") in OK
            or (i.get("disposition") is None and i.get("scheduledDisposition") in OK)
            for i in items
        )
        if offered:
            out["offered"].append(t)
        if blanket:
            out["blanketOffered"].append(t)
        if not blanket and any(i.get("blanketDisposition") == "excluded" for i in items):
            out["blanketNotOffered"].append(t)
        if not offered and any(i.get("disposition") == "excluded" for i in items):
            out["notOffered"].append(t)
    return out


def additional_contracts_drift(stored: Mapping[str, Any] | None,
                               expected: Mapping[str, list[str]]) -> list[str]:
    """Diferencias entre prefilter.additionalContracts guardado y el proyectado (vacío = coincide)."""
    stored = stored or {}
    diffs = []
    for key, exp in expected.items():
        got = list(stored.get(key) or [])
        if sorted(got) != sorted(exp):
            diffs.append(f"{key}: guardado {got} vs cadena {exp}")
    return diffs
