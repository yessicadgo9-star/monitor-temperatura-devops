# Laboratorio técnico – Integración continua, entrega continua, seguridad y monitoreo

**Estudiante:** Yessica Alexandra Delgado Galindo  
**Asignatura:** Fundamentos de DevOps  
**Proyecto:** Monitor de temperatura  
**Fecha:** 6 de diciembre de 2026  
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
    K --> M[Prometheus y Grafana: monitoreo previsto]
```

**CI implementada y ejecutada:** GitHub Actions utiliza el workflow `.github/workflows/ci.yml`. En la primera entrega se validaron las dependencias, sintaxis, pruebas unitarias y la construcción Docker. En la segunda se añadieron lint con Ruff, escaneo de imagen con Trivy y análisis de dependencias con Snyk. La ejecución n.º 15, correspondiente al commit `a250fea`, finalizó en estado *Success* en 34 segundos, con los trabajos `lint`, `validar` y `seguridad-snyk` y los artefactos `informe-seguridad-snyk` e `informe-seguridad-trivy`.

**CD local:** Jenkins es la herramienta elegida para ejecutar el flujo descrito en `Jenkinsfile`. Se preparó la configuración para clonar el repositorio, construir una imagen con una etiqueta asociada a la compilación y al commit, cargarla en Kind, aplicar los manifiestos y comprobar la disponibilidad de la aplicación. El entorno emplea un clúster de un nodo, por lo cual no necesita publicar la imagen en un registro externo para la demostración. La ejecución de CD se reportará según el resultado real obtenido en Jenkins; no se considera validada únicamente por contar con el archivo de configuración.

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
| Prometheus y Grafana | Herramientas seleccionadas para recopilar y visualizar métricas operativas, respectivamente. |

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

El diseño del despliegue considera un namespace `devops`, un Deployment de una réplica, límites y solicitudes de recursos, comprobaciones TCP de disponibilidad y un Service ClusterIP que dirige el puerto 80 al puerto 8080 de la aplicación. La imagen local se carga desde Docker al clúster Kind antes de aplicar la configuración. Se debe distinguir entre la disponibilidad del nodo y la ejecución real del despliegue de la aplicación.

## 6. Monitoreo

Se preparó una configuración de monitoreo reproducible, incluida en la carpeta [monitoring](../../monitoring/README.md), mediante el chart kube-prometheus-stack de Helm. Prometheus recopilará métricas de Kubernetes y Grafana las visualizará. La configuración incluye un dashboard específico y una regla de alerta; su despliegue y funcionamiento requieren validación. Las métricas prioritarias son consumo de CPU y memoria de los contenedores, pods en ejecución y réplicas disponibles del Deployment. Una alerta recomendada consiste en detectar cuando el número de réplicas disponibles del monitor de temperatura es inferior a uno durante un periodo sostenido.

**Alcance confirmado a la fecha de esta versión del informe:** todavía no se cuenta con evidencia comprobada de la ejecución de Prometheus, Grafana ni de un dashboard activo. El monitoreo permanece como actividad pendiente de validación. No se incluyen capturas simuladas ni valores de métricas inventados.

## 7. Evidencias y estado de cumplimiento

| Actividad | Estado comprobado | Evidencia |
|---|---|---|
| CI GitHub Actions | Ejecutada satisfactoriamente | Ejecución n.º 15 y trabajos en verde; commit `a250fea`. |
| Ruff y Trivy | Ejecutados | Pipeline y artefacto de Trivy. |
| Snyk | Ejecutado | Artefacto JSON y revisión de la imagen base en Snyk web. |
| Docker | Servicio accesible desde Ubuntu con usuario autorizado | Salida de `docker ps`. |
| Jenkins | Servidor iniciado | Mensaje de consola `Jenkins is fully up and running`; no publicar captura con contraseña inicial. |
| Kubernetes | Clúster operativo | `kubectl --context kind-devops get nodes`, nodo `Ready`. |
| Pipeline CD y aplicación desplegada | Pendientes de confirmar ejecución | Resultado de Jenkins y salida de despliegue, únicamente cuando se obtengan. |
| Dashboard Prometheus/Grafana | Pendiente de confirmar | Captura real del dashboard, cuando esté operativo. |

Los informes técnicos de seguridad se encuentran en los artefactos de GitHub Actions de la ejecución n.º 15 y se conservan como anexos de esta entrega:

- [Informe Snyk (JSON)](monitor-temperatura-devops/evidencias/informe-snyk.json).
- [Informe Trivy (TXT)](monitor-temperatura-devops/evidencias/informe-trivy.txt).
- [CI con Ruff y Trivy](monitor-temperatura-devops/evidencias/08-ci-ruff-trivy.png).
- [Hallazgos de Snyk en la imagen base](monitor-temperatura-devops/evidencias/09-snyk-resultados-imagen.png).
- [Recomendaciones de Snyk](monitor-temperatura-devops/evidencias/10-snyk-recomendaciones.png).
- [Ejecución de CI n.º 15](monitor-temperatura-devops/evidencias/11-ci-seguridad-ejecucion-15.png).
- [Disponibilidad de Docker](monitor-temperatura-devops/evidencias/12-docker-funcionando.png).
- [Nodo de Kubernetes en estado Ready](monitor-temperatura-devops/evidencias/13-cluster-kubernetes.png).
- [Acceso a la configuración inicial de Jenkins](monitor-temperatura-devops/evidencias/14-jenkins-configuracion-inicial.png).

Las evidencias describen solamente las etapas realizadas. No se incluyen credenciales ni tokens.

## 8. Reflexión sobre eficiencia operativa

La automatización de pruebas y análisis permite detectar problemas antes de desplegar, disminuyendo la revisión manual y mejorando la trazabilidad. Integrar Ruff, Trivy y Snyk amplió el alcance de la validación respecto de la primera entrega: no solo interesa construir una imagen, sino también conocer sus riesgos. La separación entre CI en GitHub Actions y CD en Jenkins permite especializar cada etapa, aunque implementar un entorno local con recursos limitados requiere gestionar el consumo de memoria y las dependencias entre herramientas.

La principal dificultad de este laboratorio fue la preparación del entorno en Windows y VirtualBox. Los inconvenientes de WSL, la instalación de Ubuntu y la configuración de Jenkins evidenciaron la importancia de contar con entornos reproducibles, documentación de instalación y una estrategia de recuperación. La instrumentación de métricas y alertas es el paso siguiente para cerrar el ciclo de retroalimentación operacional. Se mantiene un registro explícito de lo efectivamente ejecutado y de lo que falta verificar, con el fin de conservar la rigurosidad y transparencia de la entrega.
