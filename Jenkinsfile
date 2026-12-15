
pipeline {

    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    environment {
        IMAGE_NAME = 'fastapi-demo'
        IMAGE_TAG = "${BUILD_NUMBER}"
    }

    stages {

        stage('Test') {
            steps {

                echo 'Running Python Tests'

                bat '''
                    python -m pip install -r requirements.txt

                    if errorlevel 1 exit /b 1

                    python -m pytest tests -v

                    if errorlevel 1 exit /b 1

                    echo ALL TESTS PASSED
                '''
            }
        }

        stage('Build Docker Image') {
            steps {

                echo 'Building Docker Image'

                bat '''
                    echo Building %IMAGE_NAME%:%IMAGE_TAG%

                    docker build --build-arg APP_VERSION=%IMAGE_TAG% -t %IMAGE_NAME%:%IMAGE_TAG% .

                    if errorlevel 1 exit /b 1

                    docker images fastapi-demo
                '''
            }
        }
        
       stage('Trivy Vulnerability Scan') {
       steps {
       
       bat '''
         trivy image ^
          --severity HIGH,CRITICAL ^
          --ignore-unfixed ^
          --exit-code 1 ^
          %IMAGE_NAME%:%IMAGE_TAG%
        '''
    }
   }

        stage('Create Persistent Storage') {
            steps {

                echo 'Creating Kubernetes PVC'

                bat '''
                    kubectl apply -f k8s/pvc.yaml

                    if errorlevel 1 exit /b 1

                    kubectl wait --for=jsonpath="{.status.phase}"=Bound pvc/fastapi-pvc --timeout=120s

                    if errorlevel 1 exit /b 1

                    kubectl get pvc
                '''
            }
        }

        stage('Deploy to Kubernetes') {
            steps {

                echo 'Deploying FastAPI application'

                bat '''
                    kubectl get nodes

                    if errorlevel 1 exit /b 1

                    kubectl apply -f k8s/service.yaml

                    if errorlevel 1 exit /b 1

                    kubectl get deployment fastapi-demo >nul 2>&1

                    if errorlevel 1 (
                        kubectl apply -f k8s/deployment.yaml
                        if errorlevel 1 exit /b 1
                    )

                    kubectl set image deployment/fastapi-demo fastapi=fastapi-demo:%IMAGE_TAG%

                    if errorlevel 1 exit /b 1

                    kubectl rollout status deployment/fastapi-demo --timeout=180s

                    if errorlevel 1 exit /b 1

                    echo DEPLOYMENT SUCCESSFUL
                '''
            }
        }

        stage('Verify Deployment') {
            steps {

                echo 'Verifying Kubernetes resources'

                bat '''
                    kubectl get deployments

                    kubectl get pods

                    kubectl get pvc

                    kubectl get services

                    kubectl get deployment fastapi-demo -o jsonpath="{.spec.template.spec.containers[0].image}"

                    echo.
                '''
            }
        }
    }

    post {

        success {
            echo "SUCCESS: fastapi-demo:${BUILD_NUMBER} deployed successfully"
        }

        failure {
            echo 'PIPELINE FAILED'
        }

        always {
            echo 'PIPELINE EXECUTION COMPLETED'
        }
    }
}
