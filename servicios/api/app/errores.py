import json
import logging

from fastapi import Request
from fastapi.responses import Response

log = logging.getLogger("agro")

CABECERAS = {"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"}


class ErrorHttp(Exception):
    """Error esperado que se devuelve al cliente con su código y mensaje."""

    def __init__(self, codigo, mensaje):
        super().__init__(mensaje)
        self.codigo, self.mensaje = codigo, mensaje


def respuesta(codigo, cuerpo):
    """Arma la respuesta HTTP en formato JSON."""
    return Response(
        json.dumps(cuerpo, default=float, ensure_ascii=False), status_code=codigo,
        media_type="application/json", headers=CABECERAS)


def registrar_errores(app):
    """Convierte los errores en respuestas JSON; los inesperados no filtran detalles."""

    @app.exception_handler(ErrorHttp)
    async def esperado(_: Request, error: ErrorHttp):
        return respuesta(error.codigo, {"mensaje": error.mensaje})

    @app.exception_handler(Exception)
    async def inesperado(_: Request, error: Exception):
        log.exception("Error inesperado")
        return respuesta(500, {"mensaje": "Error interno del servidor"})
