import os

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from .config import BASE_DATOS, variable

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id TEXT PRIMARY KEY, correo TEXT UNIQUE NOT NULL, nombre TEXT NOT NULL,
    password TEXT NOT NULL, rol TEXT NOT NULL, creado BIGINT NOT NULL,
    intentos INT NOT NULL DEFAULT 0, bloqueo_hasta BIGINT NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS productos (
    id TEXT PRIMARY KEY, nombre TEXT NOT NULL, agricultor TEXT NOT NULL,
    agricultor_id TEXT NOT NULL, precio NUMERIC(10, 2) NOT NULL, unidad TEXT NOT NULL,
    ubicacion TEXT NOT NULL, descripcion TEXT NOT NULL, foto_url TEXT NOT NULL DEFAULT '',
    creado BIGINT NOT NULL);
CREATE TABLE IF NOT EXISTS metricas (
    indicador TEXT NOT NULL, clave TEXT NOT NULL, total DOUBLE PRECISION NOT NULL,
    generado TIMESTAMPTZ NOT NULL DEFAULT now());
"""

pool = ConnectionPool(open=False, min_size=1, max_size=int(os.environ.get("DB_POOL_MAX", 5)), kwargs={"row_factory": dict_row})


def iniciar():
    """Abre el pool (espera a la base de datos) y crea las tablas si faltan."""
    pool.conninfo = " ".join(f"{k}={v}" for k, v in
                             {**BASE_DATOS, "password": variable("DB_PASSWORD")}.items())
    pool.open(wait=True, timeout=120)
    with pool.connection() as con:
        con.execute("SELECT pg_advisory_xact_lock(42)")   # evita carreras entre réplicas
        con.execute(ESQUEMA)


def uno(sql, parametros=()):
    """Devuelve la primera fila (diccionario) o None."""
    with pool.connection() as con:
        return con.execute(sql, parametros).fetchone()


def todos(sql, parametros=()):
    """Devuelve todas las filas como lista de diccionarios."""
    with pool.connection() as con:
        return con.execute(sql, parametros).fetchall()


def ejecutar(sql, parametros=()):
    """Ejecuta una escritura y devuelve las filas afectadas."""
    with pool.connection() as con:
        return con.execute(sql, parametros).rowcount
