import base64
import json
import re
import time
import uuid

from fastapi import APIRouter, Depends, Request

from ..config import PAGINA_PRODUCTOS, UNIDADES
from ..errores import ErrorHttp, respuesta
from ..eventos import registrar_evento
from ..peticion import leer_body
from ..repositorio import (CAMPOS_PRODUCTO, actualizar_producto, crear_producto, eliminar_producto,
                           existe_producto, listar_productos)
from ..seguridad import exigir_sesion, sesion_opcional
from ..validacion import numero, opcion, texto, url_https, validar

router = APIRouter(prefix="/productos")
ID_VALIDO = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
ESQUEMA = {
    "nombre": (texto(2, 60), True), "precio": (numero(0, 100_000), True),
    "unidad": (opcion(*UNIDADES), True), "ubicacion": (texto(2, 80), True),
    "descripcion": (texto(1, 240), True), "foto_url": (url_https, False),
}
agricultor = exigir_sesion(rol="agricultor")


def id_valido(id_):
    """Valida el id de /productos/{id}."""
    if not ID_VALIDO.match(id_):
        raise ErrorHttp(404, "Producto no encontrado")
    return id_


def decodificar(cursor):
    """Convierte el cursor opaco en el último id visto (solo acepta {'id': texto})."""
    try:
        clave = json.loads(base64.urlsafe_b64decode(cursor.encode()))
        if set(clave) == {"id"} and isinstance(clave["id"], str):
            return clave["id"]
    except (ValueError, TypeError, AttributeError):
        pass
    raise ErrorHttp(400, "Cursor de paginación inválido")


def codificar(id_):
    """Convierte el último id en un cursor opaco."""
    return base64.urlsafe_b64encode(json.dumps({"id": id_}).encode()).decode()


@router.get("")
def listar(request: Request, desde: str = "", limite: int = PAGINA_PRODUCTOS,
           sesion=Depends(sesion_opcional)):
    """Devuelve una página de productos con su cursor (GET /api/productos)."""
    limite = min(max(limite, 1), PAGINA_PRODUCTOS)
    filas = listar_productos(decodificar(desde) if desde else "", limite)
    hay_mas = len(filas) > limite
    items = [{c: f[c] for c in CAMPOS_PRODUCTO} for f in filas[:limite]]
    registrar_evento("ver_catalogo", request, rol=sesion["rol"] if sesion else "visitante")
    return respuesta(200, {"items": items, "siguiente": codificar(items[-1]["id"]) if hay_mas else None})


@router.post("")
def crear(request: Request, cuerpo: dict = Depends(leer_body), sesion=Depends(agricultor)):
    """Publica un producto a nombre del agricultor con sesión (POST /api/productos)."""
    item = {**{"foto_url": ""}, **validar(cuerpo, ESQUEMA), "id": uuid.uuid4().hex,
            "agricultor": sesion["nombre"], "agricultor_id": sesion["sub"], "creado": int(time.time())}
    crear_producto(item)
    registrar_evento("publicar", request, rol="agricultor")
    return respuesta(201, {"mensaje": "Producto creado", "id": item["id"]})


def rechazar_si_no_es_dueno(id_):
    """Traduce 0 filas afectadas en 404 (no existe) o 403 (es de otro)."""
    if existe_producto(id_):
        raise ErrorHttp(403, "Solo el dueño puede modificar este producto")
    raise ErrorHttp(404, "Producto no encontrado")


@router.put("/{id_}")
def actualizar(id_: str, cuerpo: dict = Depends(leer_body), sesion=Depends(agricultor)):
    """Actualiza un producto propio (PUT /api/productos/{id})."""
    id_, datos = id_valido(id_), validar(cuerpo, ESQUEMA)
    if not actualizar_producto(id_, sesion["sub"], datos):
        rechazar_si_no_es_dueno(id_)
    return respuesta(200, {"mensaje": "Producto actualizado"})


@router.delete("/{id_}")
def eliminar(id_: str, sesion=Depends(agricultor)):
    """Elimina un producto propio (DELETE /api/productos/{id})."""
    id_ = id_valido(id_)
    if not eliminar_producto(id_, sesion["sub"]):
        rechazar_si_no_es_dueno(id_)
    return respuesta(200, {"mensaje": "Producto eliminado"})
