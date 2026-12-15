#!/usr/bin/env bash
# Crea los secretos del componente Big Data. Las claves se piden por teclado y no se guardan en el repositorio.
set -euo pipefail
read -rp "S3 access key del data lake: " acceso
read -rsp "S3 secret key del data lake: " secreto; echo
kubectl -n agro create secret generic s3-datalake \
  --from-literal=S3_ACCESS_KEY="$acceso" --from-literal=S3_SECRET_KEY="$secreto" \
  --dry-run=client -o yaml | kubectl apply -f -

if ! kubectl -n agro get secret grafana-admin >/dev/null 2>&1; then
  clave="$(openssl rand -hex 8)"
  kubectl -n agro create secret generic grafana-admin --from-literal=GF_ADMIN_PASSWORD="$clave"
  echo "Grafana -> usuario: admin  clave: $clave  (anótala, no se vuelve a mostrar)"
fi
