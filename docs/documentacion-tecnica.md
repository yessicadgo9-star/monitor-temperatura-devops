# Documentación técnica: laboratorio de CI/CD

**Estudiante:** Yessica Delgado 
**Asignatura:** Fundamentos de DevOps  
**Proyecto:** Monitor de temperatura

## 1. Objetivo

Configurar un flujo básico de integración continua con GitHub Actions y definir las etapas de entrega continua en Jenkins para una aplicación web.

El caso elegido consiste en ingresar una temperatura y verificar si supera un límite de alerta. Es un ejemplo relacionado con mi formación en ingeniería en automatización, desarrollado con un alcance sencillo para practicar las herramientas del curso.

## 2. Descripción de la aplicación

La aplicación utiliza Python y Flask. Cuenta con un formulario donde se ingresa una temperatura:

- Menor de 80 °C: estado NORMAL.
- Igual o mayor de 80 °C: estado ALERTA.
- Dato vacío, texto o valor numérico no finito: entrada inválida.

El límite es una condición definida para el ejercicio y no representa una especificación de un equipo industrial. La aplicación no recibe información de sensores reales.

También se incluye la ruta `/health`, que permite comprobar que el servicio responde.

## 3. Herramientas utilizadas

| Herramienta | Uso y motivo de selección |
| --- | --- |
| Git y GitHub | Guardar el código y mantener un registro de los cambios. |
| Python y Flask | Construir una aplicación web pequeña con una estructura fácil de revisar. |
| pytest | Automatizar las pruebas de la aplicación y comprobar distintos datos de entrada. |
| GitHub Actions | Ejecutar las validaciones desde el repositorio, sin instalar un servidor de CI propio. |
| Docker | Empaquetar la aplicación y sus dependencias en una imagen. |
| Jenkins | Definir mediante un Jenkinsfile las etapas de construcción y publicación de la imagen. |

## 4. Integración continua con GitHub Actions

La configuración se encuentra en `.github/workflows/ci.yml`. El flujo se activa con eventos push y pull request. También permite una ejecución manual.

| Etapa | Propósito |
| --- | --- |
| Descargar el código | Obtener los archivos de la versión que se va a validar. |
| Preparar Python | Configurar Python 3.12 en el entorno de ejecución. |
| Instalar dependencias | Instalar los paquetes de la aplicación y de las pruebas. |
| Comprobar dependencias | Revisar que no existan incompatibilidades declaradas entre los paquetes instalados. |
| Validar sintaxis | Comprobar que los archivos Python puedan compilarse sin errores de sintaxis. |
| Ejecutar pruebas | Revisar el comportamiento de la aplicación mediante pytest. |
| Comprobar construcción Docker | Verificar que el Dockerfile permita construir la imagen. |

Si una de estas etapas falla, el trabajo se marca como fallido y las etapas siguientes normalmente no se ejecutan. El registro permite identificar dónde ocurrió el problema.

La validación de sintaxis no reemplaza las pruebas funcionales ni constituye un análisis de seguridad.

## 5. Pruebas realizadas

Se definieron 15 casos de prueba que comprueban:

- La carga del formulario.
- La respuesta de la ruta `/health`.
- La clasificación de temperaturas por debajo y por encima del límite.
- El comportamiento exacto en 80 °C.
- El rechazo de entradas vacías, texto, NaN e infinito.
- La respuesta cuando falta el campo de temperatura.
- La presentación de los estados NORMAL y ALERTA en el formulario.

Estas pruebas revisan las reglas del ejercicio. No validan la conexión con equipos industriales ni el rendimiento bajo muchos usuarios.

## 6. Entrega continua definida en Jenkins

El archivo `Jenkinsfile` contiene las siguientes etapas:

| Etapa | Descripción |
| --- | --- |
| Clonar repositorio | Obtener el código desde el repositorio configurado en Jenkins. |
| Construir imagen Docker | Crear la imagen de la aplicación con el Dockerfile. |
| Publicar imagen | Autenticarse en Docker Hub y enviar la imagen al registro. |

La etiqueta de la imagen combina el número de ejecución de Jenkins y una identificación del commit. Esto permite relacionar la imagen con la versión del código utilizada.

Para ejecutar este pipeline se requiere un agente con la etiqueta `linux-docker`, Git y Docker disponibles, el parámetro `DOCKERHUB_USUARIO` y las credenciales `dockerhub-credenciales` configuradas en Jenkins.

Las credenciales se almacenan en Jenkins, no en el repositorio.

En esta entrega se presenta la definición del pipeline. No se ha ejecutado Jenkins ni publicado la imagen en Docker Hub, de acuerdo con el alcance permitido en el apartado C de la guía.

La conexión entre GitHub Actions y Jenkins no está automatizada. Antes de ejecutar Jenkins se debe seleccionar el mismo commit que haya superado la integración continua.

## 7. Resultados y evidencias

En la ejecución de GitHub Actions asociada al commit `1e1d863` se obtuvieron los siguientes resultados:

| Comprobación | Resultado observado |
| --- | --- |
| Activación por push | Ejecución automática registrada. |
| Trabajo `validar` | Finalizado correctamente. |
| Pruebas automatizadas | 15 aprobadas. |
| Construcción Docker | Imagen `monitor-temperatura:ci` construida correctamente. |

La construcción de la imagen ocurrió en el entorno de GitHub Actions. Este resultado no significa que se haya publicado en Docker Hub o desplegado la aplicación.

### Etapas del pipeline

![Etapas de CI completadas](../evidencias/02-pipeline-ci.png)

### Resultado de las pruebas

![Resultado de las 15 pruebas](../evidencias/03-pruebas.png)

### Construcción de la imagen

![Construcción Docker completada](../evidencias/04-docker-ci.png)

La ejecución se puede consultar en:

https://github.com/yessicadgo9-star/monitor-temperatura-devops/actions/runs/46285605921

### Comprobación de la aplicación en el entorno local

Se ejecutó la aplicación en el computador utilizando Python 3.12.10. Desde el formulario se ingresaron dos temperaturas para comprobar los resultados:

- Con 65 °C se obtuvo el estado NORMAL.
- Con 80 °C se obtuvo el estado ALERTA, correspondiente al límite definido.

Estas comprobaciones muestran el funcionamiento local del formulario y complementan las pruebas automatizadas.

![Aplicación con resultado NORMAL](../evidencias/05-app-normal.png)

![Aplicación con resultado ALERTA](../evidencias/06-app-alerta.png)

## 8. Conclusiones

El laboratorio permitió comprobar cómo un cambio enviado al repositorio puede activar la instalación de dependencias, las pruebas y la construcción de una imagen sin repetir cada paso manualmente. En este caso, las validaciones finalizaron correctamente. También se definieron las etapas necesarias para publicar la imagen mediante Jenkins, aunque su ejecución queda pendiente. El despliegue en Kubernetes y el monitoreo corresponden a fases posteriores del proyecto.
