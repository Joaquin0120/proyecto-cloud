#!/usr/bin/env bash
# Crea un certificado autofirmado (365 días) para agro.local y grafana.agro.local y lo guarda como secreto TLS.
# La llave privada solo existe dentro del clúster; el archivo temporal se borra.
set -euo pipefail
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
openssl req -x509 -nodes -newkey rsa:2048 -days 365 -subj "/CN=agro.local" \
  -addext "subjectAltName=DNS:agro.local,DNS:grafana.agro.local,DNS:prometheus.agro.local" \
  -keyout "$tmp/tls.key" -out "$tmp/tls.crt" 2>/dev/null
kubectl -n agro create secret tls agro-tls --cert="$tmp/tls.crt" --key="$tmp/tls.key" \
  --dry-run=client -o yaml | kubectl apply -f -
