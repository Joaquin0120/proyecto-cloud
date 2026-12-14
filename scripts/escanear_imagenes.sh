#!/usr/bin/env bash
# Escanea las imágenes con Trivy (vulnerabilidades HIGH/CRITICAL con corrección disponible). Ejecutar en agro-k8s1.
set -uo pipefail
VERSION="${1:-1.0}"
for img in api web spark; do
  echo "=== agro-$img ==="
  docker run --rm --network host -v /var/run/docker.sock:/var/run/docker.sock -v trivy-cache:/root/.cache \
    aquasec/trivy:0.57.1 image --scanners vuln --severity HIGH,CRITICAL --ignore-unfixed \
    --format table "localhost:32000/agro-$img:$VERSION" | tail -n +1 | grep -E "Total|=== |HIGH|CRITICAL" | head -15
done
