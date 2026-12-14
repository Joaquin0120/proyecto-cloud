# AgroConecta Cloud

Marketplace agrícola sobre un centro de datos privado virtualizado (VMware): 4 VM, 3 redes, Kubernetes (MicroK8s), pipeline de Big Data y seguridad. Proyecto Final Integrador INTE0009 – Data Center Cloud (UDLA).

## Arquitectura

| VM | Red | IP | Rol |
| --- | --- | --- | --- |
| agro-gw | VMnet8 + VMnet2 + VMnet3 | DHCP / 10.10.10.254 / 10.10.20.254 | Router, firewall (nftables), bastión SSH, Ansible, kubectl |
| agro-k8s1 | VMnet2 | 10.10.10.11 | MicroK8s (control + worker), registro, base de datos |
| agro-k8s2 | VMnet2 | 10.10.10.12 | MicroK8s (worker) |
| agro-data | VMnet3 | 10.10.20.10 | Data lake S3 (SeaweedFS) |

## Estructura

```text
infra/netplan/    Red de cada VM
infra/nftables/   Firewall y NAT del gateway
infra/ansible/    Configuración automática (roles: comun, gateway, microk8s, datos)
servicios/api/    API (FastAPI + PostgreSQL)
servicios/web/    Sitio web estático (nginx)
k8s/              Manifiestos de Kubernetes (web, api, db, ingress)
bigdata/          Generador de datos, Fluent Bit y trabajo de Spark
scripts/          Utilidades (verificar.sh)
docs/             Evidencias para el informe
```

## Despliegue (desde agro-gw)

1. Crear las VM y redes en VMware y aplicar `infra/netplan/<vm>.yaml` en cada una.
2. Copiar la llave SSH de agro-gw a las otras tres VM (`ssh-copy-id`).
3. Configurar todo: `make infra` (pide la contraseña de sudo; se puede repetir sin problema).
4. A mano, una vez: montar los discos extra, crear el clúster (`microk8s add-node` / `join --worker`), habilitar complementos (`microk8s enable dns hostpath-storage ingress metrics-server registry`) y levantar SeaweedFS en agro-data.
5. Etiquetar el nodo de datos: `kubectl label node agro-k8s1 rol=datos`.
6. Secretos (aleatorios, no se guardan en el repositorio): `make secretos`.
7. Imágenes (en agro-k8s1, con el repositorio clonado): `make imagenes`.
8. Desplegar: `make k8s`. Acceso: `http://agro.local` (en el PC: `10.10.10.11 agro.local` en el archivo hosts).
9. Verificar: `make verificar`.

## Seguridad

Este repositorio es público: no contiene contraseñas, claves S3, tokens ni `kubeconfig`. Los secretos se crean en el clúster con `kubectl create secret` y las claves S3 se guardan fuera del repositorio.

## Big Data (ingesta, almacenamiento, procesamiento, visualización)

| Etapa | Herramienta | Archivos |
| --- | --- | --- |
| Ingesta | Fluent Bit (DaemonSet) lee los eventos JSON de la API | `k8s/bigdata/fluentbit*` |
| Almacenamiento | SeaweedFS S3, bucket `agro-datalake` (`eventos/`, `curado/`) | `infra/` |
| Procesamiento | Spark (CronJob cada 30 min): Parquet + tabla `metricas` | `bigdata/spark/` |
| Visualización | Grafana (`grafana.agro.local`), 6 paneles | `k8s/bigdata/grafana/` |

Orden: `make secretos-bigdata` (gw) → `make imagenes` (k8s1) → `make k8s` (gw) → `make datos` (gw) → `make procesar` (gw).
Los eventos sintéticos (150 000, 60 días) no contienen datos personales; solo tipo, hora, dispositivo y rol.
