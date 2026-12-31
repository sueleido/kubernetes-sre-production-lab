<div align="center">
  <h1>☸️ Kubernetes SRE Production Lab</h1>
  <p><b>Deployments, Liveness/Readiness Probes, HPA, PDB, NetworkPolicies & Kustomize on Local kind</b></p>
  <p>
    <img src="https://img.shields.io/badge/Kubernetes-SRE_Lab-0d1117?style=for-the-badge&logo=kubernetes&logoColor=38bdf8" alt="Kubernetes" />
    <img src="https://img.shields.io/badge/Kustomize-Overlays-0d1117?style=for-the-badge&logo=kubernetes&logoColor=a855f7" alt="Kustomize" />
    <img src="https://img.shields.io/badge/kind-Local_Cluster-0d1117?style=for-the-badge&logo=docker&logoColor=38bdf8" alt="kind" />
  </p>
</div>

---

## 🎯 Objective

This repository demonstrates **production-oriented Kubernetes SRE patterns** running **100% locally** using **kind (Kubernetes in Docker)** and **Kustomize** — zero cloud costs required.

---

## 🏗️ Cluster & Reliability Architecture

```mermaid
flowchart TB
    Kustomize["Kustomize (base + overlays/dev|prod)"] --> NS["Namespace: sre-lab"]
    subgraph NS_Box["Namespace: sre-lab"]
        SVC["ClusterIP Service\nsre-demo-api :80"] --> DEP["Deployment\nsre-demo-api (:8080)"]
        HPA["HorizontalPodAutoscaler\nmin: 2 / max: 6 (CPU 70%)"] -.->|"Scales"| DEP
        PDB["PodDisruptionBudget\nminAvailable: 1"] -.->|"Protects"| DEP
        NP["NetworkPolicy\nIngress: sre-lab only"] -.->|"Restricts"| DEP
    end
```

---

## 📁 Directory Structure

```text
kubernetes-sre-production-lab/
├── README.md
├── .gitignore
├── app/
│   ├── server.py               # Python HTTP service (/healthz, /readyz, /metrics)
│   └── Dockerfile              # Non-root Python 3.12-slim container image
├── kind/
│   └── kind-config.yaml        # 1 control-plane + 2 worker nodes local cluster
├── base/
│   ├── kustomization.yaml
│   ├── namespace.yaml
│   ├── configmap.yaml
│   ├── deployment.yaml         # Probes, resource limits, non-root securityContext
│   ├── service.yaml
│   ├── hpa.yaml
│   ├── pdb.yaml
│   └── networkpolicy.yaml
└── overlays/
    ├── dev/
    └── prod/
```

---

## 🚀 Run Locally with `kind` (Zero Cost)

### Prerequisites
- Docker
- `kind` and `kubectl`

### 1. Create Local Cluster & Build App Image
```bash
kind create cluster --config kind/kind-config.yaml
docker build -t sre-demo-api:local ./app
kind load docker-image sre-demo-api:local --name sre-lab
```

### 2. Deploy with Kustomize (`dev` overlay)
```bash
kubectl apply -k overlays/dev
kubectl -n sre-lab get pods,svc,hpa,pdb,networkpolicy
```

### 3. Test Endpoints via Port-Forward
```bash
kubectl -n sre-lab port-forward svc/sre-demo-api 8080:80
curl http://localhost:8080/healthz
curl http://localhost:8080/metrics
```

### 4. Cleanup
```bash
kind delete cluster --name sre-lab
```

---

## 🔐 Security Best Practices

- **Non-Root Container:** Both `Dockerfile` (`USER appuser`) and `deployment.yaml` (`runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`) enforce least privilege.
- **Resource Guardrails:** CPU and memory `requests` and `limits` prevent noisy-neighbor exhaustion.
- **Network Segmentation:** `NetworkPolicy` restricts ingress on port `8080` to pods within the `sre-lab` namespace.
