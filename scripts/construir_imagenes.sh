#!/usr/bin/env bash
# Construye las imágenes y las sube al registro propio. Ejecutar en agro-k8s1 desde la raíz del repositorio.
set -euo pipefail
VERSION="${1:-1.0}"
for servicio in api web; do
  docker build -t "localhost:32000/agro-$servicio:$VERSION" "servicios/$servicio"
  docker push "localhost:32000/agro-$servicio:$VERSION"
done
