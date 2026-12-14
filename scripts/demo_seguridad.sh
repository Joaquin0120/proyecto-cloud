#!/usr/bin/env bash
# Pruebas de control para la demo. Ejecutar en agro-gw. Cada línea indica lo esperado.
set -u
SA="system:serviceaccount:agro:auditor"
echo "--- RBAC (auditor) ---"
echo -n "leer pods (esperado yes): ";     kubectl auth can-i get pods -n agro --as=$SA
echo -n "leer secretos (esperado no): ";  kubectl auth can-i get secrets -n agro --as=$SA
echo -n "borrar pods (esperado no): ";    kubectl auth can-i delete pods -n agro --as=$SA
echo "--- NetworkPolicy ---"
probar() {  # etiqueta del pod de prueba
  kubectl -n agro run "prueba-$1" --rm -i --restart=Never --labels="app=$1" --image=postgres:16-alpine \
    --command -- pg_isready -h db -t 4 2>&1 | grep -E "accepting|no response|rechaz|timeout" | head -1
}
echo -n "pod sin etiqueta -> db (esperado: no response): "; probar intruso
echo -n "pod api -> db (esperado: accepting connections): "; probar api
echo "--- TLS ---"
curl -sk -m5 -o /dev/null -w "HTTPS agro.local: %{http_code}\n" --resolve agro.local:443:10.10.10.11 https://agro.local/
curl -s -m5 -o /dev/null -w "HTTP redirige (esperado 308): %{http_code}\n" --resolve agro.local:80:10.10.10.11 http://agro.local/
echo "--- Contenedores sin root ---"
kubectl -n agro get pods -l 'app in (api,web)' -o jsonpath='{range .items[*]}{.metadata.name}{" uid="}{.spec.containers[0].securityContext.runAsUser}{"\n"}{end}'
kubectl -n agro exec deploy/api -- id -u
