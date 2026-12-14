#!/usr/bin/env bash
# Construye las imágenes y las sube al registro propio. Ejecutar en agro-k8s1 desde la raíz del repositorio.
# --network host: el puente de Docker de estas VM no resuelve DNS durante el build.
set -euo pipefail
VERSION="${1:-1.0}"
construir() {  # nombre, carpeta de contexto
  docker build --pull --network host -t "localhost:32000/agro-$1:$VERSION" "$2"
  docker push "localhost:32000/agro-$1:$VERSION"
}
construir api servicios/api
construir web servicios/web
construir spark bigdata/spark
