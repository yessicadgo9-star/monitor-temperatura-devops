// Primera entrega: definición de entrega de imagen, sin despliegue a Kubernetes.
// Requiere un agente Linux con Git y Docker, identificado como linux-docker.
pipeline {
    agent { label 'linux-docker' }
    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timeout(time: 20, unit: 'MINUTES')
    }
    parameters {
        string(name: 'DOCKERHUB_USUARIO', defaultValue: '',
               description: 'Tu usuario de Docker Hub, en minúsculas; no es una contraseña.')
    }
    stages {
        stage('Clonar repositorio') {
            steps {
                // El repositorio y la rama se configuran en Pipeline script from SCM.
                checkout scm
                script {
                    if (!(params.DOCKERHUB_USUARIO ==~ /[a-z0-9][a-z0-9_-]{2,29}/)) {
                        error('Configura DOCKERHUB_USUARIO antes de ejecutar.')
                    }
                    def commit = sh(script: 'git rev-parse --short=12 HEAD', returnStdout: true).trim()
                    env.IMAGEN = "${params.DOCKERHUB_USUARIO}/monitor-temperatura:${env.BUILD_NUMBER}-${commit}"
                }
            }
        }
        stage('Construir imagen Docker') {
            steps {
                sh 'docker build -t "$IMAGEN" .'
            }
        }
        stage('Publicar imagen') {
            steps {
                // Crear esta credencial en Jenkins: usuario + token de Docker Hub.
                withCredentials([usernamePassword(credentialsId: 'dockerhub-credenciales',
                    usernameVariable: 'REG_USUARIO', passwordVariable: 'REG_TOKEN')]) {
                    sh '''
                        set +x
                        export DOCKER_CONFIG="$(mktemp -d)"
                        trap 'rm -rf "$DOCKER_CONFIG"' EXIT
                        printf '%s' "$REG_TOKEN" | docker login --username "$REG_USUARIO" --password-stdin
                        docker push "$IMAGEN"
                    '''
                }
                echo "Imagen publicada: ${env.IMAGEN}"
            }
        }
    }
    post {
        failure {
            echo 'La entrega falló. Revisa la primera etapa con error antes de reintentar.'
        }
    }
}
