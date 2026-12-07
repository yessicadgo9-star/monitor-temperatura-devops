# Monitor de temperatura — Laboratorio DevOps

Este proyecto corresponde al laboratorio técnico de Fundamentos de DevOps. Consiste en una aplicación web sencilla que clasifica una temperatura en estado normal o de alerta. Elegí este ejemplo por su relación con mi formación en ingeniería en automatización.

El objetivo de la segunda entrega es implementar la integración y entrega continua de la aplicación, incorporar análisis de seguridad y desplegarla en Kubernetes con monitoreo.

## Funcionamiento de la aplicación

La aplicación está desarrollada en Python con Flask.

- Temperatura menor de 80 °C: estado NORMAL.
- Temperatura igual o mayor de 80 °C: estado ALERTA.
- Una entrada vacía o que no sea un número válido y finito genera un error.
- La ruta `/health` permite comprobar que la aplicación responde.

El límite de 80 °C se utiliza únicamente como ejemplo académico. La aplicación recibe datos por medio de un formulario; no está conectada a sensores ni controla equipos.

## Estructura del repositorio

| Archivo o carpeta | Función |
| --- | --- |
| `app.py`, `templates/` | Lógica y página web de la aplicación. |
| `tests/`, `pytest.ini` | Pruebas automatizadas. |
| `requirements.txt`, `requirements-dev.txt` | Dependencias de ejecución y desarrollo. |
| `.github/workflows/ci.yml` | Integración continua y análisis de seguridad. |
| `.github/workflows/monitoreo.yml` | Verificación complementaria del monitoreo en un ejecutor de GitHub Actions. |
| `Dockerfile`, `.dockerignore` | Construcción de la imagen Docker. |
| `Jenkinsfile` | Pipeline de entrega continua a Kubernetes. |
| `k8s/monitor-temperatura.yaml` | Namespace, Deployment y Service de la aplicación. |
| `monitoring/` | Configuración de Prometheus, Grafana, dashboard y regla de alerta. |
| `docs/` | Documentación técnica e informes de las entregas. |
| `evidencias/` | Capturas y resultados de integración, seguridad, despliegue y monitoreo. |
| `.gitignore` | Exclusión de archivos locales del control de versiones. |

## Ejecución local

Se requiere Python 3.12. Desde la raíz del proyecto:

```bash
python -m venv .venv
```

Activación en Windows (CMD):

```bat
.venv\Scripts\activate.bat
```

Activación en Linux:

```bash
source .venv/bin/activate
```

Instalación y ejecución:

```bash
python -m pip install -r requirements-dev.txt
python app.py
```

La aplicación se encuentra en http://127.0.0.1:5000. Las pruebas se ejecutan con:

```bash
python -m pytest -v
```

## Integración continua (CI) y seguridad

GitHub Actions ejecuta el workflow ante push, pull request o ejecución manual. Se comprueba la instalación de dependencias, la sintaxis, las pruebas unitarias y la construcción de la imagen Docker. Se incorporaron Ruff para lint, Trivy para analizar la imagen y Snyk para el análisis de dependencias, atendiendo las dos observaciones de la primera entrega.

La ejecución n.º 15 del CI terminó satisfactoriamente y produjo dos informes de seguridad. El resultado de los escáneres es diagnóstico: la existencia de un pipeline exitoso no significa que la imagen esté libre de vulnerabilidades.

## Entrega continua (CD) con Jenkins

El pipeline de Jenkins obtiene el código del repositorio, construye la imagen Docker con una etiqueta asociada al commit y número de ejecución, la carga en el clúster Kind `devops`, aplica el Deployment y el Service y comprueba la disponibilidad de la aplicación.

La ejecución del pipeline se realizó en el entorno local Ubuntu/VirtualBox. El segundo intento del pipeline se reportó como exitoso y se comprobó que la aplicación quedaba en estado `1/1 Running` y que su servicio interno estaba disponible en Kubernetes. El inicio del CD se realiza manualmente; no se ha configurado un disparador automático desde GitHub Actions. No se requiere publicar la imagen en Docker Hub en este laboratorio local.

## Monitoreo

Se instaló kube-prometheus-stack en el namespace `monitoring` mediante Helm. Se verificaron los pods de Prometheus, Grafana, Alertmanager y los exportadores en ejecución. La configuración del proyecto incorpora un dashboard con CPU, memoria, pods en ejecución y réplicas disponibles, y una regla de alerta por ausencia de réplicas durante dos minutos.

La máquina virtual presentó bloqueos recurrentes al intentar acceder al dashboard. Para completar la verificación se incorporó un workflow manual que reproduce el despliegue en un clúster temporal de GitHub Actions y genera evidencias de las métricas y del dashboard. Esta verificación es complementaria a la ejecución del CD en Jenkins y no reemplaza dicho pipeline. La ejecución n.º 1 del workflow, correspondiente al commit `2f74112`, finalizó satisfactoriamente en 4 minutos. Prometheus obtuvo métricas de CPU y memoria; Grafana mostró un pod en ejecución y una réplica disponible. La regla de alerta se encontraba registrada, con estado `inactive` y salud `ok`, coherente con el estado normal del Deployment.

La captura real del [dashboard de Grafana](evidencias/14-dashboard-grafana.png) y los [resultados de Prometheus](evidencias/monitoreo-github/metricas-prometheus.json) documentan la ejecución. El clúster de GitHub Actions es temporal; el dashboard no permanece accesible al finalizar la ejecución, pero sus evidencias se conservan en el repositorio.

## Resultados y documentación

El detalle de las etapas, los hallazgos de seguridad, las limitaciones del entorno y las evidencias se encuentra en el [informe técnico de la segunda entrega](docs/informe-entrega-2.md). La configuración de monitoreo se describe en [monitoring/README.md](monitoring/README.md).

SonarQube no fue ejecutado. El análisis de seguridad se realizó con Ruff, Trivy y Snyk; la rúbrica admite SonarQube y/o Snyk.
