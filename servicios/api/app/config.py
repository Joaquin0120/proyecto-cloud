import os

BASE_DATOS = {
    "host": os.environ.get("DB_HOST", "db"),
    "dbname": os.environ.get("DB_NAME", "agroconecta"),
    "user": os.environ.get("DB_USER", "agro"),
}

VIGENCIA_TOKEN = 8 * 3600     # segundos que dura una sesión
ITERACIONES_HASH = 600_000    # PBKDF2-SHA256 (recomendación OWASP)
INTENTOS_MAXIMOS = 5          # fallos de login antes de bloquear
SEGUNDOS_BLOQUEO = 15 * 60
LIMITE_CUERPO = 8_192         # bytes máximos aceptados en el body
PAGINA_PRODUCTOS = 50

ROLES = ("cliente", "agricultor")
UNIDADES = ("kg", "lb", "saco", "unidad")


def variable(nombre):
    """Devuelve una variable de entorno obligatoria o falla con un mensaje claro."""
    valor = os.environ.get(nombre)
    if not valor:
        raise RuntimeError(f"Falta la variable de entorno {nombre}")
    return valor
