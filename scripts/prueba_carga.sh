#!/usr/bin/env bash
# Prueba de carga con k6 (en contenedor, red del host). Ejecutar en agro-k8s1 desde la raíz del repositorio.
# Uso: bash scripts/prueba_carga.sh [USUARIOS_VIRTUALES]   (por defecto 50)
set -euo pipefail
docker run --rm --network host -i grafana/k6:0.55.0 run -e VUS="${1:-50}" - < pruebas/carga.js | tee "/tmp/k6-$(date +%H%M%S).txt" \
  | grep -E "http_reqs|http_req_duration|http_req_failed|checks|ruta:"
