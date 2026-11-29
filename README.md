# Monitor de temperatura — Laboratorio DevOps

Este proyecto corresponde a la actividad 3 de Fundamentos de DevOps. Consiste en una aplicación web sencilla para ingresar una temperatura e indicar si se encuentra en estado normal o de alerta.

Elegí este ejemplo por su relación con mi formación en ingeniería en automatización. El objetivo del laboratorio es aprender a validar el código automáticamente con GitHub Actions y definir las etapas de entrega con Jenkins.

## Funcionamiento de la aplicación

La aplicación está desarrollada en Python con Flask.

- Si la temperatura es menor de 80 °C, muestra el estado NORMAL.
- Si la temperatura es igual o mayor de 80 °C, muestra el estado ALERTA.
- Si el dato está vacío o no es un número válido y finito, muestra un error.
- La ruta `/health` permite comprobar que la aplicación responde.

El límite de 80 °C se utiliza únicamente como ejemplo académico. La aplicación recibe los datos mediante un formulario; no está conectada a sensores ni controla equipos.

## Archivos principales

| Archivo o carpeta | Función |
| --- | --- |
| `app.py` | Contiene la lógica de la aplicación. |
| `templates/` | Contiene la página del formulario. |
| `tests/` | Contiene las pruebas automatizadas. |
| `requirements.txt` | Define las dependencias de la aplicación. |
| `requirements-dev.txt` | Incluye las dependencias para ejecutar las pruebas. |
| `pytest.ini` | Configura la búsqueda de pruebas. |
| `.github/workflows/ci.yml` | Define la integración continua con GitHub Actions. |
| `Dockerfile` | Define cómo construir la imagen de la aplicación. |
| `Jenkinsfile` | Define las etapas de entrega continua con Jenkins. |
| `.gitignore` | Excluye archivos locales del control de versiones. |
| `.dockerignore` | Excluye archivos innecesarios de la construcción Docker. |

## Ejecución local

Se necesita Python 3.12. Desde una terminal, dentro de la carpeta del proyecto, se crea un entorno virtual:

```bash
python -m venv .venv
```

En Windows, usando la terminal CMD, se activa con:

```bat
.venv\Scripts\activate.bat
```

Después se instalan las dependencias y se inicia la aplicación:

```bash
python -m pip install -r requirements-dev.txt
python app.py
```

La aplicación se abre en el navegador en:

http://127.0.0.1:5000

Para detenerla, se presiona Ctrl + C en la terminal.

## Pruebas automatizadas

Las pruebas se ejecutan con:

```bash
python -m pytest -v
```

Se revisa que el formulario cargue, que la ruta de estado responda y que las temperaturas se clasifiquen correctamente. También se comprueba el rechazo de entradas inválidas y el comportamiento en el límite de 80 °C.

En la ejecución de GitHub Actions correspondiente al commit `1e1d863`, las 15 pruebas finalizaron correctamente.

## Integración continua con GitHub Actions

El flujo se activa cuando se realiza un push o un pull request. También permite iniciarlo manualmente.

Las etapas son:

1. Descargar el código del repositorio.
2. Preparar Python 3.12.
3. Instalar las dependencias.
4. Comprobar la compatibilidad de las dependencias instaladas.
5. Validar la sintaxis del código.
6. Ejecutar las pruebas.
7. Comprobar la construcción de la imagen Docker.

Esto permite detectar errores antes de continuar con la entrega de la aplicación. La construcción Docker en este flujo no publica la imagen ni despliega la aplicación.

## Entrega continua con Jenkins

El archivo `Jenkinsfile` define tres etapas:

1. Clonar el repositorio.
2. Construir una imagen Docker.
3. Publicar la imagen en Docker Hub.

Para ejecutarlo se necesita un agente Jenkins con la etiqueta `linux-docker`, con Git y Docker disponibles. También se debe indicar el usuario de Docker Hub mediante el parámetro `DOCKERHUB_USUARIO` y configurar las credenciales con el identificador `dockerhub-credenciales`.

Las credenciales deben almacenarse en Jenkins y no dentro del código.

En esta primera entrega se presenta la definición de las etapas. El pipeline de Jenkins todavía no se ha ejecutado. Antes de una ejecución, se debe seleccionar una versión del código que haya superado la validación en GitHub Actions.

## Resultados y alcance

Se verificó una ejecución automática de GitHub Actions mediante un push al repositorio. Las 15 pruebas pasaron y la imagen Docker se construyó correctamente.

Quedan fuera de esta entrega la ejecución de Jenkins, la publicación de la imagen en Docker Hub y el despliegue en Kubernetes. Tampoco se ha implementado una conexión automática entre GitHub Actions y Jenkins.
