"""Vocabularios cerrados, leídos de la fuente única `guidelines/schema/enums.json`.

No declarar listas de valores en Python: usar `ENUMS["US_STATES"]`, etc. Las tools del
servidor MCP tomarán de aquí los valores permitidos de sus parámetros.
"""
from __future__ import annotations

import json
from functools import cache

from .paths import enums_file


@cache
def load_enums() -> dict[str, tuple[str, ...]]:
    data = json.loads(enums_file().read_text(encoding="utf-8"))
    return {k: tuple(v) for k, v in data.items() if isinstance(v, list)}


def enum(name: str) -> tuple[str, ...]:
    try:
        return load_enums()[name]
    except KeyError:
        raise KeyError(f"Enum desconocido: {name}. Defínelo en schema/enums.json") from None
