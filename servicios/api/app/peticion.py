import json

from fastapi import Request

from .config import LIMITE_CUERPO
from .errores import ErrorHttp


async def leer_body(request: Request):
    """Dependencia: devuelve el body como diccionario; rechaza JSON inválido o demasiado grande."""
    crudo = await request.body()
    if len(crudo) > LIMITE_CUERPO:
        raise ErrorHttp(413, "La petición es demasiado grande")
    try:
        datos = json.loads(crudo or b"{}")
    except ValueError:
        raise ErrorHttp(400, "El cuerpo no es JSON válido") from None
    if not isinstance(datos, dict):
        raise ErrorHttp(400, "El cuerpo debe ser un objeto JSON")
    return datos
