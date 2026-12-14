import json
import logging
from datetime import datetime

log = logging.getLogger("eventos")


def registrar_evento(tipo, request, rol="visitante", termino="", resultados=0):
    """Escribe un evento de uso como JSON en la salida estándar (lo recoge Fluent Bit)."""
    ahora = datetime.now()
    movil = "mobi" in request.headers.get("user-agent", "").lower()
    log.info(json.dumps({
        "evento": True, "fecha": ahora.date().isoformat(), "hora": ahora.hour, "tipo": tipo,
        "termino": termino, "resultados": resultados,
        "dispositivo": "movil" if movil else "escritorio", "rol": rol,
    }))
