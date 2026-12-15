import time
from functools import wraps


def con_cache(segundos):
    """Guarda el resultado de una función sin argumentos durante `segundos` (caché en memoria por proceso)."""
    def decorador(funcion):
        guardado = {"valor": None, "vence": 0.0}

        @wraps(funcion)
        def envoltura():
            if time.monotonic() >= guardado["vence"]:
                guardado["valor"] = funcion()
                guardado["vence"] = time.monotonic() + segundos
            return guardado["valor"]
        return envoltura
    return decorador
