import base64
import hashlib
import hmac
import json
import os
import time

from fastapi import Header

from .config import ITERACIONES_HASH, VIGENCIA_TOKEN, variable
from .errores import ErrorHttp

FORMATO = "pbkdf2_sha256"


def _derivar(password, sal, iteraciones):
    """Calcula el hash PBKDF2-SHA256 de la contraseña."""
    return hashlib.pbkdf2_hmac("sha256", password.encode(), sal, iteraciones).hex()


def hashear(password):
    """Devuelve 'pbkdf2_sha256$iteraciones$sal$hash' listo para guardar."""
    sal = os.urandom(16)
    return f"{FORMATO}${ITERACIONES_HASH}${sal.hex()}${_derivar(password, sal, ITERACIONES_HASH)}"


def _partes(guardado):
    """Devuelve (iteraciones, sal, hash) del hash guardado."""
    _, iteraciones, sal, hash_ = guardado.split("$")
    return int(iteraciones), bytes.fromhex(sal), hash_


def verificar(password, guardado):
    """Comprueba la contraseña contra el hash guardado (tiempo constante)."""
    iteraciones, sal, hash_ = _partes(guardado)
    return hmac.compare_digest(_derivar(password, sal, iteraciones), hash_)


def necesita_actualizar(guardado):
    """Indica si el hash usa menos iteraciones que las actuales."""
    return _partes(guardado)[0] < ITERACIONES_HASH


def _b64(datos):
    return base64.urlsafe_b64encode(datos).rstrip(b"=").decode()


def _firmar(cuerpo):
    return _b64(hmac.new(variable("TOKEN_SECRET").encode(), cuerpo.encode(), hashlib.sha256).digest())


def id_usuario(correo):
    """Id estable y no reversible del usuario: HMAC del correo con la clave secreta."""
    return hmac.new(variable("TOKEN_SECRET").encode(), correo.encode(), hashlib.sha256).hexdigest()[:32]


def crear_token(usuario):
    """Genera un token firmado con vigencia limitada."""
    datos = {"sub": usuario["id"], "nombre": usuario["nombre"], "rol": usuario["rol"],
             "exp": int(time.time()) + VIGENCIA_TOKEN}
    cuerpo = _b64(json.dumps(datos, separators=(",", ":")).encode())
    return f"{cuerpo}.{_firmar(cuerpo)}"


def leer_token(token):
    """Valida firma y vigencia; devuelve los datos del token o None."""
    try:
        cuerpo, firma = token.split(".")
        if not hmac.compare_digest(firma, _firmar(cuerpo)):
            return None
        datos = json.loads(base64.urlsafe_b64decode(cuerpo + "=" * (-len(cuerpo) % 4)))
        return datos if datos["exp"] > time.time() else None
    except (ValueError, KeyError, TypeError):
        return None


def sesion_opcional(authorization: str = Header("")):
    """Dependencia: devuelve la sesión si el encabezado Authorization es válido, o None."""
    return leer_token(authorization[7:]) if authorization[:7].lower() == "bearer " else None


def exigir_sesion(rol=None):
    """Crea una dependencia que exige sesión válida (y el rol indicado) o lanza 401/403."""

    def dependencia(authorization: str = Header("")):
        sesion = sesion_opcional(authorization)
        if not sesion:
            raise ErrorHttp(401, "Sesión no válida o expirada")
        if rol and sesion["rol"] != rol:
            raise ErrorHttp(403, "No tienes permiso para esta acción")
        return sesion

    return dependencia
