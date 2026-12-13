# extractor.py
import json
import os
import time

from openai import OpenAI, RateLimitError
from pydantic import ValidationError

from leer_pdf import texto_de_pdf
from modelos import Factura

cliente = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])
ESPERAS = [10, 30]  # segundos antes de reintentar si el proveedor está saturado (error 429)

INSTRUCCIONES = f"""Eres un asistente contable. Extraes los datos de una factura colombiana.
Responde SOLO con un objeto JSON que cumpla este esquema, sin texto antes ni después:
{json.dumps(Factura.model_json_schema(), ensure_ascii=False)}"""


def preguntar(mensajes: list[dict]) -> str:
    for intento in range(len(ESPERAS) + 1):
        try:
            respuesta = cliente.chat.completions.create(model=os.environ["MODELO"], temperature=0, messages=mensajes)
            return respuesta.choices[0].message.content or ""
        except RateLimitError:
            if intento == len(ESPERAS):
                raise
            time.sleep(ESPERAS[intento])


def extraer(texto: str, intentos: int = 2) -> Factura:
    mensajes = [
        {"role": "system", "content": INSTRUCCIONES},
        {"role": "user", "content": f'Factura:\n"""\n{texto}\n"""'},
    ]
    for _ in range(intentos):
        contenido = preguntar(mensajes)
        try:
            return Factura.model_validate_json(limpiar(contenido))
        except ValidationError as error:
            # Le devolvemos el error al modelo para que se corrija.
            mensajes.append({"role": "assistant", "content": contenido})
            mensajes.append({"role": "user", "content": f"Ese JSON no es válido: {error}. Corrígelo y responde solo el JSON."})
    raise ValueError("El modelo no devolvió un JSON válido")


def limpiar(contenido: str) -> str:
    """Se queda solo con el JSON: de la primera { a la última }.
    Así no importa si el modelo lo envuelve en ```json ... ``` o escribe algo antes o después."""
    inicio = contenido.find("{")
    fin = contenido.rfind("}")
    if inicio == -1 or fin < inicio:
        return contenido.strip()
    return contenido[inicio : fin + 1]


if __name__ == "__main__":
    factura = extraer(texto_de_pdf("casos/cuenta-de-cobro-03.pdf"))
    print(factura.model_dump_json(indent=2))