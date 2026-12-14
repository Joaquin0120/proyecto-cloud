import re

from .errores import ErrorHttp

CORREO = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,255}\.[^@\s]{2,}$")
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def texto(minimo, maximo):
    """Regla: texto sin caracteres de control y con longitud acotada."""

    def regla(valor):
        if not isinstance(valor, str):
            raise ValueError("debe ser texto")
        valor = valor.strip()
        if CONTROL.search(valor) or not minimo <= len(valor) <= maximo:
            raise ValueError(f"debe tener entre {minimo} y {maximo} caracteres")
        return valor

    return regla


def opcion(*validas):
    """Regla: el valor debe ser uno de los permitidos."""

    def regla(valor):
        if valor not in validas:
            raise ValueError(f"debe ser uno de: {', '.join(validas)}")
        return valor

    return regla


def numero(minimo, maximo):
    """Regla: número real (no booleano) dentro de un rango, con 2 decimales."""

    def regla(valor):
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            raise ValueError("debe ser un número")
        if not minimo < valor <= maximo:
            raise ValueError(f"debe ser mayor que {minimo} y como máximo {maximo}")
        return round(float(valor), 2)

    return regla


def correo(valor):
    """Regla: correo con formato válido, normalizado a minúsculas."""
    valor = texto(3, 320)(valor).lower()
    if not CORREO.match(valor):
        raise ValueError("no tiene un formato válido")
    return valor


def url_https(valor):
    """Regla: URL https opcional (vacía permitida)."""
    valor = texto(0, 300)(valor)
    if valor and not valor.startswith("https://"):
        raise ValueError("debe comenzar con https://")
    return valor


def validar(datos, esquema):
    """Aplica el esquema {campo: (regla, obligatorio)} y devuelve solo los campos permitidos."""
    limpio = {}
    for campo, (regla, obligatorio) in esquema.items():
        if datos.get(campo) in (None, ""):
            if obligatorio:
                raise ErrorHttp(400, f"Falta el campo «{campo}»")
            continue
        try:
            limpio[campo] = regla(datos[campo])
        except ValueError as error:
            raise ErrorHttp(400, f"El campo «{campo}» {error}") from None
    return limpio
