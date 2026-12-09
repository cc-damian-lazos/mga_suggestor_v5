# MGA Suggestor — backend (Python)

Carga los documentos oficiales de `../guidelines/official/` a MongoDB (`mga-load`) y expone las
tools del agente como servidor MCP (`mga-mcp`).

## De dónde sale cada cosa

| Qué | Dónde | Quién lo usa |
|---|---|---|
| Vocabularios (estados, coberturas, tipos de contrato…) | `guidelines/schema/enums.json` — **fuente única** | Mongoose, JSON Schema generado, Python (`mga_suggestor.enums`) |
| Estructura de los documentos | `guidelines/schema/*.js` (Mongoose) | generador |
| JSON Schema por colección | `guidelines/schema/generated/*.schema.json` — **generado, no editar** | cargador (validación + defaults) y validador `$jsonSchema` de MongoDB |

Si cambias `enums.json` o `schema/*.js`, regenera:

```bash
cd ../guidelines && npm install && npm run gen:schema
```

## Instalar

```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
```

(o con uv: `uv venv && uv pip install -e '.[dev]'`)

## Cargar

```bash
.venv/bin/mga-load --dry-run          # solo valida y reporta
.venv/bin/mga-load                    # valida y escribe
```

Conexión: `--uri` / `MONGODB_URI` (default `mongodb://localhost:27017`); base: `--db` / `MONGODB_DB`
(default `mga_suggestor`). Opciones: `--prune` borra documentos que ya no están en los archivos;
`-v` muestra todos los avisos.

Qué hace, en orden:

1. Lee `official/*.json`. Una organización repetida en varios archivos se fusiona: listas en
   unión; si dos valores distintos chocan se conserva el primero, el otro nombre pasa a `aliases`
   y el conflicto queda escrito en `notes`. Un guidelineSet o market repetido es error.
2. Valida cada documento contra el JSON Schema (campos desconocidos, tipos, vocabularios).
3. Verifica referencias por slug (`ownerOrg`, `carrier`, `guidelineSets`, …) y que
   `prefilter.additionalContracts` de cada market coincida con su cadena de sets.
4. **Si hay un solo error no escribe nada.** Las marcas `needsReview` son avisos, no errores.
5. Convierte slugs a ObjectId (reutilizando el `_id` existente del mismo slug), fechas a `Date`,
   aplica los defaults de Mongoose donde falta la clave y agrega `createdAt` / `updatedAt`.
6. Crea/actualiza cada colección con su validador `$jsonSchema` (estricto) y sus índices, y hace
   upsert por `slug`. Volver a cargar es seguro: reemplaza sin duplicar.

El `prefilter` de cada market se toma tal como está en los documentos (redactado a mano). Hoy
solo `prefilter.additionalContracts` se recalcula para verificarlo (`mga_suggestor.prefilter`).

## Servidor MCP

```bash
.venv/bin/mga-mcp        # stdio; lee MONGODB_URI / MONGODB_DB como mga-load
```

Todas las tools son de solo lectura:

| Tool | Para qué |
|---|---|
| `buscar_mercados(perfil, incluirAlternativos?)` | Evalúa los markets activos contra el perfil del riesgo → `elegibles` y `revisar` (las opciones), `alternativos` (solo la cantidad; nombres si el vendedor los pide) y `descartados` |
| `obtener_guidelines(market, categorias?, incluirRaw?)` | Reglas completas de un market: sus sets en orden de precedencia, con el texto original |
| `consultar_contratos_adicionales(market, tipo?)` | AI / WOS / PNC / filings: si se ofrecen, si son blanket, emisión y costo |
| `consultar_endosos(market, tipo?)` | Endosos post-venta, cancelación y reinstalación |
| `listar_mercados(mga?, carrier?, estado?)` | Catálogo de markets (no evalúa al cliente) |
| `consultar_organizacion(slug)` | Datos de una MGA o aseguradora y sus markets |

### Perfil del riesgo (`src/mga_suggestor/profile.py`)

Es el parámetro de `buscar_mercados`. Usa los vocabularios de `enums.json`. Solo `state` es
obligatorio. El agente lo arma desde el chat o desde documentos, lo muestra al vendedor como
resumen y busca cuando el vendedor lo confirma (el flujo está en las `instructions` del servidor).

### Cómo decide (`src/mga_suggestor/matching.py`)

Cada regla del `prefilter` produce `excluye`, `caso_por_caso` o `falta_dato`:

- **Un dato que falta nunca descarta**: aparece en `faltaConfirmar`.
- Las reglas por estado (`stateRules`) no descartan solas, porque suelen mezclar condición y
  consecuencia. Si relajan un mínimo global, el descarte pasa a caso por caso (p.ej. Canal Test Drive).
- Los topes de pérdidas son caso por caso.
- Información no especificada (regla de la agencia): si los guidelines no dicen algo que podría
  descartar al cliente (rasgo como dumps o box truck, new venture, licencia extranjera, contrato
  pedido, estados, valor fuera de una allow-list, sin coberturas), el market es **alternativo**, no
  una opción.
- Coberturas: se descarta solo si el market no ofrece ninguna de las pedidas.

### Probarlo

- **Pruebas automáticas:** `.venv/bin/pytest -q` (no necesitan Mongo).
- **MCP Inspector**, para llamar las tools a mano:
  `npx @modelcontextprotocol/inspector .venv/bin/mga-mcp`
- **Claude Code:** el archivo `../.mcp.json` registra el servidor; al abrir una sesión en
  `mga_suggestor_5` Claude pide aprobarlo una vez.
- **Claude Desktop:** agrega el mismo bloque `mga-suggestor` de `.mcp.json` a
  `~/Library/Application Support/Claude/claude_desktop_config.json` y reinicia la app.

- **OpenCode:** el archivo `../opencode.json` registra el mismo servidor; comprueba la conexión
  con `opencode mcp list` desde `mga_suggestor_5`.

Requiere `mongod` corriendo y la base cargada con `mga-load`.

## Pruebas

```bash
.venv/bin/pytest -q
```
