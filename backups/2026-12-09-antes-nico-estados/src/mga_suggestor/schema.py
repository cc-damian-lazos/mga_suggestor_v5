"""Esquemas de colección generados desde Mongoose (`guidelines/schema/generated/`).

Un solo JSON Schema por colección sirve para tres cosas:
  1. validar los documentos FUENTE (official/*.json: refs como slug, fechas como string);
  2. aplicar los defaults de Mongoose a lo que falte;
  3. derivar el validador `$jsonSchema` que MongoDB aplica a cada escritura.
"""
from __future__ import annotations

import copy
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import cache
from typing import Any, Callable

from jsonschema import Draft202012Validator

from .paths import generated_schema_dir

# modelo Mongoose -> colección
COLLECTIONS = ("organizations", "guidelineSets", "markets")


@dataclass(frozen=True)
class CollectionSchema:
    collection: str
    model: str
    schema: dict[str, Any]

    @property
    def indexes(self) -> list[dict[str, Any]]:
        return self.schema.get("x-indexes", [])

    def source_errors(self, doc: dict[str, Any]) -> list[str]:
        """Errores de estructura/vocabulario del documento fuente (vacío = válido)."""
        v = Draft202012Validator(self.schema)
        out = []
        for e in sorted(v.iter_errors(doc), key=lambda e: list(e.absolute_path)):
            where = _fmt_path(e.absolute_path)
            out.append(f"{where}: {e.message}" if where else e.message)
        return out

    def apply_defaults(self, doc: dict[str, Any]) -> dict[str, Any]:
        """Copia de `doc` con los defaults de Mongoose donde la clave falta (null se respeta)."""
        doc = copy.deepcopy(doc)
        _apply_defaults(self.schema, doc)
        return doc

    def mongo_validator(self) -> dict[str, Any]:
        return {"$jsonSchema": _to_bson_schema(self.schema)}


@cache
def load_schemas() -> dict[str, CollectionSchema]:
    out = {}
    for name in COLLECTIONS:
        path = generated_schema_dir() / f"{name}.schema.json"
        if not path.exists():
            raise FileNotFoundError(
                f"Falta {path}. Genera los esquemas con `npm run gen:schema` en guidelines/."
            )
        s = json.loads(path.read_text(encoding="utf-8"))
        out[name] = CollectionSchema(collection=s["x-collection"], model=s["title"], schema=s)
    return out


def model_to_collection() -> dict[str, str]:
    return {c.model: c.collection for c in load_schemas().values()}


# ---------------------------------------------------------------- recorridos

def _fmt_path(parts) -> str:
    s = ""
    for p in parts:
        s += f"[{p}]" if isinstance(p, int) else (f".{p}" if s else str(p))
    return s


def _types(node: dict[str, Any]) -> list[str]:
    t = node.get("type", [])
    return [t] if isinstance(t, str) else list(t)


def _apply_defaults(node: dict[str, Any], value: Any) -> None:
    if isinstance(value, dict) and "properties" in node:
        for key, child in node["properties"].items():
            if key not in value:
                if "default" in child:
                    value[key] = copy.deepcopy(child["default"])
                elif child.get("x-kind") == "nested":
                    # objeto anidado simple: Mongoose lo materializa si algún hijo tiene default
                    probe: dict[str, Any] = {}
                    _apply_defaults(child, probe)
                    if probe:
                        value[key] = probe
                    continue
                else:
                    continue
            _apply_defaults(child, value[key])
    elif isinstance(value, list) and "items" in node:
        for item in value:
            _apply_defaults(node["items"], item)


def walk_typed(node: dict[str, Any], value: Any, fn: Callable[[dict[str, Any], Any, tuple], Any],
               path: tuple = ()) -> Any:
    """Recorre `value` guiado por el esquema; `fn(nodo, valor, ruta)` puede devolver un reemplazo.

    Se usa para convertir refs (slug -> ObjectId) y fechas (string -> datetime).
    """
    if isinstance(value, dict) and "properties" in node:
        for key, child in node["properties"].items():
            if key in value:
                value[key] = walk_typed(child, value[key], fn, path + (key,))
        if isinstance(node.get("additionalProperties"), dict):
            for key in list(value):
                value[key] = walk_typed(node["additionalProperties"], value[key], fn, path + (key,))
        return value
    if isinstance(value, list) and "items" in node:
        return [walk_typed(node["items"], v, fn, path + (i,)) for i, v in enumerate(value)]
    return fn(node, value, path)


def parse_date(value: str) -> datetime:
    """'2025-12-01' o ISO completo -> datetime UTC (como lo castea Mongoose)."""
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


_JSON_TO_BSON = {"string": "string", "number": "number", "boolean": "bool",
                 "object": "object", "array": "array", "null": "null"}
_DROP = {"$schema", "$comment", "title", "format", "default", "description"}


def _to_bson_schema(node: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    types = _types(node)
    special = node.get("x-bsonType")
    if special:
        bson = [special] + (["null"] if "null" in types else [])
    else:
        bson = [_JSON_TO_BSON[t] for t in types]
    if bson:
        out["bsonType"] = bson[0] if len(bson) == 1 else bson
    for key, val in node.items():
        if key in _DROP or key == "type" or key.startswith("x-"):
            continue
        if key == "properties":
            out[key] = {k: _to_bson_schema(v) for k, v in val.items()}
        elif key == "items":
            out[key] = _to_bson_schema(val)
        elif key == "additionalProperties" and isinstance(val, dict):
            out[key] = _to_bson_schema(val)
        else:
            out[key] = val
    return out
