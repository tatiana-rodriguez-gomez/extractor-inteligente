# Extractor inteligente

Lee facturas y cuentas de cobro en PDF (colombianas y de otro país) y devuelve sus datos (proveedor, NIT, fecha, total, moneda e IVA) en JSON.
Un modelo de lenguaje hace la extracción y Pydantic revisa que el JSON tenga la forma correcta.

## Cómo instalarlo

1. Instala las librerías: `pip install -r requirements.txt`
2. Configura las variables de `.env.example`: tu clave de OpenRouter en `OPENROUTER_API_KEY`
   y el modelo en `MODELO`.

## Cómo usarlo

```bash
python extractor.py   # extrae los datos de casos/cuenta-de-cobro-03.pdf
python evaluar.py     # mide la precisión con todos los casos de casos/
```

## Ejemplo

Entrada: `casos/cuenta-de-cobro-03.pdf`, una factura en inglés de una empresa de EE. UU., en dólares y con la fecha en formato mes/día/año.

Salida:

```json
{
  "proveedor": "Northwind Analytics LLC",
  "nit": "84-1234567",
  "fecha": "2026-11-21",
  "total": 2450,
  "moneda": "USD",
  "iva": 0
}
```

## Resultados

13 casos de prueba (3 son documentos propios inventados: una factura de dos páginas con el total en la segunda,
una cuenta de cobro con el total escrito en letras y una factura de EE. UU. en dólares).
La salida completa de `python evaluar.py` está en `resultados.txt`.
Pasan los 13 casos (13 de 13): los 52 campos evaluados coinciden con las respuestas esperadas.

| Modelo | Precisión | Tiempo promedio |
|---|---|---|
| nvidia/nemotron-3.5-lightning:free | 52/52 campos (100 %) | 20,4 s |

Elegí nvidia/nemotron-3.5-lightning:free porque acertó los 52 campos (100 %), incluidos los tres casos difíciles propios.
Es lento (20,4 s por documento), pero para este proyecto la precisión importa más que la velocidad.
No comparé otros modelos.

## Limitaciones

En una primera corrida (98 %, 51/52 campos) el caso de EE. UU. falló en el NIT: el modelo devolvió
841234567 en lugar de 84-1234567, porque mi patrón de validación solo aceptaba el formato colombiano.
Lo corregí en `modelos.py` y la corrida final dio 100 %.
El evaluador mide proveedor, NIT, fecha y total; no mide la moneda ni el IVA.
Solo evalué un modelo y 13 casos, así que el 100 % no garantiza el mismo resultado con otros documentos.