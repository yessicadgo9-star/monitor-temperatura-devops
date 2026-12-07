# Monitoreo del monitor de temperatura

El monitoreo del laboratorio utiliza el chart kube-prometheus-stack de Helm para desplegar Prometheus, Grafana, Alertmanager y componentes de recopilación de métricas de Kubernetes.

## Configuración

- `values-lab.yaml`: ajustes de Helm para un entorno académico con recursos limitados.
- `monitor-temperatura.yaml`: ConfigMap del dashboard de Grafana y PrometheusRule de alertas.

El dashboard **Monitor de temperatura - Kubernetes** contiene cuatro métricas:

| Métrica | Propósito |
| --- | --- |
| CPU de la aplicación | Identificar el consumo de procesamiento del contenedor. |
| Memoria de la aplicación | Identificar el conjunto de trabajo de memoria. |
| Pods en ejecución | Comprobar el estado operativo del namespace `devops`. |
| Réplicas disponibles | Comprobar disponibilidad del Deployment. |

La regla `MonitorTemperaturaSinReplicas` evalúa si el Deployment permanece sin réplicas disponibles durante dos minutos. No se configuraron canales externos de notificación.

## Reproducción del monitoreo local

Con el clúster Kind `devops` y la aplicación desplegada:

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm upgrade --install monitoreo prometheus-community/kube-prometheus-stack --kube-context kind-devops -n monitoring --create-namespace -f monitoring/values-lab.yaml --wait --timeout 10m
kubectl --context kind-devops apply -f monitoring/monitor-temperatura.yaml
kubectl --context kind-devops -n monitoring get pods
kubectl --context kind-devops -n monitoring port-forward svc/monitoreo-grafana 3000:80
```

Grafana se expone localmente en http://localhost:3000. El usuario es `admin`; la contraseña generada se obtiene del Secret de Kubernetes y no debe incluirse en documentos ni capturas.

## Estado de validación

En el entorno local se observaron todos los pods de monitoreo listos y se crearon el ConfigMap y la PrometheusRule. El reenvío de puertos quedó habilitado, pero los bloqueos de VirtualBox impidieron confirmar el dashboard desde el navegador. El workflow manual `.github/workflows/monitoreo.yml` reproduce el clúster en un ejecutor de GitHub Actions y verifica las consultas de Prometheus, la regla y obtiene una captura real de Grafana. La ejecución n.º 1 (commit `2f74112`) terminó en estado Success en 4 minutos.

Las mediciones obtenidas durante esta ejecución fueron:

| Métrica | Resultado |
| --- | ---: |
| CPU de la aplicación | 0,0000996 núcleos |
| Memoria de la aplicación | 26.361.856 bytes (25,14 MiB) |
| Pods en ejecución | 1 |
| Réplicas disponibles | 1 |

Prometheus registró la alerta `MonitorTemperaturaSinReplicas` con salud `ok`, estado `inactive` y duración configurada de 120 segundos. No se indujo una falla para comprobar una transición a firing ni se enviaron notificaciones externas.

Las evidencias incluyen la [captura del dashboard](../docs/entrega-2/evidencias/14-dashboard-grafana.png), las [métricas consultadas](../docs/entrega-2/evidencias/monitoreo-github/metricas-prometheus.json), el [estado de la alerta](../docs/entrega-2/evidencias/monitoreo-github/alerta-prometheus.json) y la [ejecución exitosa](../docs/entrega-2/evidencias/19-verificacion-monitoreo-exitosa.png). El entorno de GitHub Actions es temporal y puede reproducirse mediante la ejecución manual del workflow.

Fuente: [kube-prometheus-stack](https://github.com/prometheus-community/helm-charts/tree/main/charts/kube-prometheus-stack).
