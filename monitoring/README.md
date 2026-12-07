# Monitoreo de la aplicación

## Objetivo

La estrategia de monitoreo del proyecto contempla el uso de Prometheus y Grafana para evaluar el comportamiento de la aplicación Monitor de temperatura en un entorno Kubernetes.

## Configuración

Se seleccionó `kube-prometheus-stack` como mecanismo de integración de las herramientas de monitoreo mediante Helm. La configuración se adaptó a las características y recursos disponibles en el entorno virtual de laboratorio.

Los archivos incluidos en esta carpeta son:

- `values-lab.yaml`: configuración de Prometheus, Grafana y los recursos asociados.
- `monitor-temperatura.yaml`: definición del dashboard y regla de alerta.

## Métricas de seguimiento

- Consumo de CPU de la aplicación.
- Uso de memoria.
- Cantidad de pods en ejecución.
- Número de réplicas disponibles.

Adicionalmente, se definió una alerta para identificar la ausencia de réplicas disponibles durante un periodo superior a dos minutos.

## Estado de implementación

Se prepararon los archivos de configuración para la integración del monitoreo con Kubernetes. Su despliegue y la validación de las métricas quedan pendientes de ejecución en el entorno local.

## Referencia técnica

https://github.com/prometheus-community/helm-charts/tree/main/charts/kube-prometheus-stack
