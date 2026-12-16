pipeline {
    agent any
    options {
        timestamps()
        disableConcurrentBuilds()
    }
    environment {
        IMAGE_NAME = 'fastapi-demo'
        IMAGE_TAG = "${BUILD_NUMBER}"
        KIND_CLUSTER = 'fastapi-cluster'
        KUBECTL_CONTEXT = 'kind-fastapi-cluster'
    }
    stages {
        stage('Check Ubuntu Agent') {
            steps {
                sh '''
                    set -eu
                    uname -a
                    python3 --version
                    docker --version
                    kubectl version --client
                    kind version
                    trivy --version
                    docker info >/dev/null
                '''
            }
        }
        stage('Test') {
            steps {
                sh '''
                    set -eu
                    python3 -m venv .venv
                    .venv/bin/python -m pip install --upgrade pip
                    .venv/bin/python -m pip install -r requirements.txt
                    .venv/bin/python -m pytest tests -v
                    echo "ALL TESTS PASSED"
                '''
            }
        }
        stage('Build Docker Image') {
            steps {
                sh '''
                    set -eu
                    docker build --build-arg APP_VERSION="${IMAGE_TAG}" -t "${IMAGE_NAME}:${IMAGE_TAG}" .
                    docker images "${IMAGE_NAME}"
                '''
            }
        }
        stage('Trivy Vulnerability Scan') {
            steps {
                sh '''
                    set -eu
                    trivy image --severity CRITICAL --ignore-unfixed --exit-code 1 "${IMAGE_NAME}:${IMAGE_TAG}"
                '''
            }
        }
        stage('Create or Check Kind Cluster') {
            steps {
                sh '''
                    set -eu
                    if kind get clusters | grep -qx "${KIND_CLUSTER}"; then
                        echo "Kind cluster ${KIND_CLUSTER} already exists"
                    else
                        kind create cluster --name "${KIND_CLUSTER}" --config kind-config.yaml
                    fi
                    kubectl --context "${KUBECTL_CONTEXT}" cluster-info
                    kubectl --context "${KUBECTL_CONTEXT}" get nodes
                '''
            }
        }
        stage('Install Kind Persistent Storage') {
            steps {
                sh '''
                    set -eu
                    kubectl --context "${KUBECTL_CONTEXT}" apply -f https://raw.githubusercontent.com/rancher/local-path-provisioner/v0.0.39/deploy/local-path-storage.yaml
                    kubectl --context "${KUBECTL_CONTEXT}" -n local-path-storage rollout status deployment/local-path-provisioner --timeout=180s
                    kubectl --context "${KUBECTL_CONTEXT}" get storageclass
                '''
            }
        }
        stage('Load Docker Image into Kind') {
            steps {
                sh '''
                    set -eu
                    kind load docker-image "${IMAGE_NAME}:${IMAGE_TAG}" --name "${KIND_CLUSTER}"
                    echo "IMAGE LOADED INTO KIND"
                '''
            }
        }
        stage('Create Persistent Storage') {
            steps {
                sh '''
                    set -eu
                    kubectl --context "${KUBECTL_CONTEXT}" apply -f k8s/pvc.yaml
                    kubectl --context "${KUBECTL_CONTEXT}" get pvc
                    # Wait for Bound after a pod is scheduled: local-path uses WaitForFirstConsumer.
                '''
            }
        }
        stage('Deploy to Kubernetes') {
            steps {
                sh '''
                    set -eu
                    kubectl --context "${KUBECTL_CONTEXT}" apply -f k8s/service.yaml
                    kubectl --context "${KUBECTL_CONTEXT}" apply -f k8s/deployment.yaml
                    kubectl --context "${KUBECTL_CONTEXT}" set image deployment/fastapi-demo fastapi="${IMAGE_NAME}:${IMAGE_TAG}"
                    kubectl --context "${KUBECTL_CONTEXT}" rollout status deployment/fastapi-demo --timeout=240s
                    kubectl --context "${KUBECTL_CONTEXT}" wait --for=jsonpath='{.status.phase}'=Bound pvc/fastapi-pvc --timeout=180s
                    echo "DEPLOYMENT SUCCESSFUL"
                '''
            }
        }
        stage('Verify Deployment') {
            steps {
                sh '''
                    set -eu
                    kubectl --context "${KUBECTL_CONTEXT}" get deployments
                    kubectl --context "${KUBECTL_CONTEXT}" get pods -o wide
                    kubectl --context "${KUBECTL_CONTEXT}" get pvc
                    kubectl --context "${KUBECTL_CONTEXT}" get services
                    echo "Deployed image:"
                    kubectl --context "${KUBECTL_CONTEXT}" get deployment fastapi-demo -o jsonpath='{.spec.template.spec.containers[0].image}'
                    echo
                    echo "Application URL: http://127.0.0.1:30080"
                '''
            }
        }
    }
    post {
        success {
            echo "SUCCESS: fastapi-demo:${BUILD_NUMBER} deployed to Kind (${KIND_CLUSTER})"
        }
        failure {
            echo 'PIPELINE FAILED - inspect the failed stage and Kubernetes pod events'
        }
        always {
            echo 'PIPELINE EXECUTION COMPLETED'
        }
    }
}
