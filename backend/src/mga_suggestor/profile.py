"""Perfil del riesgo: el parámetro estructurado que recibe `buscar_mercados`.

El agente lo arma a partir del chat o de documentos (ACORD, loss runs…) y lo confirma con el
vendedor antes de buscar. Los vocabularios salen de `guidelines/schema/enums.json`, así que el
cliente MCP ve exactamente los mismos valores que usan los guidelines.

Regla clave: todo campo es opcional salvo `state`. Un dato que falta NO descarta mercados; se
reporta como "falta confirmar".
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .enums import enum

State = Literal[enum("US_STATES")]
Coverage = Literal[enum("COVERAGE_TYPES")]
OperationType = Literal[enum("OPERATION_TYPES")]
Commodity = Literal[enum("COMMODITIES")]
VehicleType = Literal[enum("VEHICLE_TYPES")]
TrailerType = Literal[enum("TRAILER_TYPES")]
ContractType = Literal[enum("ADDITIONAL_CONTRACT_TYPES")]
RadiusClass = Literal["LOCAL", "INTERMEDIATE", "LONG_HAUL", "UNLIMITED"]


class _Base(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PerfilConductores(_Base):
    """Datos de los conductores. Para límites usa el caso más desfavorable de la flota."""

    count: int | None = Field(None, ge=0, description="Número de conductores")
    youngestAge: int | None = Field(None, ge=14, le=100, description="Edad del conductor más joven")
    oldestAge: int | None = Field(None, ge=14, le=100, description="Edad del conductor de mayor edad")
    minCdlYears: float | None = Field(None, ge=0, description="Años con CDL del conductor con menos experiencia")
    lowestLicenseClass: Literal["A", "B", "C"] | None = Field(
        None, description="Clase de licencia comercial más baja entre los conductores (A es la más alta)")
    mexicanLicense: bool | None = Field(None, description="¿Algún conductor con licencia mexicana?")
    mexicanLicensePct: float | None = Field(None, ge=0, le=100, description="% de conductores con licencia mexicana")
    internationalLicense: bool | None = Field(None, description="¿Algún conductor con licencia internacional (no MX, no US)?")
    internationalLicensePct: float | None = Field(None, ge=0, le=100)
    outOfStateLicense: bool | None = Field(None, description="¿Algún conductor con licencia de otro estado (distinto al de operación)?")
    ownerDrives: bool | None = Field(None, description="¿El dueño maneja?")
    ownerExcluded: bool | None = Field(None, description="¿Se pide excluir al dueño como conductor?")
    drugAlcoholViolation: bool | None = Field(
        None, description="¿Algún conductor tiene violaciones por drogas o alcohol (DUI/DWI)?")
    monthsSinceDrugAlcoholViolation: int | None = Field(
        None, ge=0, description="Meses desde la violación por drogas o alcohol más reciente, si hay alguna")
    maxMinorViolations36m: int | None = Field(None, ge=0, description="Máximo de violaciones menores (36 meses) de un conductor")
    maxMajorViolations36m: int | None = Field(None, ge=0, description="Máximo de violaciones mayores (36 meses) de un conductor")
    maxAccidents36m: int | None = Field(None, ge=0, description="Máximo de accidentes (36 meses) de un conductor")


class PerfilRiesgo(_Base):
    """Perfil del cliente (asegurado) para buscar mercados. Solo `state` es obligatorio."""

    # geografía
    state: State = Field(description="Estado de operación / garaje principal (código de 2 letras)")
    county: str | None = Field(None, description="Condado de garaje, p.ej. 'Harris'")
    city: str | None = Field(None, description="Ciudad de garaje")
    postalCode: str | None = Field(None, description="ZIP de garaje")

    # experiencia
    yearsInBusiness: float | None = Field(None, ge=0, description="Años operando (bajo su autoridad)")
    newVenture: bool | None = Field(
        None, description="¿Es new venture (nuevo negocio, cero años completos)? Si se dan los años, mandan los años")
    coverageLapse: bool | None = Field(None, description="¿Tuvo lapso (periodo sin seguro) reciente?")

    # tamaño
    powerUnits: int | None = Field(None, ge=0, description="Unidades de potencia (tractos/camiones)")
    trailers: int | None = Field(None, ge=0, description="Número de trailers")

    # radio
    radius: RadiusClass | None = Field(None, description="Clase de radio declarada por el vendedor")
    radiusMiles: int | None = Field(None, ge=0, description="Radio de operación en millas, si se conoce")
    interstate: bool | None = Field(None, description="True = cruza estados; False = solo intraestatal")

    # operación
    operationTypes: list[OperationType] = Field(default_factory=list, description="Tipos de operación")
    commodities: list[Commodity] = Field(
        default_factory=list,
        description="Mercancías que transporta. Tierra, arena y grava (dirt, sand & gravel, DSG) es SAND_GRAVEL; "
                    "troncos en bruto (logs, logging) es TIMBER_LOGS; madera aserrada o procesada (lumber, tablas, "
                    "vigas) es LUMBER")
    unitTypes: list[VehicleType] = Field(default_factory=list, description="Tipos de unidad de potencia")
    trailerTypes: list[TrailerType] = Field(default_factory=list, description="Tipos de trailer")

    # vehículos
    oldestModelYear: int | None = Field(None, ge=1950, le=2100, description="Año-modelo de la unidad más vieja")
    maxGvwLbs: int | None = Field(None, ge=0, description="GVW máximo de la flota (lbs)")
    minGvwLbs: int | None = Field(None, ge=0, description="GVW de la unidad de potencia más liviana (lbs)")
    annualMileagePerUnit: int | None = Field(None, ge=0, description="Millas anuales por unidad")

    # pérdidas
    lossRatioPct: float | None = Field(None, ge=0, description="Loss ratio (%) de los loss runs")
    yearsWithoutLosses: float | None = Field(None, ge=0, description="Años consecutivos sin pérdidas")

    # lo que pide
    requestedCoverages: list[Coverage] = Field(default_factory=list, description=(
        "Coberturas que busca. PhD = APD. Gap coverage = GAP; Hired Auto = HIRED_AUTO; Non-owned Auto = "
        "NON_OWNED_AUTO; Hired Physical Damage = HIRED_PHYSICAL_DAMAGE; On Hook = ON_HOOK; Med Pay = MEDPAY"))
    additionalContracts: list[ContractType] = Field(
        default_factory=list, description="Contratos/filings que necesita (AI, WOS, MCS_90, UIIA…)")
    blanketContracts: list[ContractType] = Field(
        default_factory=list, description="Contratos que necesita en forma BLANKET (p.ej. ADDITIONAL_INSURED)")

    drivers: PerfilConductores | None = None

    def is_new_venture(self) -> bool | None:
        """New venture = nuevo negocio = cero años completos. Si se saben los años, mandan sobre la casilla."""
        if self.yearsInBusiness is not None:
            return self.yearsInBusiness < 1
        return self.newVenture

    def missing_critical(self) -> list[str]:
        """Datos mínimos para una primera búsqueda útil que el vendedor aún no dio."""
        out = []
        if self.yearsInBusiness is None and self.newVenture is None:
            out.append("años en el negocio (o si es new venture)")
        if self.powerUnits is None:
            out.append("número de unidades")
        if not self.operationTypes and not self.commodities:
            out.append("tipo de operación o commodities")
        if not self.requestedCoverages:
            out.append("coberturas que busca")
        return out
