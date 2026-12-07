# Laboratorio técnico – Integración continua, entrega continua, seguridad y monitoreo

**Estudiante:** Yessica Alexandra Delgado Galindo  
**Asignatura:** Fundamentos de DevOps  
**Proyecto:** Monitor de temperatura  
**Fecha de entrega inicial:** 6 de diciembre de 2026  
**Actualización de resultados:** 7 de diciembre de 2026  
**Repositorio:** <https://github.com/yessicadgo9-star/monitor-temperatura-devops>

## 1. Objetivo y alcance

En esta segunda entrega se busca implementar un flujo CI/CD para una aplicación web de monitoreo de temperatura, incorporando validaciones de código, análisis de seguridad, construcción de una imagen Docker, despliegue en Kubernetes y monitoreo con Prometheus y Grafana. Se conserva el código y la estructura desarrollados en la primera entrega y se atiende la retroalimentación docente sobre la falta de lint y escaneo de imagen.

La aplicación está desarrollada en Python con Flask y se ejecuta mediante Waitress en el puerto 8080. El Dockerfile utiliza la imagen base `python:3.12-slim`, instala las dependencias declaradas y ejecuta la aplicación con un usuario no privilegiado.

## 2. Flujo de integración y entrega continua

```mermaid
flowchart TD
    A[GitHub: push o pull request] --> B[GitHub Actions: CI]
    B --> C[Ruff: lint]
    B --> D[Validaciones Python, pruebas y build Docker]
    B --> E[Snyk: dependencias]
    D --> F[Trivy: escaneo de imagen]
    C --> G[Revisión de resultados y artefactos]
    E --> G
    F --> G
    G --> H[Jenkins: CD local]
    H --> I[Construcción y etiquetado Docker]
    I --> J[Kind: carga de imagen]
    J --> K[Kubernetes: Deployment y Service]
    K --> L[Verificación de disponibilidad]
    K --> M[Prometheus y Grafana: monitoreo local]
    G --> N[GitHub Actions: verificación complementaria de monitoreo]
    N --> O[Clúster temporal: Prometheus y Grafana]
    O --> P[Consulta de métricas, regla y captura del dashboard]
```

**CI implementada y ejecutada:** GitHub Actions utiliza el workflow `.github/workflows/ci.yml`. En la primera entrega se validaron las dependencias, sintaxis, pruebas unitarias y la construcción Docker. En la segunda se añadieron lint con Ruff, escaneo de imagen con Trivy y análisis de dependencias con Snyk. La ejecución n.º 15, correspondiente al commit `a250fea`, finalizó en estado *Success* en 34 segundos, con los trabajos `lint`, `validar` y `seguridad-snyk` y los artefactos `informe-seguridad-snyk` e `informe-seguridad-trivy`.

**CD local:** Jenkins ejecuta el pipeline definido en `Jenkinsfile`: clona el repositorio, construye una imagen con una etiqueta asociada al número de compilación y al commit, carga la imagen en Kind, aplica los manifiestos y verifica la disponibilidad. La primera ejecución quedó en espera por la etiqueta de agente `linux-docker`; se ajustó el pipeline para trabajar con el agente local disponible. El segundo intento se reportó como exitoso durante el laboratorio. Se confirmó el Deployment mediante la consulta del pod y el Service en Kubernetes. En el conjunto de capturas conservado se incluye el primer intento de Jenkins y la verificación posterior del despliegue; no se cuenta con la captura de consola del resultado SUCCESS del segundo intento. El CD se inició manualmente, sin un enlace automático desde el CI. Para esta demostración no se requirió publicar la imagen en Docker Hub.

## 3. Herramientas y justificación

| Herramienta | Función y justificación |
|---|---|
| GitHub | Control de versiones, trazabilidad de cambios y repositorio de evidencias. |
| GitHub Actions | Automatización de la integración continua y conservación de resultados de cada ejecución. |
| Ruff | Análisis estático mediante lint para detectar problemas de calidad en Python. |
| Pytest | Ejecución de pruebas automatizadas de la aplicación. |
| Trivy | Escaneo de los paquetes del sistema operativo y las dependencias instaladas en la imagen Docker. |
| Snyk | Análisis de vulnerabilidades conocidas en las dependencias del proyecto y revisión complementaria de la imagen base. |
| Docker | Construcción de una imagen portable y reproducible de la aplicación. |
| Jenkins | Orquestación del pipeline de entrega continua local. |
| Kind y Kubernetes | Entorno de despliegue local con mecanismos de replicación, comprobación de estado y exposición del servicio. |
| Prometheus y Grafana | Herramientas instaladas para recopilar y visualizar métricas operativas, respectivamente. |

## 4. Informe de seguridad

### 4.1. Análisis estático

Se agregó una etapa independiente de Ruff al pipeline. Su resultado satisfactorio permite comprobar la aplicación de reglas de lint al código, sin equiparar este resultado con la ausencia de defectos o vulnerabilidades. Esto atiende la primera recomendación de la docente.

### 4.2. Escaneo de dependencias con Snyk

El informe JSON generado por la ejecución de CI muestra `ok: true`, ocho dependencias analizadas, cero vulnerabilidades únicas y el resumen `No known vulnerabilities`. El resultado corresponde al análisis de dependencias de Python (`requirements.txt`), no a una certificación de seguridad de todo el sistema.

Por otra parte, la importación del Dockerfile desde GitHub en la plataforma web de Snyk reportó 93 hallazgos en la imagen base `python:3.12-slim`: 0 críticos, 2 altos, 2 medios y 89 bajos. Aunque la herramienta ofreció una alternativa basada en una versión preliminar de Python, se recomienda priorizar versiones estables, revisar compatibilidad y pruebas e incorporar parches disponibles antes de cambiar la versión principal del entorno.

### 4.3. Escaneo de imagen con Trivy

El informe de Trivy generado para `monitor-temperatura:ci` identifica 237 hallazgos en paquetes de Debian 13.8 y seis en pip 25.0.1. No se reportaron hallazgos en los demás paquetes Python enumerados en el reporte. La distribución por severidad corresponde a los resultados registrados, no necesariamente a vulnerabilidades únicas:

| Componente | Crítica | Alta | Media | Baja | Desconocida | Total |
|---|---:|---:|---:|---:|---:|---:|
| Debian 13.8 | 0 | 54 | 82 | 89 | 12 | 237 |
| pip 25.0.1 | 0 | 0 | 5 | 1 | 0 | 6 |
| **Total** | **0** | **54** | **87** | **90** | **12** | **243** |

Las diferencias frente a Snyk no constituyen una contradicción; las herramientas pueden emplear bases de datos, criterios de identificación y alcances distintos. En particular, el análisis de dependencias de Snyk no es equivalente al análisis de todos los paquetes presentes en una imagen de contenedor.

### 4.4. Acciones de mejora

- Revisar primero los hallazgos de severidad alta y su aplicabilidad real al contexto de ejecución.
- Actualizar pip a una versión corregida y reconstruir la imagen con una imagen base estable y actualizada; comprobar que los cambios no afectan las pruebas.
- Ejecutar nuevamente Trivy y Snyk después de aplicar parches para verificar la reducción de hallazgos.
- Mantener las credenciales en secretos del entorno de automatización y evitar publicar contraseñas o tokens en el repositorio y en las evidencias.
- Definir posteriormente una política de bloqueo por severidad y disponibilidad de solución. En este laboratorio, el enfoque inicial de los escaneos es diagnóstico y transparente; un pipeline verde no implica ausencia de vulnerabilidades.

## 5. Despliegue y entorno de laboratorio

El entorno se preparó en VirtualBox con Ubuntu 24.04.5 LTS, Docker y Java. Se utilizó Jenkins LTS mediante su archivo WAR oficial tras presentarse problemas de validación del repositorio APT. La consola de Jenkins confirmó el arranque del servidor. Se instaló Kind y Kubectl; la consulta del clúster `kind-devops` mostró el nodo `devops-control-plane` en estado `Ready` (Kubernetes v1.37.0).

El diseño del despliegue considera un namespace `devops`, un Deployment de una réplica, límites y solicitudes de recursos, comprobaciones TCP de disponibilidad y un Service ClusterIP que dirige el puerto 80 al puerto 8080 de la aplicación. La imagen local se carga desde Docker al clúster Kind antes de aplicar la configuración. Se comprobó el despliegue real tras el reinicio del sistema: el pod del monitor aparecía en estado `1/1 Running` y el Service `monitor-temperatura` tenía puerto `80/TCP` en el namespace `devops`.

## 6. Monitoreo

Mediante Helm 4.3.2 se instaló el chart kube-prometheus-stack con el nombre de release `monitoreo` y namespace `monitoring`, utilizando la configuración incluida en [monitoring](../monitoring/README.md). Se observaron los seis pods de monitoreo en estado Running: Prometheus (2/2), Grafana (3/3), Alertmanager (2/2), Prometheus Operator (1/1), kube-state-metrics (1/1) y Node Exporter (1/1).

Se aplicó el archivo `monitoring/monitor-temperatura.yaml`, que creó el ConfigMap `dashboard-monitor-temperatura` y la PrometheusRule `monitor-temperatura-alertas`. El dashboard define consumo de CPU, memoria, pods en ejecución y réplicas disponibles. La alerta `MonitorTemperaturaSinReplicas` evalúa la ausencia de réplicas durante dos minutos. No se configuraron notificaciones externas.

El reenvío local de Grafana en el puerto 3000 se habilitó correctamente. Sin embargo, los bloqueos recurrentes de VirtualBox, incluidos mensajes de watchdog de bloqueo de CPU, impidieron completar el acceso al navegador y capturar el dashboard local. Para continuar se agregó el workflow manual `.github/workflows/monitoreo.yml`, que reproduce el despliegue en un clúster Kind temporal de GitHub Actions y está diseñado para validar datos reales de Prometheus, la regla y la captura del dashboard. No sustituye la ejecución del CD local con Jenkins.

### 6.1. Verificación complementaria del monitoreo

La ejecución n.º 1 del workflow Verificación de monitoreo Kubernetes, asociada al commit `2f74112` de la rama main, finalizó en estado Success en 4 minutos. El ejecutor desplegó la aplicación en un clúster Kind temporal, levantó los seis pods de monitoreo sin reinicios y consultó Prometheus. El dashboard de Grafana se abrió y se capturó automáticamente desde el navegador. La captura presenta gráficas de CPU y memoria y los indicadores de pods y réplicas disponibles.

| Métrica | Resultado registrado |
|---|---:|
| Uso de CPU | 0,0000996 núcleos |
| Memoria del contenedor | 26.361.856 bytes (25,14 MiB) |
| Pods en ejecución | 1 |
| Réplicas disponibles | 1 |

Los valores corresponden a una medición puntual durante la ejecución, no a una prueba de carga ni a una caracterización del comportamiento bajo demanda elevada.

La consulta de reglas de Prometheus registró `MonitorTemperaturaSinReplicas` con estado `inactive`, salud `ok`, severidad `warning` y duración de 120 segundos. El estado inactivo es coherente con la disponibilidad de una réplica. Se verificó la carga y evaluación de la regla, sin inducir una falla para comprobar el cambio a firing. No se configuraron canales de notificación externos.

![Dashboard de Grafana con métricas registradas en la ejecución n.º 1](../evidencias/14-dashboard-grafana.png)

El clúster del ejecutor de GitHub Actions es temporal y se elimina al finalizar el trabajo. El resultado se conserva mediante capturas e informes, no como un enlace a un dashboard permanentemente disponible.

## 7. Evidencias y estado de cumplimiento

| Actividad | Estado comprobado | Evidencia |
|---|---|---|
| CI GitHub Actions | Ejecutada satisfactoriamente | Ejecución n.º 15 y trabajos en verde; commit `a250fea`. |
| Ruff y Trivy | Ejecutados | Pipeline y artefacto de Trivy. |
| Snyk | Ejecutado | Artefacto JSON y revisión de la imagen base en Snyk web. |
| Docker | Servicio accesible desde Ubuntu con usuario autorizado | Salida de `docker ps`. |
| Jenkins | Servidor iniciado y segundo intento de CD reportado como exitoso | Captura de configuración inicial y primer intento; despliegue verificado en Kubernetes. No se conserva captura de la consola SUCCESS del segundo intento. |
| Kubernetes | Clúster operativo | `kubectl --context kind-devops get nodes`, nodo `Ready`. |
| Pipeline CD y aplicación desplegada | Despliegue confirmado | Pod 1/1 Running y Service ClusterIP. |
| Prometheus, Grafana y Alertmanager | Instalados y activos en el clúster local | Pods en estado Running. |
| Dashboard y regla de alerta | Configurados y verificados en el ejecutor temporal | Captura del dashboard, consultas y regla registrada con salud ok. |
| Visualización de métricas | Verificada | Workflow n.º 1 exitoso, paneles de Grafana y resultados JSON de Prometheus. |

Los informes técnicos de seguridad se encuentran en los artefactos de GitHub Actions de la ejecución n.º 15 y se conservan como anexos de esta entrega:

- [Informe Snyk (JSON)](../evidencias/informe-snyk.json).
- [Informe Trivy (TXT)](../evidencias/informe-trivy.txt).
- [CI con Ruff y Trivy](../evidencias/08-ci-ruff-trivy.png).
- [Hallazgos de Snyk en la imagen base](../evidencias/09-snyk-resultados-imagen.png).
- [Recomendaciones de Snyk](../evidencias/10-snyk-recomendaciones.png).
- [Ejecución de CI n.º 15](../evidencias/11-ci-seguridad-ejecucion-15.png).
- [Disponibilidad de Docker](../evidencias/12-docker-funcionando.png).
- [Nodo de Kubernetes en estado Ready](../evidencias/13-cluster-kubernetes.png).
- [Acceso a la configuración inicial de Jenkins](../evidencias/14-jenkins-configuracion-inicial.png).

- [Primer intento del pipeline local de Jenkins](../evidencias/12-jenkins-intento-inicial.png).
- [Despliegue de la aplicación en Kubernetes](../evidencias/13-despliegue-kubernetes.png).
- [Dashboard de Grafana](../evidencias/14-dashboard-grafana.png).
- [Pods de monitoreo activos](../evidencias/15-monitoreo-kubernetes.png).
- [Creación del dashboard y regla de alerta](../evidencias/16-dashboard-regla-creados.png).
- [Reenvío del puerto local de Grafana](../evidencias/17-acceso-grafana-local.png).
- [Bloqueo del entorno virtual](../evidencias/18-bloqueo-virtualbox.png).
- [Ejecución exitosa de verificación de monitoreo](../evidencias/19-verificacion-monitoreo-exitosa.png).
- [Despliegue en el clúster temporal](../evidencias/monitoreo-github/despliegue.txt).
- [Pods del clúster de monitoreo temporal](../evidencias/monitoreo-github/pods-monitoreo.txt).
- [Estado final de pods y servicios](../evidencias/monitoreo-github/estado-final.txt).
- [Consultas y resultados de Prometheus](../evidencias/monitoreo-github/metricas-prometheus.json).
- [Regla aplicada en Kubernetes](../evidencias/monitoreo-github/regla-configurada.yaml).
- [Estado de la alerta en Prometheus](../evidencias/monitoreo-github/alerta-prometheus.json).

Las evidencias describen solamente las etapas realizadas. No se incluyen credenciales ni tokens.

### Ejecuciones verificables

- [Integración continua y seguridad — Ejecución 15](https://github.com/yessicadgo9-star/monitor-temperatura-devops/actions/runs/47739301798)
- [Verificación de monitoreo — Ejecución 1](https://github.com/yessicadgo9-star/monitor-temperatura-devops/actions/runs/47768679429)

## 8. Reflexión sobre eficiencia operativa

La automatización de pruebas y análisis permite detectar problemas antes de desplegar, disminuyendo la revisión manual y mejorando la trazabilidad. Integrar Ruff, Trivy y Snyk amplió el alcance de la validación respecto de la primera entrega: no solo interesa construir una imagen, sino también conocer sus riesgos. La separación entre CI en GitHub Actions y CD en Jenkins permite especializar cada etapa, aunque implementar un entorno local con recursos limitados requiere gestionar el consumo de memoria y las dependencias entre herramientas.

La principal dificultad de este laboratorio fue la preparación del entorno en Windows y VirtualBox. Los inconvenientes de WSL, la instalación de Ubuntu y la configuración de Jenkins evidenciaron la importancia de contar con entornos reproducibles, documentación de instalación y una estrategia de recuperación. La instrumentación de métricas y alertas permitió incorporar un mecanismo de observabilidad. La limitación de memoria del equipo (8 GB de RAM total) y los bloqueos del entorno virtual motivaron el uso de un ejecutor temporal de GitHub Actions. La verificación complementaria terminó en cuatro minutos y generó evidencias de forma automática. Este cambio permitió completar la validación sin reinstalar herramientas ni repetir los bloqueos del equipo. La experiencia resalta la importancia de documentar los resultados, reproducir entornos y diferenciar la disponibilidad de una herramienta de la validación de su funcionamiento. Como trabajo futuro, queda automatizar el inicio de Jenkins después del CI y probar el disparo de alertas ante una falla controlada.


SonarQube no fue ejecutado; la evidencia de análisis de seguridad corresponde a Ruff, Trivy y Snyk.
