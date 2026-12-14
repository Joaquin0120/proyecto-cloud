import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from . import db
from .errores import ErrorHttp, registrar_errores, respuesta
from .rutas import analitica, auth, productos

logging.basicConfig(level=logging.INFO, format="%(message)s")


@asynccontextmanager
async def ciclo(_):
    """Abre la base de datos al arrancar y la cierra al apagar."""
    db.iniciar()
    yield
    db.pool.close()


app = FastAPI(lifespan=ciclo, docs_url=None, redoc_url=None, openapi_url=None)
registrar_errores(app)
for modulo in (auth, productos, analitica):
    app.include_router(modulo.router, prefix="/api")


@app.get("/api/salud")
def salud():
    """Comprobación de vida y de acceso a la base de datos (GET /api/salud)."""
    try:
        db.uno("SELECT 1")
    except Exception:
        raise ErrorHttp(503, "Base de datos no disponible") from None
    return respuesta(200, {"estado": "ok"})


Instrumentator().instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)
