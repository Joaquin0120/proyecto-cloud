#!/usr/bin/env bash
# Escanea las imágenes con Trivy y resume HIGH/CRITICAL por componente. Ejecutar en agro-k8s1.
# Detalle completo en /tmp/trivy-<imagen>.json
set -uo pipefail
VERSION="${1:-1.0}"
RESUMEN='.Results[]? | select(.Vulnerabilities) | "  \(.Target): CRITICAL=\([.Vulnerabilities[]|select(.Severity=="CRITICAL")]|length) HIGH=\([.Vulnerabilities[]|select(.Severity=="HIGH")]|length)"'
for img in api web spark; do
  echo "=== agro-$img ==="
  docker run --rm --network host -v /var/run/docker.sock:/var/run/docker.sock -v trivy-cache:/root/.cache \
    aquasec/trivy:0.57.1 image --quiet --scanners vuln --severity HIGH,CRITICAL --ignore-unfixed \
    --format json "localhost:32000/agro-$img:$VERSION" > "/tmp/trivy-$img.json"
  jq -r "$RESUMEN" "/tmp/trivy-$img.json" | sort | head -12
done
