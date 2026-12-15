#!/usr/bin/env bash
# Prueba de restauración: carga el último respaldo en una base temporal y compara los datos. Ejecutar en agro-gw.
set -euo pipefail
EP=http://10.10.20.10:8333
export AWS_REQUEST_CHECKSUM_CALCULATION=when_required AWS_RESPONSE_CHECKSUM_VALIDATION=when_required
psqlk() { kubectl -n agro exec -i db-0 -- psql -U agro -tA "$@"; }
inicio=$(date +%s)
psqlk -d postgres -c "DROP DATABASE IF EXISTS restauracion" -c "CREATE DATABASE restauracion" >/dev/null
aws s3 cp "s3://agro-datalake/respaldos/ultimo.sql.gz" - --endpoint-url "$EP" | gunzip | psqlk -d restauracion -q >/dev/null
fin=$(date +%s)
for t in usuarios productos; do
  echo "$t  original=$(psqlk -d agroconecta -c "SELECT count(*) FROM $t")  restaurada=$(psqlk -d restauracion -c "SELECT count(*) FROM $t")"
done
echo "Tiempo de restauración: $((fin - inicio)) s (RTO objetivo: 3600 s)"
psqlk -d postgres -c "DROP DATABASE restauracion" >/dev/null
