# Quickstart: Kubernetes Deployment

**Feature**: 007-k8s-deployment
**Date**: 2026-02-05
**Agent**: kubectl-ai

---

## Prerequisites

Before starting deployment, ensure:

- [ ] Minikube is installed and running (`minikube status`)
- [ ] kubectl is configured (`kubectl cluster-info`)
- [ ] Helm 3 is installed (`helm version`)
- [ ] Docker images exist from Phase IV.A:
  - `hackathon-backend:latest`
  - `hackathon-frontend:latest`
- [ ] Environment variables available (from `.env` files):
  - `DATABASE_URL`
  - `OPENAI_API_KEY`
  - `JWT_SECRET_KEY`
  - `BETTER_AUTH_SECRET`

---

## Deployment Steps

### Step 1: Verify Minikube Cluster

```bash
# Check Minikube status
minikube status

# Expected output:
# minikube
# type: Control Plane
# host: Running
# kubelet: Running
# apiserver: Running
# kubeconfig: Configured
```

If not running, start Minikube:

```bash
minikube start --cpus=4 --memory=4096
```

---

### Step 2: Create Namespace

```bash
kubectl create namespace todoai

# Verify
kubectl get namespace todoai
```

---

### Step 3: Load Docker Images into Minikube

```bash
# Load backend image
minikube image load hackathon-backend:latest

# Load frontend image
minikube image load hackathon-frontend:latest

# Verify images are loaded
minikube image list | grep hackathon
```

---

### Step 4: Create Kubernetes Secrets

**Backend Secrets** (replace values from `backend/.env`):

```bash
kubectl create secret generic backend-secrets -n todoai \
  --from-literal=DATABASE_URL='<your-neon-database-url>' \
  --from-literal=OPENAI_API_KEY='<your-openai-api-key>' \
  --from-literal=JWT_SECRET_KEY='<your-jwt-secret>'
```

**Frontend Secrets** (replace values from `frontend/.env`):

```bash
kubectl create secret generic frontend-secrets -n todoai \
  --from-literal=BETTER_AUTH_SECRET='<your-better-auth-secret>' \
  --from-literal=DATABASE_URL='<your-neon-database-url>'
```

**Verify secrets**:

```bash
kubectl get secrets -n todoai
```

---

### Step 5: Install Backend Helm Chart

```bash
# Navigate to repository root
cd /path/to/hackathon2_phase4

# Install backend chart
helm install todoai-backend ./helm/todoai-backend -n todoai

# Wait for deployment
kubectl rollout status deployment/backend -n todoai --timeout=120s
```

---

### Step 6: Install Frontend Helm Chart

```bash
# Install frontend chart
helm install todoai-frontend ./helm/todoai-frontend -n todoai

# Wait for deployment
kubectl rollout status deployment/frontend -n todoai --timeout=120s
```

---

### Step 7: Verify Deployment Status

```bash
# Check pods
kubectl get pods -n todoai

# Expected output:
# NAME                        READY   STATUS    RESTARTS   AGE
# backend-xxxxxxxxxx-xxxxx    1/1     Running   0          1m
# frontend-xxxxxxxxxx-xxxxx   1/1     Running   0          1m

# Check services
kubectl get svc -n todoai

# Expected output:
# NAME           TYPE        CLUSTER-IP       EXTERNAL-IP   PORT(S)          AGE
# backend-svc    ClusterIP   10.96.xxx.xxx    <none>        8001/TCP         1m
# frontend-svc   NodePort    10.96.xxx.xxx    <none>        3000:30080/TCP   1m
```

---

### Step 8: Access the Application

```bash
# Open frontend in browser
minikube service frontend-svc -n todoai

# Or get the URL
minikube service frontend-svc -n todoai --url
# Returns: http://<minikube-ip>:30080
```

---

## Validation Checklist

| Check | Command | Expected |
|-------|---------|----------|
| Namespace exists | `kubectl get ns todoai` | Found |
| Backend pods running | `kubectl get pods -n todoai -l app=backend` | 1/1 Running |
| Frontend pods running | `kubectl get pods -n todoai -l app=frontend` | 1/1 Running |
| Backend service | `kubectl get svc backend-svc -n todoai` | ClusterIP |
| Frontend service | `kubectl get svc frontend-svc -n todoai` | NodePort |
| Backend health | `kubectl exec -n todoai deploy/backend -- curl -s localhost:8001/docs` | HTTP 200 |
| Frontend health | `kubectl exec -n todoai deploy/frontend -- curl -s localhost:3000` | HTTP 200 |
| Inter-service | `kubectl exec -n todoai deploy/frontend -- curl -s backend-svc:8001/docs` | HTTP 200 |

---

## Troubleshooting

### Pods stuck in ImagePullBackOff

Images not loaded into Minikube:

```bash
minikube image load hackathon-backend:latest
minikube image load hackathon-frontend:latest
```

Ensure `imagePullPolicy: IfNotPresent` in values.yaml.

### Pods stuck in CrashLoopBackOff

Check logs:

```bash
kubectl logs -n todoai deploy/backend
kubectl logs -n todoai deploy/frontend
```

Common causes:
- Missing secrets
- Invalid DATABASE_URL
- Missing OPENAI_API_KEY

### Service not accessible

Check NodePort:

```bash
kubectl get svc frontend-svc -n todoai
minikube service frontend-svc -n todoai --url
```

### Backend not reachable from frontend

Verify DNS resolution:

```bash
kubectl exec -n todoai deploy/frontend -- nslookup backend-svc
```

---

## Cleanup

To remove the deployment:

```bash
# Uninstall Helm releases
helm uninstall todoai-frontend -n todoai
helm uninstall todoai-backend -n todoai

# Delete secrets
kubectl delete secret backend-secrets frontend-secrets -n todoai

# Delete namespace (removes everything)
kubectl delete namespace todoai
```

---

## Next Steps

After successful deployment:

1. Run `k8s-ops-optimizer` for health analysis
2. Test end-to-end user flow
3. Document any issues encountered
4. Proceed to Phase IV.C (Ops & Scaling) if all success criteria pass

---

*Quickstart generated by /sp.plan command on 2026-02-05*
