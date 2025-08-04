#!/bin/bash

# Azure Multi-Agent System Infrastructure Setup
# This script sets up the complete Azure infrastructure for the interview demo

set -e  # Exit on any error

# Configuration
RESOURCE_GROUP="rg-autogen-multiagent"
LOCATION="East US"
ACR_NAME="acrmultiagent$(date +%s)"  # Unique name with timestamp
AKS_CLUSTER_NAME="aks-autogen-cluster"
NODE_COUNT=3
VM_SIZE="Standard_D2s_v3"

echo " Setting up Azure infrastructure for Multi-Agent System..."

# 1. Create Resource Group
echo "📦 Creating resource group: $RESOURCE_GROUP"
az group create --name $RESOURCE_GROUP --location "$LOCATION"

# 2. Create Azure Container Registry
echo "🐳 Creating Azure Container Registry: $ACR_NAME"
az acr create \
  --resource-group $RESOURCE_GROUP \
  --name $ACR_NAME \
  --sku Basic \
  --admin-enabled true

# Get ACR credentials
ACR_SERVER=$(az acr show --name $ACR_NAME --resource-group $RESOURCE_GROUP --query "loginServer" --output tsv)
ACR_USERNAME=$(az acr credential show --name $ACR_NAME --resource-group $RESOURCE_GROUP --query "username" --output tsv)
ACR_PASSWORD=$(az acr credential show --name $ACR_NAME --resource-group $RESOURCE_GROUP --query "passwords[0].value" --output tsv)

echo "📝 ACR Details:"
echo "  Server: $ACR_SERVER"
echo "  Username: $ACR_USERNAME"
echo "  Password: [HIDDEN]"

# 3. Create AKS Cluster
echo "☸️  Creating AKS cluster: $AKS_CLUSTER_NAME"
az aks create \
  --resource-group $RESOURCE_GROUP \
  --name $AKS_CLUSTER_NAME \
  --node-count $NODE_COUNT \
  --node-vm-size $VM_SIZE \
  --generate-ssh-keys \
  --attach-acr $ACR_NAME \
  --enable-addons monitoring \
  --enable-managed-identity \
  --enable-cluster-autoscaler \
  --min-count 1 \
  --max-count 5

# 4. Get AKS credentials
echo "🔑 Getting AKS credentials..."
az aks get-credentials --resource-group $RESOURCE_GROUP --name $AKS_CLUSTER_NAME --overwrite-existing

# 5. Install NGINX Ingress Controller
echo "🌐 Installing NGINX Ingress Controller..."
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.8.2/deploy/static/provider/cloud/deploy.yaml

# 6. Install cert-manager for SSL certificates
echo "🔐 Installing cert-manager..."
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.13.2/cert-manager.yaml

# 7. Create ClusterIssuer for Let's Encrypt
echo "📜 Creating ClusterIssuer for SSL certificates..."
cat <<EOF | kubectl apply -f -
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt-prod
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    email: your-email@example.com  # Replace with your email
    privateKeySecretRef:
      name: letsencrypt-prod
    solvers:
    - http01:
        ingress:
          class: nginx
EOF

# 8. Create service principal for GitHub Actions
echo "🔐 Creating service principal for GitHub Actions..."
SP_NAME="sp-autogen-multiagent-github"
SUBSCRIPTION_ID=$(az account show --query id --output tsv)

SP_JSON=$(az ad sp create-for-rbac \
  --name $SP_NAME \
  --role contributor \
  --scopes /subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP \
  --sdk-auth)

echo "✅ Infrastructure setup complete!"
echo ""
echo "📋 GitHub Secrets to add:"
echo "AZURE_CREDENTIALS: $SP_JSON"
echo "REGISTRY_USERNAME: $ACR_USERNAME"
echo "REGISTRY_PASSWORD: $ACR_PASSWORD"
echo "AZURE_CONTAINER_REGISTRY: $ACR_SERVER"
echo ""
echo "🔧 Update these values in your GitHub repository secrets and workflow files:"
echo "  - AZURE_CONTAINER_REGISTRY: $ACR_SERVER"
echo "  - RESOURCE_GROUP: $RESOURCE_GROUP"
echo "  - CLUSTER_NAME: $AKS_CLUSTER_NAME"
echo ""
echo "🎯 Next steps:"
echo "1. Add the secrets to your GitHub repository"
echo "2. Update the workflow files with the correct values"
echo "3. Push your code to trigger the CI/CD pipeline"
echo "4. Monitor the deployment in Azure Portal" 