# evaluar.py
import json
import os
import time
from pathlib import Path

from openai import APIError

from extractor import extraer
from leer_pdf import texto_de_pdf
from modelos import Factura

CAMPOS = ["proveedor", "nit", "fecha", "total"]


def iguales(obtenido: object, esperado: object) -> bool:
    """Los números se comparan como números (1356600.0 es igual a 1356600); el resto, como texto."""
    try:
        return abs(float(obtenido) - float(esperado)) < 1
    except (TypeError, ValueError):
        return str(obtenido).strip().lower() == str(esperado).strip().lower()


def comparar(obtenido: Factura, esperado: dict) -> dict[str, bool]:
    datos = obtenido.model_dump(mode="json")
    return {campo: iguales(datos[campo], esperado[campo]) for campo in CAMPOS}


aciertos = 0
total = 0
tiempos = []
for pdf in sorted(Path("casos").glob("*.pdf")):
    esperado = json.loads(pdf.with_suffix(".json").read_text(encoding="utf-8"))
    inicio = time.perf_counter()
    try:
        resultado = comparar(extraer(texto_de_pdf(str(pdf))), esperado)
    except (ValueError, APIError):
        # JSON inválido, modelo saturado, caído o que ya no existe: el caso cuenta como fallido, pero la evaluación sigue.
        resultado = {campo: False for campo in CAMPOS}
    tiempos.append(time.perf_counter() - inicio)
    aciertos += sum(resultado.values())
    total += len(resultado)
    fallos = [campo for campo, ok in resultado.items() if not ok]
    print(f"{pdf.name}: {'OK' if not fallos else 'falla en ' + ', '.join(fallos)}")

print(f"\nModelo: {os.environ['MODELO']}")
print(f"Precisión: {aciertos}/{total} campos ({aciertos / total:.0%})")
print(f"Tiempo promedio por documento: {sum(tiempos) / len(tiempos):.1f} s")