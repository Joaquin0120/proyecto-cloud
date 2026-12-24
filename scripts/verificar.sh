#!/usr/bin/env bash
# Revisa que la plataforma esté arriba: nodos, pods, Ingress y data lake
set -u
ok()  { echo "[OK]   $1"; }
fail() { echo "[FALLA] $1"; }

kubectl get nodes --no-headers | awk '$2!="Ready"{exit 1}' && ok "nodos Ready" || fail "nodos no Ready"
# Cuenta pods fuera de Running/Completed; ignora los que llevan menos de 3 min arrancando (trabajos programados)
bad=$(kubectl get pods -A --no-headers | awk '$4!="Running" && $4!="Completed" && !($4 ~ /^(ContainerCreating|PodInitializing|Pending|Init:.*)$/ && $NF ~ /^([0-9]+s|[0-2]m[0-9]*s?)$/)' | wc -l)
[ "$bad" -eq 0 ] && ok "pods Running" || fail "$bad pods con problemas"
curl -s -m3 -o /dev/null http://10.10.20.10:8333 && ok "data lake S3 responde" || fail "data lake S3 sin respuesta"
code=$(curl -sk -m5 -o /dev/null -w '%{http_code}' --resolve agro.local:443:10.10.10.11 https://agro.local/)
[ "$code" = "200" ] && ok "web responde 200" || fail "web responde $code"
kubectl -n agro get cronjob spark-metricas >/dev/null 2>&1 && ok "CronJob Spark creado" || fail "falta CronJob Spark"
