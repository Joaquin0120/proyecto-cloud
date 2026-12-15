# Atajos de despliegue. Ejecutar desde agro-gw (imagenes: en agro-k8s1).
ANSIBLE = cd infra/ansible && ansible-playbook site.yml

.PHONY: ping infra check secretos tls seguridad respaldo restaurar carga secretos-bigdata datos procesar k8s imagenes verificar
ping:      ; cd infra/ansible && ansible todas -m ping
infra:     ; $(ANSIBLE) --ask-become-pass
check:     ; $(ANSIBLE) --check --ask-become-pass
secretos:  ; bash scripts/crear_secretos.sh
secretos-bigdata: ; bash scripts/crear_secretos_bigdata.sh
datos:     ; bash scripts/cargar_datos.sh
procesar:  ; kubectl -n agro create job --from=cronjob/spark-metricas spark-manual-$$(date +%s)
tls:       ; bash scripts/crear_tls.sh
seguridad: ; bash scripts/demo_seguridad.sh
respaldo:  ; kubectl -n agro create job --from=cronjob/respaldo-db respaldo-manual-$$(date +%s)
restaurar: ; bash scripts/restaurar_db.sh
carga:     ; bash scripts/prueba_carga.sh
k8s:       ; kubectl apply -k k8s/
imagenes:  ; bash scripts/construir_imagenes.sh
verificar: ; bash scripts/verificar.sh
