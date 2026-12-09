"""Lee los documentos oficiales, los valida y arma lo que se va a escribir en MongoDB.

Nada aquí toca la base de datos: `build_plan` es puro y se puede correr en seco.
"""
from __future__ import annotations

import copy
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from bson import ObjectId

from ..prefilter import additional_contracts_drift, project_additional_contracts
from ..schema import load_schemas, model_to_collection, parse_date, walk_typed

ORG_LIST_FIELDS = ("aliases", "notes", "contacts", "agencyCodes", "licensedStates")
ORG_NAME_FIELDS = ("name", "legalName")
NO_INFO = {None, "unknown"}


@dataclass
class Plan:
    # colección -> slug -> documento fuente (forma JSON, ya fusionado)
    docs: dict[str, dict[str, dict[str, Any]]] = field(
        default_factory=lambda: {"organizations": {}, "guidelineSets": {}, "markets": {}})
    origin: dict[tuple[str, str], list[str]] = field(default_factory=dict)  # (colección, slug) -> archivos
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    org_conflicts: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors

    def count(self) -> dict[str, int]:
        return {c: len(d) for c, d in self.docs.items()}


def build_plan(files: list[Path]) -> Plan:
    plan = Plan()
    schemas = load_schemas()

    for path in sorted(files):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            plan.errors.append(f"{path.name}: JSON inválido ({e})")
            continue
        for coll in data:
            if coll not in plan.docs:
                plan.errors.append(f"{path.name}: sección desconocida '{coll}'")
        for coll in plan.docs:
            for doc in data.get(coll, []):
                slug = doc.get("slug")
                if not slug:
                    plan.errors.append(f"{path.name}: {coll} sin slug")
                    continue
                key = (coll, slug)
                if slug in plan.docs[coll]:
                    if coll == "organizations":
                        _merge_org(plan, plan.docs[coll][slug], doc, plan.origin[key][0], path.name)
                    else:
                        plan.errors.append(
                            f"{coll}/{slug}: slug duplicado en {plan.origin[key][0]} y {path.name}")
                    plan.origin[key].append(path.name)
                else:
                    plan.docs[coll][slug] = copy.deepcopy(doc)
                    plan.origin[key] = [path.name]

    # 1) estructura y vocabularios
    for coll, docs in plan.docs.items():
        for slug, doc in docs.items():
            for err in schemas[coll].source_errors(doc):
                plan.errors.append(f"{_src(plan, coll, slug)} {coll}/{slug}: {err}")

    # 2) referencias entre documentos (slug -> debe existir)
    m2c = model_to_collection()
    for coll, docs in plan.docs.items():
        for slug, doc in docs.items():
            def check(node, value, path, coll=coll, slug=slug):
                ref = node.get("x-ref")
                if ref and isinstance(value, str) and value not in plan.docs[m2c[ref]]:
                    plan.errors.append(f"{_src(plan, coll, slug)} {coll}/{slug}: "
                                       f"{'.'.join(map(str, path))} -> '{value}' no existe en {m2c[ref]}")
                return value
            walk_typed(schemas[coll].schema, copy.deepcopy(doc), check)

    # 3) coherencia de markets
    sets = plan.docs["guidelineSets"]
    for slug, m in plan.docs["markets"].items():
        chain = m.get("guidelineSets") or []
        if m.get("mgaGeneralSet") and m["mgaGeneralSet"] not in chain:
            plan.errors.append(f"{_src(plan, 'markets', slug)} markets/{slug}: "
                               f"mgaGeneralSet '{m['mgaGeneralSet']}' no está en guidelineSets")
        pf = m.get("prefilter") or {}
        for v in pf.get("stateVariants") or []:
            merged = {k: val for k, val in pf.items() if k != "stateVariants"} | (v.get("replace") or {})
            for err in schemas["markets"].source_errors({**m, "prefilter": merged}):
                plan.errors.append(f"{_src(plan, 'markets', slug)} markets/{slug}: stateVariants {v.get('states')}: {err}")
        if any(s not in sets for s in chain):
            continue  # ya reportado como referencia rota
        expected = project_additional_contracts(sets[s] for s in chain)
        for d in additional_contracts_drift((m.get("prefilter") or {}).get("additionalContracts"), expected):
            plan.errors.append(f"{_src(plan, 'markets', slug)} markets/{slug}: "
                               f"prefilter.additionalContracts desalineado con la cadena — {d}")

        for st in _excluded_states_leaked(m.get("prefilter") or {}, [sets[s] for s in chain]):
            plan.errors.append(f"{_src(plan, 'markets', slug)} markets/{slug}: {st}")

    # 4) avisos (no bloquean): pendientes de revisión
    for coll in ("guidelineSets", "markets"):
        for slug, doc in plan.docs[coll].items():
            n = _count_needs_review(doc)
            if n:
                plan.warnings.append(f"{coll}/{slug}: {n} marca(s) needsReview pendientes")
    return plan


def _excluded_states_leaked(prefilter: dict, chain: list[dict]) -> list[str]:
    """Estados que un set de la cadena excluye pero el prefilter sigue ofreciendo.

    Un set posterior (más específico) que liste el estado explícitamente gana sobre la exclusión.
    """
    excluded: dict[str, str] = {}
    for gs in chain:
        access = ((gs.get("accessStates") or {}).get("states")) or {}
        for st in access.get("states") or []:
            excluded.pop(st, None)
        for st in access.get("excluded") or []:
            excluded[st] = gs["slug"]
    if prefilter.get("statesMode") == "all_licensed":
        leaked = set(excluded) - set(prefilter.get("excludedStates") or [])
    else:
        leaked = set(excluded) & set(prefilter.get("states") or [])
    return [f"{st} está excluido por '{excluded[st]}' pero el prefilter lo ofrece" for st in sorted(leaked)]


def materialize(plan: Plan, existing: dict[str, dict[str, dict[str, Any]]],
                now: datetime | None = None) -> dict[str, list[dict[str, Any]]]:
    """Convierte la forma fuente en documentos MongoDB.

    `existing[colección][slug] = {"_id": ..., "createdAt": ...}` de lo que ya está en la base:
    se reutiliza el `_id` para que las referencias sigan siendo estables entre cargas.
    """
    now = now or datetime.now(timezone.utc)
    schemas = load_schemas()
    m2c = model_to_collection()
    ids = {
        coll: {slug: (existing.get(coll, {}).get(slug) or {}).get("_id") or ObjectId() for slug in docs}
        for coll, docs in plan.docs.items()
    }
    out: dict[str, list[dict[str, Any]]] = {}
    for coll, docs in plan.docs.items():
        out[coll] = []
        for slug, src in docs.items():
            doc = schemas[coll].apply_defaults(src)

            def convert(node, value, path):
                if isinstance(value, str):
                    if node.get("x-ref"):
                        return ids[m2c[node["x-ref"]]][value]
                    if node.get("x-bsonType") == "date":
                        return parse_date(value)
                return value

            doc = walk_typed(schemas[coll].schema, doc, convert)
            prev = existing.get(coll, {}).get(slug) or {}
            doc["_id"] = ids[coll][slug]
            doc["createdAt"] = prev.get("createdAt") or now
            doc["updatedAt"] = now
            out[coll].append(doc)
    return out


# ---------------------------------------------------------------- helpers

def _src(plan: Plan, coll: str, slug: str) -> str:
    return "[" + ", ".join(plan.origin.get((coll, slug), ["?"])) + "]"


def _count_needs_review(value: Any) -> int:
    if isinstance(value, dict):
        return int(value.get("needsReview") is True) + sum(_count_needs_review(v) for v in value.values())
    if isinstance(value, list):
        return sum(_count_needs_review(v) for v in value)
    return 0


def _merge_org(plan: Plan, base: dict[str, Any], other: dict[str, Any], base_file: str, other_file: str) -> None:
    """Fusiona la misma organización descrita en dos archivos.

    Listas: unión sin duplicados. Escalares: si solo uno tiene dato (o el otro dice
    'unknown'), se toma ese. Si ambos tienen datos distintos se conserva el primero, el
    otro nombre pasa a `aliases` y el conflicto queda escrito en `notes` (no se pierde nada).
    """
    slug = base["slug"]
    for key, val in other.items():
        if key in ORG_LIST_FIELDS:
            cur = base.setdefault(key, [])
            for v in val or []:
                if v not in cur:
                    cur.append(v)
            continue
        cur = base.get(key)
        if val in NO_INFO or val == cur:
            continue
        if cur in NO_INFO:
            base[key] = val
            continue
        msg = (f"Fuentes en conflicto — {key}: '{cur}' ({base_file}) vs '{val}' ({other_file}); "
               f"se conservó el primero.")
        plan.org_conflicts.append(f"organizations/{slug}: {msg}")
        base.setdefault("notes", []).append(msg)
        if key in ORG_NAME_FIELDS:
            aliases = base.setdefault("aliases", [])
            if val not in aliases:
                aliases.append(val)
