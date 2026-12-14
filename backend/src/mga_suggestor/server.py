"""Servidor MCP `mga-suggestor` (stdio).

    mga-mcp                         # usa MONGODB_URI / MONGODB_DB (default localhost / mga_suggestor)

Todas las tools son de solo lectura sobre la base cargada con `mga-load`.
"""
from __future__ import annotations

import os
from typing import Annotated, Any, Callable, Literal

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from . import tools
from .catalog import META_SET_FIELDS, Catalog
from .enums import enum
from .profile import PerfilRiesgo, State
from .schema import load_schemas

INSTRUCTIONS = """\
Eres el asistente de colocación de una agencia de seguros de transporte comercial (trucking).
Ayudas a vendedores a encontrar qué markets (MGA × carrier × programa) pueden tomar a un cliente.

Flujo obligatorio:
1. Arma el perfil del riesgo con lo que diga el vendedor en el chat o con los documentos que adjunte
   (ACORD, loss runs, listas de unidades/conductores). Usa SOLO los valores de los vocabularios.
2. Antes de buscar, muestra al vendedor un RESUMEN corto del perfil y pregunta solo lo crítico que
   falte (años en el negocio o new venture, unidades, operación/commodities, coberturas). No inventes
   datos: si algo no se dijo, déjalo vacío.
   Box truck y straight truck son lo mismo: aunque un texto nombre solo uno, lo que diga vale para ambos.
   También son lo mismo: DSG, "dirt, sand and gravel", tierra, arena y grava (usa SAND_GRAVEL).
   Troncos en bruto (logs) son logging: usa TIMBER_LOGS. Madera aserrada o procesada (lumber, tablas,
   vigas, productos madereros) NO es logging: usa LUMBER.
   Si el vendedor dice que no hay violaciones por drogas o alcohol, márcalo (drugAlcoholViolation=false);
   si las hay, anota hace cuántos meses. Si hay unidades que no son tractos, anota el GVW de la más liviana.
3. Con el perfil confirmado llama a buscar_mercados. Un dato desconocido nunca descarta un market:
   aparece en 'faltaConfirmar'.
4. Antes de recomendar un market, confirma con obtener_guidelines (o consultar_contratos_adicionales /
   consultar_endosos) y cita el texto original (raw) cuando afirmes una regla. 'casoPorCaso' significa
   que el underwriter decide: dilo así, no lo conviertas en un sí o un no.
5. Si los guidelines no mencionan algo, di que no está documentado; no lo supongas.
6. Si un guideline resulta confuso o contradictorio, o no estás muy seguro de haber filtrado bien,
   sugiere comparar contra la lista de Guidelines o consultar con un analista del departamento de QC.
7. Las reglas generales de una MGA pueden cambiar si, y solo si, los guidelines de un appointment
   específico (carrier o programa) lo indican. Si un raw trae una aclaración de la agencia
   (ambiguityNote), manda la aclaración.
8. Después de buscar_mercados, responde SIEMPRE con estas cuatro partes, en este orden:
   a) Resumen de la información del cliente que dio el vendedor.
   b) Lista concreta de las compañías con las que SÍ puede cotizar ('elegibles' y 'revisar'),
      indicando en las de 'revisar' la condición que debe cumplirse, y lo que falte confirmar.
   c) Tu recomendación de con quién cotizar primero y por qué: primero las que cubren todas las
      coberturas pedidas y tienen menos condiciones pendientes. Todavía no hay precios promedio en la
      base: dilo, y no inventes ni estimes precios.
   d) Cuántos mercados alternativos hay ('alternativos.cantidad'): quizá puedan cotizar el riesgo, pero
      sus guidelines no especifican algo que podría descartarlo; conviene leerlos y evaluar manualmente
      o consultar con un Analista del departamento de QC. NO des sus nombres: solo si el vendedor pide
      la lista, vuelve a llamar con incluirAlternativos=true.
9. La agencia solo vende en sus estados con licencia. Si la respuesta trae 'fueraDeLicencia', dilo y no
   listes ningún market.
"""

RO = ToolAnnotations(readOnlyHint=True, openWorldHint=False)

GuidelineCategory = Literal[tuple(k for k in load_schemas()["guidelineSets"].schema["properties"]
                                  if k not in META_SET_FIELDS)]
EndorsementType = Literal[enum("ENDORSEMENT_TYPES")]
ContractType = Literal[enum("ADDITIONAL_CONTRACT_TYPES")]
MarketSlug = Annotated[str, Field(description="slug del market, p.ej. 'amwins-northland' (ver listar_mercados)")]


def mongo_catalog_provider(uri: str | None = None, db: str | None = None) -> Callable[[], Catalog]:
    uri = uri or os.environ.get("MONGODB_URI", "mongodb://localhost:27017")
    db = db or os.environ.get("MONGODB_DB", "mga_suggestor")
    client: MongoClient | None = None

    def provide() -> Catalog:
        nonlocal client
        if client is None:
            client = MongoClient(uri, serverSelectionTimeoutMS=5000, tz_aware=True)
        try:
            return Catalog.from_mongo(client[db])
        except PyMongoError as e:
            raise ToolError(f"No se pudo leer MongoDB ({uri}, base {db}): {e.__class__.__name__}. "
                            "¿Está corriendo mongod y se cargó con mga-load?") from e

    return provide


def build_server(catalog: Callable[[], Catalog]) -> MCPServer:
    mcp = MCPServer(name="mga-suggestor", instructions=INSTRUCTIONS, version="0.1.0")

    def run(fn: Callable[..., dict[str, Any]], *args, **kw) -> dict[str, Any]:
        try:
            return fn(catalog(), *args, **kw)
        except LookupError as e:
            raise ToolError(str(e.args[0] if e.args else e)) from e

    @mcp.tool(annotations=RO)
    def buscar_mercados(
        perfil: PerfilRiesgo,
        incluirDescartados: Annotated[bool, Field(description="Incluir la lista de descartados con su motivo")] = True,
        incluirAlternativos: Annotated[bool, Field(
            description="Dar los nombres de los markets alternativos. Solo si el vendedor pide la lista")] = False,
    ) -> dict[str, Any]:
        """Busca qué markets pueden tomar al cliente, usando el prefiltro de cada market.

        Devuelve 'elegibles' (no chocan con ninguna regla conocida) y 'revisar' (se pueden cotizar sujetos
        a una condición o al underwriter): esas son las opciones. 'alternativos' son los markets cuyos
        guidelines no especifican algo que podría descartar al cliente: por defecto solo viene la
        cantidad. 'descartados' chocan con una regla clara.
        Llama a esta tool SOLO después de que el vendedor confirme el resumen del perfil.
        """
        return run(tools.buscar_mercados, perfil, incluirDescartados, incluir_alternativos=incluirAlternativos)

    @mcp.tool(annotations=RO)
    def obtener_guidelines(
        market: MarketSlug,
        categorias: Annotated[list[GuidelineCategory] | None, Field(
            description="Limitar a estas categorías (p.ej. drivers, vehicles, commodities). Vacío = todas")] = None,
        incluirRaw: Annotated[bool, Field(description="Incluir el texto original de los slides")] = True,
    ) -> dict[str, Any]:
        """Reglas completas de un market: sus guidelineSets en orden de precedencia, con el texto original.

        Úsala para confirmar un candidato de buscar_mercados o para responder preguntas de detalle.
        """
        return run(tools.obtener_guidelines, market, categorias, incluirRaw)

    @mcp.tool(annotations=RO)
    def consultar_contratos_adicionales(
        market: MarketSlug,
        tipo: Annotated[ContractType | None, Field(description="Filtrar por tipo (p.ej. ADDITIONAL_INSURED)")] = None,
    ) -> dict[str, Any]:
        """Contratos adicionales y filings de un market (AI, WOS, PNC, MCS-90, UIIA…): si se ofrecen, si
        son blanket, cómo se emiten y cuánto cuestan, con el texto original."""
        return run(tools.consultar_contratos_adicionales, market, tipo)

    @mcp.tool(annotations=RO)
    def consultar_endosos(
        market: MarketSlug,
        tipo: Annotated[EndorsementType | None, Field(description="Filtrar por tipo de endoso")] = None,
    ) -> dict[str, Any]:
        """Reglas de endosos post-venta de un market (agregar/quitar unidades o conductores, cambios,
        cancelación, reinstalación), con el texto original."""
        return run(tools.consultar_endosos, market, tipo)

    @mcp.tool(annotations=RO)
    def listar_mercados(
        mga: Annotated[str | None, Field(description="slug de la MGA, p.ej. 'rps'")] = None,
        carrier: Annotated[str | None, Field(description="slug del carrier, p.ej. 'northland'")] = None,
        estado: Annotated[State | None, Field(description="Solo markets que operan en este estado")] = None,
    ) -> dict[str, Any]:
        """Lista los markets del catálogo (opcionalmente por MGA, carrier o estado). No evalúa al cliente."""
        return run(tools.listar_mercados, mga, carrier, estado)

    @mcp.tool(annotations=RO)
    def consultar_organizacion(
        slug: Annotated[str, Field(description="slug de la MGA o aseguradora, p.ej. 'northland'")],
    ) -> dict[str, Any]:
        """Datos de una MGA o aseguradora (razón social, rating AM Best, admitted, contactos) y sus markets."""
        return run(tools.consultar_organizacion, slug)

    return mcp


def main() -> None:
    build_server(mongo_catalog_provider()).run("stdio")


if __name__ == "__main__":
    main()
