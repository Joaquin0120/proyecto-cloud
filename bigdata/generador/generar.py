"""Genera eventos de uso sintéticos (JSON por líneas) con el mismo esquema que emite la API.
Uso: python3 generar.py DIRECTORIO [TOTAL] [DIAS]"""
import json
import random
import sys
from datetime import date, timedelta
from pathlib import Path

PRODUCTOS = ["Papa", "Tomate riñón", "Cebolla blanca", "Zanahoria", "Remolacha", "Habas",
             "Choclo", "Lechuga", "Frutilla", "Mora", "Aguacate", "Tomate de árbol"]
NO_DISPONIBLES = ["Quinua", "Durazno", "Brócoli", "Pimiento"]
TIPOS = {"ver_catalogo": 50, "busqueda": 30, "login": 10, "publicar": 6, "registro": 4}
HORAS = [1, 1, 1, 1, 2, 4, 8, 10, 9, 7, 6, 6, 8, 8, 6, 5, 5, 6, 8, 10, 10, 8, 4, 2]
ROLES_FIJOS = {"registro": "visitante", "publicar": "agricultor"}


def crear_evento(fecha):
    """Devuelve un evento de uso simulado (sin datos personales)."""
    tipo = random.choices(list(TIPOS), weights=list(TIPOS.values()))[0]
    termino, resultados = "", 0
    if tipo == "busqueda":
        hay = random.random() < 0.8
        termino = random.choice(PRODUCTOS if hay else NO_DISPONIBLES)
        resultados = random.randint(1, 25) if hay else 0
    return {
        "fecha": fecha.isoformat(), "hora": random.choices(range(24), weights=HORAS)[0],
        "tipo": tipo, "termino": termino, "resultados": resultados,
        "dispositivo": random.choices(["movil", "escritorio"], weights=[70, 30])[0],
        "rol": ROLES_FIJOS.get(tipo) or random.choice(["visitante", "cliente", "agricultor"]),
    }


def generar(destino, total, dias):
    """Escribe un archivo por día en destino/fecha=AAAA-MM-DD/sintetico.json."""
    por_dia = total // dias
    for atras in range(dias):
        fecha = date.today() - timedelta(days=atras)
        carpeta = Path(destino) / f"fecha={fecha}"
        carpeta.mkdir(parents=True, exist_ok=True)
        with open(carpeta / "sintetico.json", "w", encoding="utf-8") as f:
            f.writelines(json.dumps(crear_evento(fecha), ensure_ascii=False) + "\n"
                         for _ in range(por_dia))
    return por_dia * dias


if __name__ == "__main__":
    salida = sys.argv[1]
    total = int(sys.argv[2]) if len(sys.argv) > 2 else 150_000
    dias = int(sys.argv[3]) if len(sys.argv) > 3 else 60
    print(f"{generar(salida, total, dias)} eventos en {salida}")
