# modelos.py
from datetime import date

from pydantic import BaseModel, Field


class Factura(BaseModel):
    proveedor: str
    nit: str = Field(
        pattern=r"^\d{2,10}(-\d{1,7})?$",
        description="Identificación tributaria tal como aparece en el documento, sin puntos ni prefijos como 'NIT' o 'EIN'; conserva el guion si lo trae",
    )
    fecha: date
    total: int = Field(gt=0, description="Valor total del documento en la moneda del documento, sin decimales ni separadores")
    moneda: str = Field(pattern=r"^[A-Z]{3}$", description="Código ISO de la moneda del documento (COP, USD, EUR...)")
    iva: int = Field(ge=0, description="Valor del IVA o impuesto a las ventas en la moneda del documento, sin decimales; 0 si no hay")