#!/usr/bin/env bash
# Crea los secretos del clúster con valores aleatorios (no se imprimen ni se guardan en el repositorio)
set -euo pipefail
kubectl create namespace agro --dry-run=client -o yaml | kubectl apply -f -
kubectl -n agro create secret generic agro-secretos \
  --from-literal=DB_PASSWORD="$(openssl rand -hex 16)" \
  --from-literal=TOKEN_SECRET="$(openssl rand -hex 32)" \
  --dry-run=client -o yaml | kubectl apply -f -
echo "Secreto agro-secretos listo"
