"""`mga-load`: valida los documentos oficiales y los carga en MongoDB.

Ejemplos:
    mga-load --dry-run                      # solo valida y muestra el reporte
    mga-load                                # carga todo official/*.json
    mga-load --db mga_suggestor_test        # otra base
    mga-load --prune                        # además borra lo que ya no está en los archivos

Conexión: --uri o MONGODB_URI (default mongodb://localhost:27017); base: --db o MONGODB_DB.
Si hay CUALQUIER error de validación no se escribe nada.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from pymongo import MongoClient
from pymongo.errors import OperationFailure, PyMongoError

from ..paths import official_dir
from .mongo import existing_ids, write
from .plan import build_plan, materialize


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="mga-load", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", type=Path, help="archivos a cargar (default: official/*.json)")
    ap.add_argument("--uri", default=os.environ.get("MONGODB_URI", "mongodb://localhost:27017"))
    ap.add_argument("--db", default=os.environ.get("MONGODB_DB", "mga_suggestor"))
    ap.add_argument("--dry-run", action="store_true", help="validar sin escribir")
    ap.add_argument("--prune", action="store_true", help="borrar documentos que ya no están en los archivos")
    ap.add_argument("-v", "--verbose", action="store_true", help="mostrar todos los avisos")
    args = ap.parse_args(argv)

    files = args.files or sorted(official_dir().glob("*.json"))
    if not files:
        print(f"No hay archivos en {official_dir()}", file=sys.stderr)
        return 2

    plan = build_plan(files)
    print(f"Archivos: {', '.join(f.name for f in files)}")
    print("Documentos: " + ", ".join(f"{c}={n}" for c, n in plan.count().items()))
    if plan.org_conflicts:
        print(f"\nOrganizaciones repetidas con datos distintos ({len(plan.org_conflicts)}), "
              "registradas en su campo notes:")
        for c in plan.org_conflicts:
            print("  ~", c)
    if plan.warnings:
        print(f"\nAvisos ({len(plan.warnings)}):")
        for w in plan.warnings if args.verbose else plan.warnings[:10]:
            print("  !", w)
        if not args.verbose and len(plan.warnings) > 10:
            print(f"  … {len(plan.warnings) - 10} más (usa -v)")
    if plan.errors:
        print(f"\nERRORES ({len(plan.errors)}) — no se escribió nada:")
        for e in plan.errors:
            print("  ✗", e)
        return 1
    print("\nValidación OK.")
    if args.dry_run:
        return 0

    client = MongoClient(args.uri, serverSelectionTimeoutMS=5000, tz_aware=True)
    db = client[args.db]
    try:
        docs = materialize(plan, existing_ids(db))
        rep = write(db, docs, prune=args.prune)
    except OperationFailure as e:
        details = (e.details or {}).get("writeErrors") or e.details
        print(f"\nMongoDB rechazó la escritura: {e}\n{details}", file=sys.stderr)
        return 1
    except PyMongoError as e:
        print(f"\nNo se pudo conectar/escribir en MongoDB ({args.uri}): {e.__class__.__name__}: "
              f"{str(e).split(',')[0]}", file=sys.stderr)
        return 1
    print(f"\nEscrito en {args.db}:")
    for c in docs:
        print(f"  {c}: {rep.upserted.get(c, 0)} nuevos, {rep.replaced.get(c, 0)} reemplazados")
    for c, slugs in rep.orphans.items():
        verb = f"borrados {rep.pruned.get(c, 0)}" if args.prune else "se dejaron (usa --prune para borrarlos)"
        print(f"  {c}: {len(slugs)} en la base sin archivo fuente → {verb}: {', '.join(slugs[:8])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
