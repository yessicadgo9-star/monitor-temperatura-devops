pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timeout(time: 20, unit: 'MINUTES')
    }

    stages {
        stage('Clonar repositorio') {
            steps {
                checkout scm
                script {
                    def commit = sh(
                        script: 'git rev-parse --short HEAD',
                        returnStdout: true
                    ).trim()
                    env.IMAGEN = "monitor-temperatura:${env.BUILD_NUMBER}-${commit}"
                }
            }
        }
        stage('Construir imagen Docker') {
            steps {
                sh 'docker build -t "$IMAGEN" .'
            }
        }
        stage('Cargar imagen en Kubernetes') {
            steps {
                sh 'kind load docker-image "$IMAGEN" --name devops'
            }
        }
        stage('Desplegar aplicacion') {
            steps {
                sh '''
                    sed "s|monitor-temperatura:lab|$IMAGEN|g" k8s/monitor-temperatura.yaml | kubectl --context kind-devops apply -f -
                    kubectl --context kind-devops -n devops rollout status deployment/monitor-temperatura --timeout=180s
                '''
            }
        }
        stage('Verificar despliegue') {
            steps {
                sh '''
                    kubectl --context kind-devops -n devops get deployments,pods,services
                    kubectl --context kind-devops -n devops port-forward svc/monitor-temperatura 18080:80 &
                    PID=$!
                    trap 'kill "$PID" 2>/dev/null || true' EXIT
                    curl --retry 10 --retry-connrefused --retry-delay 2 -fsS http://127.0.0.1:18080/ > /dev/null
                    echo "Aplicacion accesible correctamente"
                '''
            }
        }
    }

    post {
        success {
            echo 'Despliegue en Kubernetes exitoso'
        }
        failure {
            echo 'Revisar la etapa que presento el error'
        }
    }
}
