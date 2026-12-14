import time
from functools import cache

from fastapi import APIRouter, Depends, Request

from ..config import ROLES
from ..errores import ErrorHttp, respuesta
from ..eventos import registrar_evento
from ..peticion import leer_body
from ..repositorio import (buscar_usuario, crear_usuario, registrar_acceso, registrar_fallo,
                           segundos_de_bloqueo)
from ..seguridad import crear_token, hashear, id_usuario, necesita_actualizar, verificar
from ..validacion import correo, opcion, texto, validar

router = APIRouter()
INCORRECTAS = "Credenciales incorrectas"
ESQUEMA_REGISTRO = {
    "nombre": (texto(2, 60), True), "correo": (correo, True),
    "password": (texto(8, 72), True), "rol": (opcion(*ROLES), False),
}
ESQUEMA_LOGIN = {"correo": (correo, True), "password": (texto(1, 72), True)}


@cache
def hash_falso():
    """Hash de relleno para que el tiempo de respuesta no delate si el correo existe."""
    return hashear("relleno")


@router.post("/registro")
def registro(request: Request, cuerpo: dict = Depends(leer_body)):
    """Registra un usuario nuevo (POST /api/registro)."""
    datos = validar(cuerpo, ESQUEMA_REGISTRO)
    usuario = {
        "id": id_usuario(datos["correo"]), "correo": datos["correo"], "nombre": datos["nombre"],
        "password": hashear(datos["password"]), "rol": datos.get("rol", "cliente"),
        "creado": int(time.time()),
    }
    if not crear_usuario(usuario):
        raise ErrorHttp(409, "El correo ya está registrado")
    registrar_evento("registro", request)
    return respuesta(201, {"mensaje": "Usuario registrado"})


@router.post("/login")
def login(request: Request, cuerpo: dict = Depends(leer_body)):
    """Valida credenciales y devuelve un token de sesión (POST /api/login)."""
    datos = validar(cuerpo, ESQUEMA_LOGIN)
    usuario = buscar_usuario(id_usuario(datos["correo"]))

    if not usuario:
        verificar(datos["password"], hash_falso())
        raise ErrorHttp(401, INCORRECTAS)

    espera = segundos_de_bloqueo(usuario)
    if espera:
        raise ErrorHttp(429, f"Cuenta bloqueada temporalmente. Intenta en {espera // 60 + 1} min")

    if not verificar(datos["password"], usuario["password"]):
        registrar_fallo(usuario)
        raise ErrorHttp(401, INCORRECTAS)

    nuevo_hash = hashear(datos["password"]) if necesita_actualizar(usuario["password"]) else None
    registrar_acceso(usuario, nuevo_hash)
    registrar_evento("login", request, rol=usuario["rol"])
    return respuesta(200, {
        "mensaje": "Login exitoso", "token": crear_token(usuario), "id": usuario["id"],
        "nombre": usuario["nombre"], "correo": usuario["correo"], "rol": usuario["rol"],
    })
