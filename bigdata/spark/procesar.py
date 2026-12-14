"""Trabajo por lotes: eventos JSON del data lake -> Parquet curado + tabla `metricas` en PostgreSQL."""
import os
from functools import reduce

from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import IntegerType, StringType, StructField, StructType

LAGO = "s3a://agro-datalake"
ESQUEMA = StructType([StructField(n, t) for n, t in [
    ("fecha", StringType()), ("hora", IntegerType()), ("tipo", StringType()),
    ("termino", StringType()), ("resultados", IntegerType()),
    ("dispositivo", StringType()), ("rol", StringType())]])
# indicador -> (columna agrupada, filtro SQL opcional)
INDICADORES = {
    "eventos_por_tipo": ("tipo", None), "trafico_por_dia": ("fecha", None),
    "trafico_por_hora": ("hora", None), "dispositivos": ("dispositivo", None),
    "sin_resultados": ("termino", "tipo = 'busqueda' AND resultados = 0"),
}


def crear_sesion():
    """Sesión local de Spark apuntando a SeaweedFS (S3A, estilo ruta)."""
    e = os.environ
    return (SparkSession.builder.appName("agro-metricas")
            .config("spark.hadoop.fs.s3a.endpoint", e["S3_ENDPOINT"])
            .config("spark.hadoop.fs.s3a.access.key", e["S3_ACCESS_KEY"])
            .config("spark.hadoop.fs.s3a.secret.key", e["S3_SECRET_KEY"])
            .config("spark.hadoop.fs.s3a.path.style.access", "true")
            .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
            .config("spark.hadoop.mapreduce.fileoutputcommitter.algorithm.version", "2")
            .getOrCreate())


def agregar(eventos, nombre, columna, filtro):
    """Cuenta eventos por columna y devuelve filas (indicador, clave, total)."""
    base = eventos.filter(filtro) if filtro is not None else eventos
    return (base.groupBy(columna).count()
            .select(F.lit(nombre).alias("indicador"),
                    F.col(columna).cast("string").alias("clave"),
                    F.col("count").cast("double").alias("total")))


def main():
    spark = crear_sesion()
    eventos = (spark.read.schema(ESQUEMA).option("recursiveFileLookup", "true")
               .json(f"{LAGO}/eventos/").filter(F.col("tipo").isNotNull()).cache())
    print(f"Eventos leídos: {eventos.count()}")
    eventos.write.mode("overwrite").partitionBy("fecha").parquet(f"{LAGO}/curado/eventos")

    metricas = reduce(lambda a, b: a.unionByName(b),
                      [agregar(eventos, n, c, f) for n, (c, f) in INDICADORES.items()])
    e = os.environ
    (metricas.write.format("jdbc").mode("overwrite").option("truncate", "true")
     .option("url", f"jdbc:postgresql://{e['DB_HOST']}:5432/{e['DB_NAME']}")
     .option("dbtable", "metricas").option("user", e["DB_USER"]).option("password", e["DB_PASSWORD"])
     .option("driver", "org.postgresql.Driver").save())
    print("Métricas escritas en PostgreSQL")
    spark.stop()


if __name__ == "__main__":
    main()
