import time

from .config import INTENTOS_MAXIMOS, SEGUNDOS_BLOQUEO
from .db import ejecutar, todos, uno

CAMPOS_PRODUCTO = ("id", "nombre", "agricultor", "agricultor_id", "precio",
                   "unidad", "ubicacion", "descripcion", "foto_url")


# ---------- Usuarios ----------

def buscar_usuario(id_):
    """Devuelve el usuario por id o None."""
    return uno("SELECT * FROM usuarios WHERE id = %s", (id_,))


def crear_usuario(u):
    """Inserta el usuario; devuelve False si el id ya existe (correo repetido)."""
    return ejecutar(
        "INSERT INTO usuarios (id, correo, nombre, password, rol, creado) "
        "VALUES (%(id)s, %(correo)s, %(nombre)s, %(password)s, %(rol)s, %(creado)s) "
        "ON CONFLICT DO NOTHING", u) == 1


def segundos_de_bloqueo(usuario):
    """Segundos que faltan para desbloquear la cuenta (0 si no está bloqueada)."""
    return max(0, usuario["bloqueo_hasta"] - int(time.time()))


def registrar_fallo(usuario):
    """Suma un intento fallido y bloquea la cuenta al llegar al máximo."""
    intentos = uno("UPDATE usuarios SET intentos = intentos + 1 WHERE id = %s RETURNING intentos",
                   (usuario["id"],))["intentos"]
    if intentos >= INTENTOS_MAXIMOS:
        ejecutar("UPDATE usuarios SET bloqueo_hasta = %s, intentos = 0 WHERE id = %s",
                 (int(time.time()) + SEGUNDOS_BLOQUEO, usuario["id"]))


def registrar_acceso(usuario, nuevo_hash=None):
    """Borra el contador de fallos y, si se indica, guarda un hash más fuerte."""
    ejecutar("UPDATE usuarios SET intentos = 0, bloqueo_hasta = 0, "
             "password = COALESCE(%s, password) WHERE id = %s", (nuevo_hash, usuario["id"]))


# ---------- Productos ----------

def listar_productos(desde, limite):
    """Devuelve hasta `limite`+1 productos con id mayor a `desde` (orden por id)."""
    columnas = ", ".join(CAMPOS_PRODUCTO)
    return todos(f"SELECT {columnas} FROM productos WHERE id > %s ORDER BY id LIMIT %s",
                 (desde, limite + 1))


def crear_producto(p):
    """Inserta un producto."""
    ejecutar("INSERT INTO productos (id, nombre, agricultor, agricultor_id, precio, unidad, "
             "ubicacion, descripcion, foto_url, creado) VALUES (%(id)s, %(nombre)s, %(agricultor)s, "
             "%(agricultor_id)s, %(precio)s, %(unidad)s, %(ubicacion)s, %(descripcion)s, "
             "%(foto_url)s, %(creado)s)", p)


def actualizar_producto(id_, dueno, datos):
    """Actualiza un producto del dueño; devuelve las filas afectadas (los campos vienen del esquema)."""
    asignaciones = ", ".join(f"{campo} = %({campo})s" for campo in datos)
    return ejecutar(f"UPDATE productos SET {asignaciones} WHERE id = %(_id)s AND agricultor_id = %(_dueno)s",
                    {**datos, "_id": id_, "_dueno": dueno})


def eliminar_producto(id_, dueno):
    """Elimina un producto del dueño; devuelve las filas afectadas."""
    return ejecutar("DELETE FROM productos WHERE id = %s AND agricultor_id = %s", (id_, dueno))


def existe_producto(id_):
    """Indica si el producto existe."""
    return uno("SELECT 1 AS existe FROM productos WHERE id = %s", (id_,)) is not None


# ---------- Analítica ----------

def resumen():
    """Totales de productos y agricultores, y de eventos procesados por Spark."""
    return uno("SELECT (SELECT COUNT(*) FROM productos) AS productos, "
               "(SELECT COUNT(DISTINCT agricultor) FROM productos) AS agricultores, "
               "(SELECT COALESCE(SUM(total), 0)::bigint FROM metricas WHERE indicador = 'eventos_por_tipo') AS eventos")


def metrica(indicador, columna, limite=None):
    """Devuelve las filas de un indicador como [{columna: clave, total: n}]."""
    orden = "clave" if indicador.startswith("trafico") else "total DESC"
    filas = todos(f"SELECT clave, total FROM metricas WHERE indicador = %s ORDER BY {orden} LIMIT %s",
                  (indicador, limite))
    return [{columna: f["clave"], "total": f["total"]} for f in filas]


def precio_por_producto():
    """Precio promedio por producto (top 8)."""
    return todos("SELECT nombre, ROUND(AVG(precio), 2) AS total FROM productos "
                 "GROUP BY nombre ORDER BY total DESC LIMIT 8")


def productos_por_ubicacion():
    """Cantidad de productos por ubicación (top 8)."""
    return todos("SELECT ubicacion, COUNT(*) AS total FROM productos "
                 "GROUP BY ubicacion ORDER BY total DESC LIMIT 8")
