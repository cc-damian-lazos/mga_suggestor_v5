"""Escritura en MongoDB: colecciones con validador, índices y upsert por slug."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from pymongo import ASCENDING, DESCENDING, ReplaceOne
from pymongo.database import Database
from pymongo.errors import CollectionInvalid

from ..schema import COLLECTIONS, load_schemas


@dataclass
class WriteReport:
    upserted: dict[str, int] = field(default_factory=dict)
    replaced: dict[str, int] = field(default_factory=dict)
    orphans: dict[str, list[str]] = field(default_factory=dict)  # en la base pero no en los archivos
    pruned: dict[str, int] = field(default_factory=dict)


def existing_ids(db: Database) -> dict[str, dict[str, dict[str, Any]]]:
    return {
        c: {d["slug"]: d for d in db[c].find({}, {"slug": 1, "createdAt": 1})}
        for c in COLLECTIONS if c in db.list_collection_names()
    }


def ensure_collections(db: Database) -> None:
    """Crea cada colección con su validador $jsonSchema (o lo actualiza) y sus índices."""
    names = set(db.list_collection_names())
    for cs in load_schemas().values():
        validator = cs.mongo_validator()
        if cs.collection in names:
            db.command("collMod", cs.collection, validator=validator,
                       validationLevel="strict", validationAction="error")
        else:
            try:
                db.create_collection(cs.collection, validator=validator,
                                     validationLevel="strict", validationAction="error")
            except CollectionInvalid:
                pass
        coll = db[cs.collection]
        for ix in cs.indexes:
            keys = [(f, ASCENDING if d == 1 else DESCENDING) for f, d in ix["fields"].items()]
            opts = {k: v for k, v in (ix.get("options") or {}).items() if k in ("unique", "sparse", "name")}
            coll.create_index(keys, **opts)


def write(db: Database, docs: dict[str, list[dict[str, Any]]], prune: bool = False) -> WriteReport:
    rep = WriteReport()
    ensure_collections(db)
    for coll in COLLECTIONS:  # orden: organizations -> guidelineSets -> markets
        batch = docs.get(coll, [])
        if batch:
            res = db[coll].bulk_write([ReplaceOne({"slug": d["slug"]}, d, upsert=True) for d in batch],
                                      ordered=True)
            rep.upserted[coll] = res.upserted_count
            rep.replaced[coll] = res.matched_count
        loaded = {d["slug"] for d in batch}
        orphans = sorted(set(db[coll].distinct("slug")) - loaded)
        if orphans:
            rep.orphans[coll] = orphans
            if prune:
                rep.pruned[coll] = db[coll].delete_many({"slug": {"$in": orphans}}).deleted_count
    return rep
