# FastAPI demo: Ubuntu 24.04 LTS + Jenkins + Docker + Kind

This bundle adapts the supplied Windows Jenkins pipeline and Kubernetes
manifests for a Linux Jenkins agent running Ubuntu 24.04 LTS.

## Project layout

```text
.
├── Jenkinsfile
├── Dockerfile
├── requirements.txt
├── kind-config.yaml
├── .dockerignore
├── app/
│   └── main.py
├── tests/
└── k8s/
    ├── deployment.yaml
    ├── pvc.yaml
    └── service.yaml
```

The uploaded `main.py`, `database.py`, and `test_main.py` are included in
the correct `app/` and `tests/` package directories. An `app/__init__.py`
package marker is included so imports work consistently in pytest and Docker.

## Changes made

- Replaced Windows `bat` steps with Ubuntu-compatible Jenkins `sh` steps.
- Uses a Python virtual environment for tests, avoiding Ubuntu 24.04's
  externally-managed system Python environment.
- Builds `fastapi-demo:<BUILD_NUMBER>`.
- Loads the local image into Kind before deploying it.
- Adds a Kind NodePort mapping for host port `30080`.
- Installs Rancher Local Path Provisioner and configures the PVC to use
  StorageClass `local-path`.
- Waits for the PVC to become Bound after the Deployment schedules a pod.
  This matters because the provisioner's StorageClass uses
  `WaitForFirstConsumer`.
- Retains your FastAPI port 8000, `/health` probes, database path
  `/data/inventory.db`, PVC name, Service name, and resource limits.

## Ubuntu 24.04 prerequisites

Install these tools on the machine that runs the Jenkins agent:

- Python 3 and `python3-venv`
- Docker Engine
- kubectl
- Kind
- Trivy

Official guides:

- Docker Engine: https://docs.docker.com/engine/install/ubuntu/
- kubectl: https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/
- Kind: https://kind.sigs.k8s.io/docs/user/quick-start/
- Trivy: https://trivy.dev/latest/getting-started/installation/

The Jenkins agent account must be able to use Docker. For a Jenkins service
running as the `jenkins` account, an administrator commonly runs:

```bash
sudo usermod -aG docker jenkins
sudo systemctl restart jenkins
```

A restart of the agent process may be required for group membership to take
effect. Docker group membership grants effectively root-level host access;
follow your organization's security policy.

Verify the tools as the same account that runs the Jenkins agent:

```bash
python3 --version
docker version
kubectl version --client
kind version
trivy --version
docker info
```

## Jenkins configuration

1. Put this `Jenkinsfile` at the repository root.
2. Ensure the Jenkins job checks out the repository.
3. Ensure the agent has the prerequisites above.
4. Ensure your repository contains `app/` (including `app/main.py`) and `tests/`.
5. Run the pipeline.

The pipeline downloads the Local Path Provisioner manifest from the pinned
upstream v0.0.39 URL during deployment. The agent needs access to
raw.githubusercontent.com and the relevant container registries.

## Kind cluster and application URL

The pipeline creates a cluster named `fastapi-cluster` using `kind-config.yaml`.
The mapping forwards host `127.0.0.1:30080` to the Kind node's NodePort `30080`.

After a successful deployment:

```text
http://127.0.0.1:30080
http://127.0.0.1:30080/health
```

If `fastapi-cluster` already existed before this configuration was added,
Kind will not retrofit port mappings onto it. Use a new cluster name, or
deliberately recreate the old cluster after confirming its Kubernetes
resources and locally stored data can be discarded. Deleting a Kind cluster
deletes its node containers and the local-path data stored inside them.

## Persistent storage note

The PVC uses the `local-path` StorageClass. This is local development/test
storage inside the Kind node, not production-grade durable storage. Deleting
the Kind cluster can delete the SQLite database stored in that cluster.

## Troubleshooting

```bash
kubectl --context kind-fastapi-cluster get nodes
kubectl --context kind-fastapi-cluster get pods -A
kubectl --context kind-fastapi-cluster get pvc
kubectl --context kind-fastapi-cluster get storageclass
kubectl --context kind-fastapi-cluster describe pod -l app=fastapi-demo
kubectl --context kind-fastapi-cluster logs deployment/fastapi-demo
```

A CRITICAL Trivy finding intentionally fails the pipeline because the scan
uses `--exit-code 1`.


## Application and test files

- `app/main.py`: FastAPI UI and REST endpoints, including `/health` and `/version`.
- `app/database.py`: SQLite data access; `DB_PATH` defaults to `/data/inventory.db`.
- `tests/test_main.py`: API tests, including create, read, update, delete and not-found cases.

The application Python code does not use Windows-only APIs. Ubuntu compatibility
is provided by the Linux-based Docker image, Python virtual environment in
Jenkins, and the package directory layout. The test suite uses pytest and
FastAPI's `TestClient` with HTTPX.
