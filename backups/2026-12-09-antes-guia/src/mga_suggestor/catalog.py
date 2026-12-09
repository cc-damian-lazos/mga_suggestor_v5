"""Lectura del catálogo (organizations, guidelineSets, markets) para las tools.

El catálogo es pequeño (decenas de documentos), así que cada llamada carga una foto completa y
evalúa en Python. Eso permite explicar POR QUÉ se descarta cada market, cosa que una consulta
`find` de Mongo no puede decir. Si el catálogo crece mucho, `Catalog.from_mongo` puede
pre-filtrar con los índices de `markets` antes de evaluar.
"""
from __future__ import annotations

import difflib
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from bson import ObjectId
from pymongo.database import Database

META_SET_FIELDS = {"slug", "scope", "ownerOrg", "carrierOrg", "program", "displayName", "capturedAt",
                   "sourceVersion", "effectiveFrom", "effectiveTo", "status", "needsReview", "reviewNotes",
                   "_id", "createdAt", "updatedAt", "__v"}


@dataclass
class Catalog:
    orgs: dict[Any, dict]      # _id -> doc
    sets: dict[Any, dict]      # _id -> doc
    markets: list[dict]

    @classmethod
    def from_docs(cls, docs: dict[str, list[dict]]) -> "Catalog":
        return cls({o["_id"]: o for o in docs.get("organizations", [])},
                   {s["_id"]: s for s in docs.get("guidelineSets", [])},
                   sorted(docs.get("markets", []), key=lambda m: m["slug"]))

    @classmethod
    def from_mongo(cls, db: Database) -> "Catalog":
        return cls.from_docs({c: list(db[c].find({})) for c in ("organizations", "guidelineSets", "markets")})

    def agency_states(self) -> list[str]:
        """Estados donde la agencia puede vender (organización 'agencia'). Vacío = no registrados."""
        return next((o.get("licensedStates") or [] for o in self.orgs.values() if o["slug"] == "agencia"), [])

    # ---- búsquedas
    def market(self, slug: str) -> dict:
        for m in self.markets:
            if m["slug"] == slug:
                return m
        raise LookupError(_not_found("market", slug, [m["slug"] for m in self.markets]))

    def org(self, slug: str) -> dict:
        for o in self.orgs.values():
            if o["slug"] == slug:
                return o
        raise LookupError(_not_found("organización", slug, [o["slug"] for o in self.orgs.values()]))

    def org_name(self, oid) -> str | None:
        o = self.orgs.get(oid)
        return o.get("name") if o else None

    def chain(self, market: dict) -> list[dict]:
        """guidelineSets del market en orden de precedencia (general → específico)."""
        return [self.sets[i] for i in market.get("guidelineSets", []) if i in self.sets]

    # ---- serialización para el cliente MCP
    def plain(self, value: Any) -> Any:
        """ObjectId → slug, fechas → ISO; quita _id internos y metadatos de Mongo."""
        if isinstance(value, ObjectId):
            for coll in (self.orgs, self.sets):
                if value in coll:
                    return coll[value]["slug"]
            return str(value)
        if isinstance(value, datetime):
            return value.date().isoformat() if value.hour == value.minute == 0 else value.isoformat()
        if isinstance(value, dict):
            return {k: self.plain(v) for k, v in value.items() if k not in ("_id", "__v", "createdAt", "updatedAt")}
        if isinstance(value, list):
            return [self.plain(v) for v in value]
        return value


def _not_found(what: str, slug: str, options: list[str]) -> str:
    close = difflib.get_close_matches(slug, options, n=5, cutoff=0.4)
    hint = f" ¿Quisiste decir: {', '.join(close)}?" if close else ""
    return f"No existe {what} '{slug}'.{hint}"
