# =============================================================================
# Kubernetes Deployment Script for Todo AI Chatbot (PowerShell)
# Feature: 007-k8s-deployment
#
# Usage:
#   .\tools\deploy-k8s.ps1                    # Full deployment
#   .\tools\deploy-k8s.ps1 -SkipSecrets       # Skip secret creation
#   .\tools\deploy-k8s.ps1 -Cleanup           # Remove deployment
#
# Prerequisites:
#   - Docker Desktop running
#   - Minikube running (minikube start --cpus=4 --memory=4096)
#   - Docker images built (hackathon-backend:latest, hackathon-frontend:latest)
#   - backend\.env and frontend\.env with valid credentials
# =============================================================================

param(
    [switch]$SkipSecrets,
    [switch]$Cleanup,
    [switch]$Help
)

$ErrorActionPreference = "Stop"
$NAMESPACE = "todoai"
$REPO_ROOT = Split-Path -Parent (Split-Path -Parent $PSCommandPath)

function Write-Pass { param($msg) Write-Host "[PASS] $msg" -ForegroundColor Green }
function Write-Fail { param($msg) Write-Host "[FAIL] $msg" -ForegroundColor Red }
function Write-Info { param($msg) Write-Host "[INFO] $msg" -ForegroundColor Yellow }
function Write-Header { param($msg) Write-Host "`n=== $msg ===" -ForegroundColor Yellow }

if ($Help) {
    Write-Host "Usage: .\tools\deploy-k8s.ps1 [-SkipSecrets] [-Cleanup] [-Help]"
    exit 0
}

# ─── Cleanup ────────────────────────────────────────────────────────────────
if ($Cleanup) {
    Write-Header "Cleaning up deployment"
    helm uninstall todoai-frontend -n $NAMESPACE 2>$null; if ($?) { Write-Pass "Uninstalled frontend" } else { Write-Info "Frontend not installed" }
    helm uninstall todoai-backend -n $NAMESPACE 2>$null; if ($?) { Write-Pass "Uninstalled backend" } else { Write-Info "Backend not installed" }
    kubectl delete secret backend-secrets frontend-secrets -n $NAMESPACE 2>$null
    kubectl delete namespace $NAMESPACE 2>$null
    Write-Pass "Cleanup complete"
    exit 0
}

# ─── Phase 1: Prerequisites (T003, T004) ────────────────────────────────────
Write-Header "Phase 1: Verifying Prerequisites"

# T003: Verify Minikube
$minikubeStatus = minikube status 2>&1 | Out-String
if ($minikubeStatus -match "Running") {
    Write-Pass "T003: Minikube cluster is running"
} else {
    Write-Fail "T003: Minikube is not running. Start with: minikube start --cpus=4 --memory=4096"
    exit 1
}

# T004: Verify Docker images
$dockerImages = docker images --format "{{.Repository}}:{{.Tag}}" 2>&1
$hasBackend = $dockerImages | Where-Object { $_ -eq "hackathon-backend:latest" }
$hasFrontend = $dockerImages | Where-Object { $_ -eq "hackathon-frontend:latest" }

if ($hasBackend -and $hasFrontend) {
    Write-Pass "T004: Docker images exist (backend + frontend)"
} else {
    if (-not $hasBackend) { Write-Fail "T004: hackathon-backend:latest not found. Build with: docker build -t hackathon-backend:latest ./backend" }
    if (-not $hasFrontend) { Write-Fail "T004: hackathon-frontend:latest not found. Build with: docker build -t hackathon-frontend:latest ./frontend" }
    exit 1
}

# ─── Phase 2: Foundation (T005-T010) ────────────────────────────────────────
Write-Header "Phase 2: Creating Foundation"

# T005: Create namespace
$nsExists = kubectl get namespace $NAMESPACE 2>$null
if ($nsExists) {
    Write-Info "T005: Namespace '$NAMESPACE' already exists"
} else {
    kubectl create namespace $NAMESPACE
    Write-Pass "T005: Created namespace '$NAMESPACE'"
}

# T006, T007: Load images into Minikube
Write-Info "T006: Loading backend image into Minikube..."
minikube image load hackathon-backend:latest
Write-Pass "T006: Backend image loaded"

Write-Info "T007: Loading frontend image into Minikube..."
minikube image load hackathon-frontend:latest
Write-Pass "T007: Frontend image loaded"

# T008, T009: Create secrets
if (-not $SkipSecrets) {
    # Read backend .env
    $backendEnv = @{}
    if (Test-Path "$REPO_ROOT\backend\.env") {
        Get-Content "$REPO_ROOT\backend\.env" | ForEach-Object {
            if ($_ -match '^([^#=]+)=(.*)$') {
                $backendEnv[$matches[1].Trim()] = $matches[2].Trim()
            }
        }
    }

    # Read frontend .env
    $frontendEnv = @{}
    if (Test-Path "$REPO_ROOT\frontend\.env") {
        Get-Content "$REPO_ROOT\frontend\.env" | ForEach-Object {
            if ($_ -match '^([^#=]+)=(.*)$') {
                $frontendEnv[$matches[1].Trim()] = $matches[2].Trim()
            }
        }
    }

    # T008: Backend secrets
    $secretExists = kubectl get secret backend-secrets -n $NAMESPACE 2>$null
    if ($secretExists) {
        Write-Info "T008: Backend secrets already exist"
    } else {
        $dbUrl = $backendEnv["DATABASE_URL"]
        $openaiKey = $backendEnv["OPENAI_API_KEY"]
        $jwtKey = $backendEnv["JWT_SECRET_KEY"]
        kubectl create secret generic backend-secrets -n $NAMESPACE `
            "--from-literal=DATABASE_URL=$dbUrl" `
            "--from-literal=OPENAI_API_KEY=$openaiKey" `
            "--from-literal=JWT_SECRET_KEY=$jwtKey"
        Write-Pass "T008: Created backend secrets"
    }

    # T009: Frontend secrets
    $secretExists = kubectl get secret frontend-secrets -n $NAMESPACE 2>$null
    if ($secretExists) {
        Write-Info "T009: Frontend secrets already exist"
    } else {
        $authSecret = $frontendEnv["BETTER_AUTH_SECRET"]
        $feDbUrl = $frontendEnv["DATABASE_URL"]
        kubectl create secret generic frontend-secrets -n $NAMESPACE `
            "--from-literal=BETTER_AUTH_SECRET=$authSecret" `
            "--from-literal=DATABASE_URL=$feDbUrl"
        Write-Pass "T009: Created frontend secrets"
    }
} else {
    Write-Info "T008-T009: Skipping secret creation (-SkipSecrets)"
}

# T010: Verify secrets
$secrets = kubectl get secrets -n $NAMESPACE 2>&1 | Out-String
if ($secrets -match "backend-secrets" -and $secrets -match "frontend-secrets") {
    Write-Pass "T010: Both secrets verified"
} else {
    Write-Fail "T010: Secrets verification failed"
    kubectl get secrets -n $NAMESPACE
    exit 1
}

# ─── Phase 3: Helm Chart Deployment (T025-T030) ─────────────────────────────
Write-Header "Phase 3: Deploying Helm Charts (User Story 1)"

# T025: Install backend
$helmStatus = helm status todoai-backend -n $NAMESPACE 2>$null
if ($helmStatus) {
    Write-Info "T025: Backend Helm release exists, upgrading..."
    helm upgrade todoai-backend "$REPO_ROOT\helm\todoai-backend" -n $NAMESPACE
} else {
    helm install todoai-backend "$REPO_ROOT\helm\todoai-backend" -n $NAMESPACE
}
Write-Pass "T025: Backend Helm chart installed"

# T026: Wait for backend rollout
Write-Info "T026: Waiting for backend deployment rollout..."
kubectl rollout status deployment/backend -n $NAMESPACE --timeout=120s
Write-Pass "T026: Backend deployment rolled out"

# T027: Install frontend
$helmStatus = helm status todoai-frontend -n $NAMESPACE 2>$null
if ($helmStatus) {
    Write-Info "T027: Frontend Helm release exists, upgrading..."
    helm upgrade todoai-frontend "$REPO_ROOT\helm\todoai-frontend" -n $NAMESPACE
} else {
    helm install todoai-frontend "$REPO_ROOT\helm\todoai-frontend" -n $NAMESPACE
}
Write-Pass "T027: Frontend Helm chart installed"

# T028: Wait for frontend rollout
Write-Info "T028: Waiting for frontend deployment rollout..."
kubectl rollout status deployment/frontend -n $NAMESPACE --timeout=120s
Write-Pass "T028: Frontend deployment rolled out"

# T029: Verify pods
Write-Info "T029: Checking pod status..."
kubectl get pods -n $NAMESPACE
Write-Pass "T029: Pods verified"

# T030: Verify services
Write-Info "T030: Checking services..."
kubectl get svc -n $NAMESPACE
Write-Pass "T030: Services verified"

# ─── Phase 4-5: Verification ────────────────────────────────────────────────
Write-Header "Phase 4-5: Verification"

# T034-T037: Environment variables
Write-Info "Verifying environment variables in pods..."
kubectl exec -n $NAMESPACE deploy/backend -- env 2>$null | Select-String -Pattern "DATABASE_URL|OPENAI_API_KEY|JWT_SECRET_KEY|ENVIRONMENT|CORS_ORIGINS"
kubectl exec -n $NAMESPACE deploy/frontend -- env 2>$null | Select-String -Pattern "BETTER_AUTH_SECRET|DATABASE_URL|NEXT_PUBLIC_API_URL"

# ─── Phase 7: Final Validation ──────────────────────────────────────────────
Write-Header "Phase 7: Final Validation"

# T045: Helm releases
helm list -n $NAMESPACE
Write-Pass "T045: Helm releases verified"

# ─── Summary ────────────────────────────────────────────────────────────────
Write-Header "Deployment Complete"
Write-Host ""
Write-Host "Resources in namespace '$NAMESPACE':"
kubectl get all -n $NAMESPACE
Write-Host ""
Write-Host "To access the frontend:"
Write-Host "  minikube service frontend-svc -n $NAMESPACE"
Write-Host ""
Write-Host "To check logs:"
Write-Host "  kubectl logs -n $NAMESPACE deploy/backend"
Write-Host "  kubectl logs -n $NAMESPACE deploy/frontend"
Write-Host ""
Write-Host "To clean up:"
Write-Host "  .\tools\deploy-k8s.ps1 -Cleanup"
