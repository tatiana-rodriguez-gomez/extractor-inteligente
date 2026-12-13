# leer_pdf.py
from pypdf import PdfReader


def texto_de_pdf(ruta: str) -> str:
    lector = PdfReader(ruta)
    return "\n".join(pagina.extract_text() or "" for pagina in lector.pages)