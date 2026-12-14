# Atajos de despliegue. Ejecutar desde agro-gw.
ANSIBLE = cd infra/ansible && ansible-playbook site.yml

.PHONY: ping infra check verificar
ping:     ; cd infra/ansible && ansible todas -m ping
infra:    ; $(ANSIBLE) --ask-become-pass
check:    ; $(ANSIBLE) --check --ask-become-pass
verificar: ; bash scripts/verificar.sh
