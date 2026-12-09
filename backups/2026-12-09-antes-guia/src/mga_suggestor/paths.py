"""Ubicación de la carpeta `guidelines/` (esquema, enums y documentos oficiales)."""
from __future__ import annotations

import os
from pathlib import Path

_DEFAULT = Path(__file__).resolve().parents[3] / "guidelines"


def guidelines_dir() -> Path:
    """`MGA_GUIDELINES_DIR` si está definida; si no, `../guidelines` junto a `backend/`."""
    return Path(os.environ.get("MGA_GUIDELINES_DIR", _DEFAULT)).resolve()


def enums_file() -> Path:
    return guidelines_dir() / "schema" / "enums.json"


def generated_schema_dir() -> Path:
    return guidelines_dir() / "schema" / "generated"


def official_dir() -> Path:
    return guidelines_dir() / "official"
