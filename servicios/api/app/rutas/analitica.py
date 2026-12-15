from fastapi import APIRouter

from ..cache import con_cache
from ..errores import respuesta
from ..repositorio import metrica, precio_por_producto, productos_por_ubicacion, resumen

router = APIRouter()

# Indicador de la tabla `metricas` (la llena el trabajo de Spark) y nombre de su columna de clave
INDICADORES = {
    "eventos_por_tipo": "tipo", "trafico_por_dia": "fecha", "trafico_por_hora": "hora",
    "sin_resultados": "termino", "dispositivos": "dispositivo",
}


@con_cache(30)
def calcular():
    """Consulta las métricas; se reutiliza 30 s porque Spark las actualiza cada 30 min."""
    datos = {nombre: metrica(nombre, columna, 8 if nombre == "sin_resultados" else 1000)
             for nombre, columna in INDICADORES.items()}
    datos["resumen"] = [resumen()]
    datos["precio_por_producto"] = precio_por_producto()
    datos["productos_por_ubicacion"] = productos_por_ubicacion()
    return datos


@router.get("/analitica")
def analitica():
    """Devuelve las métricas del tablero (GET /api/analitica)."""
    return respuesta(200, calcular())
