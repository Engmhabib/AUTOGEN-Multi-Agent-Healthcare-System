#  Azure Setup Guide for Interview Demo

## Prerequisites Installation

### 1. Install Azure CLI
```powershell
# Download from: https://aka.ms/installazurecliwindows
# Or use winget:
winget install -e --id Microsoft.AzureCLI

# Verify installation
az --version
```

### 2. Install kubectl
```powershell
# Install kubectl via Azure CLI
az aks install-cli

# Or download directly:
# https://kubernetes.io/docs/tasks/tools/install-kubectl-windows/
```

## Azure Infrastructure Setup

### Step 1: Login to Azure
```bash
# Login to your Azure account
az login

# Set your subscription (if you have multiple)
az account list --output table
az account set --subscription "Your-Subscription-Name"
```

### Step 2: Run the Setup Script
```bash
# Make script executable (if on Linux/Mac)
chmod +x scripts/azure-setup.sh

# Run the setup script
./scripts/azure-setup.sh

# On Windows, you can run it with Git Bash or WSL
# Or run the commands manually (see below)
```

### Step 3: Manual Setup Commands (Windows Alternative)

If the bash script doesn't work on Windows, run these commands manually:

```powershell
# Variables
$RESOURCE_GROUP = "rg-autogen-multiagent"
$LOCATION = "East US"
$ACR_NAME = "acrmultiagent$(Get-Date -Format 'yyyyMMddHHmm')"
$AKS_CLUSTER_NAME = "aks-autogen-cluster"

# 1. Create Resource Group
az group create --name $RESOURCE_GROUP --location $LOCATION

# 2. Create Azure Container Registry
az acr create `
  --resource-group $RESOURCE_GROUP `
  --name $ACR_NAME `
  --sku Basic `
  --admin-enabled true

# 3. Create AKS Cluster
az aks create `
  --resource-group $RESOURCE_GROUP `
  --name $AKS_CLUSTER_NAME `
  --node-count 3 `
  --node-vm-size Standard_D2s_v3 `
  --generate-ssh-keys `
  --attach-acr $ACR_NAME `
  --enable-addons monitoring `
  --enable-managed-identity `
  --enable-cluster-autoscaler `
  --min-count 1 `
  --max-count 5

# 4. Get AKS credentials
az aks get-credentials --resource-group $RESOURCE_GROUP --name $AKS_CLUSTER_NAME

# 5. Install NGINX Ingress Controller
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.8.2/deploy/static/provider/cloud/deploy.yaml
```

### Step 4: Get Credentials for GitHub Actions

```powershell
# Get ACR credentials
$ACR_SERVER = az acr show --name $ACR_NAME --resource-group $RESOURCE_GROUP --query "loginServer" --output tsv
$ACR_USERNAME = az acr credential show --name $ACR_NAME --resource-group $RESOURCE_GROUP --query "username" --output tsv
$ACR_PASSWORD = az acr credential show --name $ACR_NAME --resource-group $RESOURCE_GROUP --query "passwords[0].value" --output tsv

# Create service principal for GitHub Actions
$SUBSCRIPTION_ID = az account show --query id --output tsv
$SP_JSON = az ad sp create-for-rbac `
  --name "sp-autogen-multiagent-github" `
  --role contributor `
  --scopes "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP" `
  --sdk-auth

Write-Host "GitHub Secrets to add:"
Write-Host "AZURE_CREDENTIALS: $SP_JSON"
Write-Host "REGISTRY_USERNAME: $ACR_USERNAME"
Write-Host "REGISTRY_PASSWORD: $ACR_PASSWORD"
Write-Host "AZURE_CONTAINER_REGISTRY: $ACR_SERVER"
```

## GitHub Repository Setup

### Step 5: Add GitHub Secrets

Go to your GitHub repository → Settings → Secrets and variables → Actions

Add these secrets:
- `AZURE_CREDENTIALS`: The service principal JSON from step 4
- `REGISTRY_USERNAME`: ACR username
- `REGISTRY_PASSWORD`: ACR password
- `AZURE_CONTAINER_REGISTRY`: ACR server URL
- `OPENAI_API_KEY`: Your OpenAI API key

### Step 6: Update Workflow Variables

Edit `.github/workflows/azure-deploy.yml` and update these values:
```yaml
env:
  AZURE_CONTAINER_REGISTRY: your-acr-name.azurecr.io  # From step 4
  RESOURCE_GROUP: rg-autogen-multiagent
  CLUSTER_NAME: aks-autogen-cluster
```

## Deployment and Testing

### Step 7: Deploy Application

```bash
# Push to main branch to trigger CI/CD
git add .
git commit -m "Deploy to Azure AKS"
git push origin main

# Or deploy manually
kubectl apply -f k8s/
```

### Step 8: Verify Deployment

```bash
# Check cluster status
kubectl cluster-info

# Check application pods
kubectl get all -n autogen-system

# Get service external IP
kubectl get services -n autogen-system

# Check HPA status
kubectl get hpa -n autogen-system
```

### Step 9: Test the Application

```bash
# Get the external IP
$EXTERNAL_IP = kubectl get service autogen-multiagent-api-service -n autogen-system -o jsonpath='{.status.loadBalancer.ingress[0].ip}'

# Test the API
curl http://$EXTERNAL_IP/
curl -X POST http://$EXTERNAL_IP/workflow/execute -H "Content-Type: application/json" -d '{"patient_id": "patient_123"}'
```

## Cleanup (Optional)

```bash
# Delete the resource group (removes everything)
az group delete --name rg-autogen-multiagent --yes --no-wait
```

## Interview Demo Points

### What to Show:
1. **Azure Portal**: Resource group with AKS cluster and ACR
2. **Kubernetes Dashboard**: Pods, services, and scaling
3. **Live API**: Working endpoints with real responses
4. **CI/CD Pipeline**: GitHub Actions workflow execution
5. **Monitoring**: Azure Monitor and application insights

### Key Talking Points:
- "I chose AKS for managed Kubernetes with Azure ecosystem integration"
- "ACR provides secure, private container registry"
- "HPA enables intelligent scaling based on resource utilization"
- "GitHub Actions provides GitOps workflow with security scanning"
- "The entire infrastructure is defined as code for reproducibility"

---

**Time Estimate**: 30-45 minutes for complete setup
**Cost**: ~$5-10/day for demo environment (remember to clean up!)

**You're ready to demonstrate enterprise-level Azure/AKS expertise! ** 
