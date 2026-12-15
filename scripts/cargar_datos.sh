#!/usr/bin/env bash
# Genera eventos sintéticos y los sube al data lake. Ejecutar en agro-gw (requiere `aws configure` con las claves S3).
set -euo pipefail
TOTAL="${1:-150000}"
DESTINO="$(mktemp -d)"
python3 bigdata/generador/generar.py "$DESTINO" "$TOTAL" 60
# SeaweedFS no soporta las sumas de verificación nuevas de aws-cli
AWS_REQUEST_CHECKSUM_CALCULATION=when_required AWS_RESPONSE_CHECKSUM_VALIDATION=when_required \
  aws s3 sync "$DESTINO" s3://agro-datalake/eventos --endpoint-url http://10.10.20.10:8333 --only-show-errors
rm -rf "$DESTINO"
echo "Datos cargados en s3://agro-datalake/eventos"
