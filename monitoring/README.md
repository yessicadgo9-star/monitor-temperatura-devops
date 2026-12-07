# Configuración de monitoreo del laboratorio

**Estado:** configuración preparada; ejecución, datos del dashboard y alertas pendientes de validación.

Requiere el clúster Kind `devops`, Kubectl, Helm y el Deployment de la aplicación. Ejecutar desde la raíz del repositorio clonado en Ubuntu:

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm upgrade --install monitoreo prometheus-community/kube-prometheus-stack --kube-context kind-devops --namespace monitoring --create-namespace -f monitoring/values-lab.yaml --wait --timeout 10m
kubectl --context kind-devops apply -f monitoring/monitor-temperatura.yaml
kubectl --context kind-devops -n monitoring get pods
kubectl --context kind-devops -n monitoring port-forward svc/monitoreo-grafana 3000:80
```

Abrir http://localhost:3000 en el navegador. El usuario inicial es `admin`; obtener la contraseña generada en otra terminal, sin incluirla en capturas ni en el repositorio:

```bash
kubectl --context kind-devops -n monitoring get secret monitoreo-grafana -o jsonpath='{.data.admin-password}' | base64 -d
```

En Grafana buscar el dashboard **Monitor de temperatura - Kubernetes**. Verificar CPU, memoria, pods en ejecución y réplicas disponibles. Revisar que Prometheus tenga datos de kubelet/cAdvisor y kube-state-metrics. La alerta `MonitorTemperaturaSinReplicas` se activa si no hay réplicas disponibles durante dos minutos. No se han configurado canales externos de notificación.

Fuente de configuración: [kube-prometheus-stack](https://github.com/prometheus-community/helm-charts/tree/main/charts/kube-prometheus-stack).
