# modelos.py
from datetime import date

from pydantic import BaseModel, Field


class Factura(BaseModel):
    proveedor: str
    nit: str = Field(pattern=r"^\d{6,10}(-\d)?$", description="NIT sin puntos: 6 a 10 dígitos y, si lo trae, guion y dígito de verificación")
    fecha: date
    total: int = Field(gt=0, description="Valor total en pesos colombianos, sin decimales ni separadores")
    moneda: str = "COP"
    iva: int = Field(ge=0, description="Valor del IVA en pesos colombianos, sin decimales")