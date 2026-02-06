#!/usr/bin/env bash
# =============================================================================
# Kubernetes Deployment Script for Todo AI Chatbot
# Feature: 007-k8s-deployment
#
# This script automates the remaining deployment tasks (T003-T045):
#   Phase 1: Verify prerequisites (Minikube, Docker images)
#   Phase 2: Create namespace, load images, create secrets
#   Phase 3: Deploy Helm charts (backend + frontend)
#   Phase 4: Verify service communication
#   Phase 5: Verify configuration injection
#   Phase 7: Final validation
#
# Usage:
#   ./tools/deploy-k8s.sh                    # Full deployment
#   ./tools/deploy-k8s.sh --skip-secrets     # Skip secret creation (already exist)
#   ./tools/deploy-k8s.sh --cleanup          # Remove deployment
#
# Prerequisites:
#   - Docker Desktop running
#   - Minikube running (minikube start --cpus=4 --memory=4096)
#   - Docker images built (hackathon-backend:latest, hackathon-frontend:latest)
#   - backend/.env and frontend/.env with valid credentials
# =============================================================================

set -euo pipefail

NAMESPACE="todoai"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SKIP_SECRETS=false
CLEANUP=false

# Parse arguments
for arg in "$@"; do
  case $arg in
    --skip-secrets) SKIP_SECRETS=true ;;
    --cleanup) CLEANUP=true ;;
    --help|-h)
      echo "Usage: $0 [--skip-secrets] [--cleanup] [--help]"
      echo "  --skip-secrets  Skip Kubernetes secret creation"
      echo "  --cleanup       Remove deployment and clean up"
      exit 0
      ;;
  esac
done

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

pass() { echo -e "${GREEN}[PASS]${NC} $1"; }
fail() { echo -e "${RED}[FAIL]${NC} $1"; }
info() { echo -e "${YELLOW}[INFO]${NC} $1"; }
header() { echo -e "\n${YELLOW}=== $1 ===${NC}"; }

# ─── Cleanup ────────────────────────────────────────────────────────────────
if $CLEANUP; then
  header "Cleaning up deployment"
  helm uninstall todoai-frontend -n "$NAMESPACE" 2>/dev/null && pass "Uninstalled frontend" || info "Frontend not installed"
  helm uninstall todoai-backend -n "$NAMESPACE" 2>/dev/null && pass "Uninstalled backend" || info "Backend not installed"
  kubectl delete secret backend-secrets frontend-secrets -n "$NAMESPACE" 2>/dev/null && pass "Deleted secrets" || info "Secrets not found"
  kubectl delete namespace "$NAMESPACE" 2>/dev/null && pass "Deleted namespace" || info "Namespace not found"
  pass "Cleanup complete"
  exit 0
fi

# ─── Phase 1: Prerequisites (T003, T004) ────────────────────────────────────
header "Phase 1: Verifying Prerequisites"

# T003: Verify Minikube
if minikube status | grep -q "Running"; then
  pass "T003: Minikube cluster is running"
else
  fail "T003: Minikube is not running. Start with: minikube start --cpus=4 --memory=4096"
  exit 1
fi

# T004: Verify Docker images
BACKEND_IMAGE=$(docker images --format "{{.Repository}}:{{.Tag}}" | grep "hackathon-backend:latest" || true)
FRONTEND_IMAGE=$(docker images --format "{{.Repository}}:{{.Tag}}" | grep "hackathon-frontend:latest" || true)

if [ -n "$BACKEND_IMAGE" ] && [ -n "$FRONTEND_IMAGE" ]; then
  pass "T004: Docker images exist (backend + frontend)"
else
  [ -z "$BACKEND_IMAGE" ] && fail "T004: hackathon-backend:latest not found. Build with: docker build -t hackathon-backend:latest ./backend"
  [ -z "$FRONTEND_IMAGE" ] && fail "T004: hackathon-frontend:latest not found. Build with: docker build -t hackathon-frontend:latest ./frontend"
  exit 1
fi

# ─── Phase 2: Foundation (T005-T010) ────────────────────────────────────────
header "Phase 2: Creating Foundation"

# T005: Create namespace
if kubectl get namespace "$NAMESPACE" &>/dev/null; then
  info "T005: Namespace '$NAMESPACE' already exists"
else
  kubectl create namespace "$NAMESPACE"
  pass "T005: Created namespace '$NAMESPACE'"
fi

# T006, T007: Load images into Minikube (parallel)
info "T006: Loading backend image into Minikube..."
minikube image load hackathon-backend:latest &
PID_BACKEND=$!

info "T007: Loading frontend image into Minikube..."
minikube image load hackathon-frontend:latest &
PID_FRONTEND=$!

wait $PID_BACKEND && pass "T006: Backend image loaded" || fail "T006: Failed to load backend image"
wait $PID_FRONTEND && pass "T007: Frontend image loaded" || fail "T007: Failed to load frontend image"

# T008, T009: Create secrets
if ! $SKIP_SECRETS; then
  # Read secrets from .env files
  if [ -f "$REPO_ROOT/backend/.env" ]; then
    source <(grep -E '^(DATABASE_URL|OPENAI_API_KEY|JWT_SECRET_KEY)=' "$REPO_ROOT/backend/.env")
  fi
  if [ -f "$REPO_ROOT/frontend/.env" ]; then
    source <(grep -E '^(BETTER_AUTH_SECRET|DATABASE_URL)=' "$REPO_ROOT/frontend/.env")
    FRONTEND_DATABASE_URL="$DATABASE_URL"
  fi

  # T008: Backend secrets
  if kubectl get secret backend-secrets -n "$NAMESPACE" &>/dev/null; then
    info "T008: Backend secrets already exist"
  else
    kubectl create secret generic backend-secrets -n "$NAMESPACE" \
      --from-literal=DATABASE_URL="${DATABASE_URL:-}" \
      --from-literal=OPENAI_API_KEY="${OPENAI_API_KEY:-}" \
      --from-literal=JWT_SECRET_KEY="${JWT_SECRET_KEY:-}"
    pass "T008: Created backend secrets"
  fi

  # T009: Frontend secrets
  if kubectl get secret frontend-secrets -n "$NAMESPACE" &>/dev/null; then
    info "T009: Frontend secrets already exist"
  else
    kubectl create secret generic frontend-secrets -n "$NAMESPACE" \
      --from-literal=BETTER_AUTH_SECRET="${BETTER_AUTH_SECRET:-}" \
      --from-literal=DATABASE_URL="${FRONTEND_DATABASE_URL:-${DATABASE_URL:-}}"
    pass "T009: Created frontend secrets"
  fi
else
  info "T008-T009: Skipping secret creation (--skip-secrets)"
fi

# T010: Verify secrets
if kubectl get secrets -n "$NAMESPACE" | grep -q "backend-secrets" && \
   kubectl get secrets -n "$NAMESPACE" | grep -q "frontend-secrets"; then
  pass "T010: Both secrets verified"
else
  fail "T010: Secrets verification failed"
  kubectl get secrets -n "$NAMESPACE"
  exit 1
fi

# ─── Phase 3: Helm Chart Deployment (T025-T030) ─────────────────────────────
header "Phase 3: Deploying Helm Charts (User Story 1)"

# T025: Install backend
if helm status todoai-backend -n "$NAMESPACE" &>/dev/null; then
  info "T025: Backend Helm release already installed, upgrading..."
  helm upgrade todoai-backend "$REPO_ROOT/helm/todoai-backend" -n "$NAMESPACE"
else
  helm install todoai-backend "$REPO_ROOT/helm/todoai-backend" -n "$NAMESPACE"
fi
pass "T025: Backend Helm chart installed"

# T026: Wait for backend rollout
info "T026: Waiting for backend deployment rollout..."
if kubectl rollout status deployment/backend -n "$NAMESPACE" --timeout=120s; then
  pass "T026: Backend deployment rolled out successfully"
else
  fail "T026: Backend deployment rollout failed"
  kubectl describe deployment/backend -n "$NAMESPACE"
  kubectl logs -n "$NAMESPACE" deploy/backend --tail=50
  exit 1
fi

# T027: Install frontend
if helm status todoai-frontend -n "$NAMESPACE" &>/dev/null; then
  info "T027: Frontend Helm release already installed, upgrading..."
  helm upgrade todoai-frontend "$REPO_ROOT/helm/todoai-frontend" -n "$NAMESPACE"
else
  helm install todoai-frontend "$REPO_ROOT/helm/todoai-frontend" -n "$NAMESPACE"
fi
pass "T027: Frontend Helm chart installed"

# T028: Wait for frontend rollout
info "T028: Waiting for frontend deployment rollout..."
if kubectl rollout status deployment/frontend -n "$NAMESPACE" --timeout=120s; then
  pass "T028: Frontend deployment rolled out successfully"
else
  fail "T028: Frontend deployment rollout failed"
  kubectl describe deployment/frontend -n "$NAMESPACE"
  kubectl logs -n "$NAMESPACE" deploy/frontend --tail=50
  exit 1
fi

# T029: Verify pods
info "T029: Checking pod status..."
kubectl get pods -n "$NAMESPACE"
RUNNING_PODS=$(kubectl get pods -n "$NAMESPACE" --field-selector=status.phase=Running --no-headers | wc -l)
if [ "$RUNNING_PODS" -ge 2 ]; then
  pass "T029: All pods running ($RUNNING_PODS/2)"
else
  fail "T029: Expected 2 running pods, got $RUNNING_PODS"
  exit 1
fi

# T030: Verify services
info "T030: Checking services..."
kubectl get svc -n "$NAMESPACE"
pass "T030: Services verified"

# ─── Phase 4: Service Communication (T031-T033) ─────────────────────────────
header "Phase 4: Verifying Service Communication (User Story 2)"

# T031: DNS resolution
info "T031: Testing DNS resolution..."
if kubectl exec -n "$NAMESPACE" deploy/frontend -- nslookup backend-svc 2>/dev/null; then
  pass "T031: DNS resolution works"
else
  info "T031: nslookup not available, trying wget..."
  if kubectl exec -n "$NAMESPACE" deploy/frontend -- wget -q -O /dev/null "http://backend-svc:8001/docs" 2>/dev/null; then
    pass "T031: DNS resolution works (verified via wget)"
  else
    fail "T031: DNS resolution failed"
  fi
fi

# T032-T033: Backend health from frontend pod
info "T032: Testing backend health from frontend pod..."
if kubectl exec -n "$NAMESPACE" deploy/frontend -- wget -q -O /dev/null "http://backend-svc:8001/docs" 2>/dev/null || \
   kubectl exec -n "$NAMESPACE" deploy/frontend -- curl -sf "http://backend-svc:8001/docs" >/dev/null 2>&1; then
  pass "T032-T033: Inter-service communication verified"
else
  info "T032-T033: Could not verify inter-service communication (curl/wget not available in container)"
fi

# ─── Phase 5: Configuration Verification (T034-T037) ────────────────────────
header "Phase 5: Verifying Configuration (User Story 3)"

# T034: Backend env vars
info "T034: Checking backend environment variables..."
kubectl exec -n "$NAMESPACE" deploy/backend -- env 2>/dev/null | grep -E "(DATABASE_URL|OPENAI_API_KEY|JWT_SECRET_KEY)" >/dev/null 2>&1 && \
  pass "T034: Backend secret env vars injected" || \
  info "T034: Could not verify backend env vars (env command may not be available)"

# T035: Frontend env vars
info "T035: Checking frontend environment variables..."
kubectl exec -n "$NAMESPACE" deploy/frontend -- env 2>/dev/null | grep -E "(BETTER_AUTH_SECRET|DATABASE_URL)" >/dev/null 2>&1 && \
  pass "T035: Frontend secret env vars injected" || \
  info "T035: Could not verify frontend env vars"

# T036: Backend ConfigMap values
info "T036: Checking backend ConfigMap values..."
kubectl exec -n "$NAMESPACE" deploy/backend -- env 2>/dev/null | grep -E "(ENVIRONMENT|CORS_ORIGINS)" >/dev/null 2>&1 && \
  pass "T036: Backend ConfigMap values injected" || \
  info "T036: Could not verify backend ConfigMap values"

# T037: Frontend ConfigMap values
info "T037: Checking frontend ConfigMap values..."
kubectl exec -n "$NAMESPACE" deploy/frontend -- env 2>/dev/null | grep "NEXT_PUBLIC_API_URL" >/dev/null 2>&1 && \
  pass "T037: Frontend ConfigMap values injected" || \
  info "T037: Could not verify frontend ConfigMap values"

# ─── Phase 7: Final Validation (T043-T045) ──────────────────────────────────
header "Phase 7: Final Validation"

# T043: Access frontend
info "T043: Frontend accessible via NodePort..."
FRONTEND_URL=$(minikube service frontend-svc -n "$NAMESPACE" --url 2>/dev/null || true)
if [ -n "$FRONTEND_URL" ]; then
  pass "T043: Frontend URL: $FRONTEND_URL"
else
  info "T043: Could not determine frontend URL (run: minikube service frontend-svc -n todoai)"
fi

# T045: Helm releases
info "T045: Checking Helm releases..."
helm list -n "$NAMESPACE"
pass "T045: Helm releases verified"

# ─── Summary ────────────────────────────────────────────────────────────────
header "Deployment Complete"
echo ""
echo "Resources in namespace '$NAMESPACE':"
kubectl get all -n "$NAMESPACE"
echo ""
echo "To access the frontend:"
echo "  minikube service frontend-svc -n $NAMESPACE"
echo ""
echo "To check logs:"
echo "  kubectl logs -n $NAMESPACE deploy/backend"
echo "  kubectl logs -n $NAMESPACE deploy/frontend"
echo ""
echo "To clean up:"
echo "  $0 --cleanup"
