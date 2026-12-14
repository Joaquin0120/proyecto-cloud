# Atajos de despliegue. Ejecutar desde agro-gw (imagenes: en agro-k8s1).
ANSIBLE = cd infra/ansible && ansible-playbook site.yml

.PHONY: ping infra check secretos k8s imagenes verificar
ping:      ; cd infra/ansible && ansible todas -m ping
infra:     ; $(ANSIBLE) --ask-become-pass
check:     ; $(ANSIBLE) --check --ask-become-pass
secretos:  ; bash scripts/crear_secretos.sh
k8s:       ; kubectl apply -k k8s/
imagenes:  ; bash scripts/construir_imagenes.sh
verificar: ; bash scripts/verificar.sh
