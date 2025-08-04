# AutoGen Multi-Agent Healthcare System


A healthcare system using AutoGen multi-agent framework with Azure AKS deployment.

## 🏗️ **System Architecture**

```mermaid
graph TB
    subgraph "GitHub"
        A[Source Code] --> B[GitHub Actions CI/CD]
    end
    
    subgraph "Azure Cloud"
        B --> C[Azure Container Registry]
        C --> D[Azure Kubernetes Service]
        
        subgraph "AKS Cluster"
            D --> E[NGINX Ingress]
            E --> F[Load Balancer]
            F --> G[AutoGen API Pods]
            G --> H[ConfigMaps & Secrets]
        end
        
        subgraph "Monitoring"
            I[Azure Monitor]
            J[Application Insights]
        end
        
        D --> I
        D --> J
    end
    
    subgraph "External Services"
        K[OpenAI API]
        L[Let's Encrypt SSL]
    end
    
    G --> K
    E --> L
```

## 🚀 **Features**

### Multi-Agent System
- **Clinical Data Extractor**: Analyzes patient records and extracts clinical information
- **Discharge Summary Generator**: Creates comprehensive medical discharge summaries
- **User Proxy Agent**: Orchestrates communication between agents

### DevOps & Infrastructure
- **Azure Kubernetes Service (AKS)** deployment
- **Azure Container Registry (ACR)** for container storage
- **GitHub Actions CI/CD** pipeline
- **Horizontal Pod Autoscaling** (HPA)
- **SSL termination** with Let's Encrypt
- **NGINX Ingress Controller**
- **Performance testing** with Locust

### Production Ready
- Health checks and readiness probes
- Resource limits and requests
- Security contexts and non-root containers
- Configuration management with ConfigMaps/Secrets
- Monitoring and logging

## 📋 **Prerequisites**

- Azure subscription
- Azure CLI installed
- kubectl installed
- Docker installed
- GitHub repository with Actions enabled
- OpenAI API key

## 🛠️ **Quick Start**

### 1. Local Development

```bash
# Clone the repository
git clone <your-repo-url>
cd autogen-multiagent-api

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export OPENAI_API_KEY="your-openai-api-key"

# Run locally
uvicorn main:app --reload

# Test the API
curl http://localhost:8000/
python test_api.py
```

### 2. Docker Development

```bash
# Build and run with Docker Compose
docker-compose up --build

# Test the containerized API
curl http://localhost:8000/
```

### 3. Azure Deployment

```bash
# Run the Azure setup script
chmod +x scripts/azure-setup.sh
./scripts/azure-setup.sh

# This will create:
# - Resource Group
# - Azure Container Registry
# - AKS Cluster
# - Service Principal for GitHub Actions
```

## 🔧 **Configuration**

### GitHub Secrets

Add these secrets to your GitHub repository:

```
AZURE_CREDENTIALS          # Service principal JSON
REGISTRY_USERNAME           # ACR username
REGISTRY_PASSWORD           # ACR password
AZURE_CONTAINER_REGISTRY    # ACR server URL
OPENAI_API_KEY             # OpenAI API key
```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key for agent communication | Required |
| `ENVIRONMENT` | Deployment environment | `production` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `MAX_WORKERS` | FastAPI worker count | `4` |

## 🧪 **Testing**

### Unit Tests
```bash
python -m pytest test_api.py -v
```

### Performance Tests
```bash
# Install Locust
pip install locust

# Run load tests
locust -f tests/locustfile.py --headless -u 10 -r 2 -t 60s --host=http://localhost:8000
```

### API Testing
```bash
# Health check
curl http://localhost:8000/

# Execute workflow
curl -X POST http://localhost:8000/workflow/execute \
  -H "Content-Type: application/json" \
  -d '{"patient_id": "patient_123"}'

# Check status
curl http://localhost:8000/workflow/status/{session_id}

# List sessions
curl http://localhost:8000/workflow/sessions
```

## 📊 **API Endpoints**

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `POST` | `/workflow/execute` | Execute multi-agent workflow |
| `GET` | `/workflow/status/{session_id}` | Get workflow status |
| `GET` | `/workflow/sessions` | List all sessions |
| `GET` | `/docs` | Swagger documentation |

## 🏗️ **Infrastructure as Code**

### Kubernetes Manifests
- `k8s/namespace.yaml` - Namespace configuration
- `k8s/configmap.yaml` - Application configuration
- `k8s/secrets.yaml` - Sensitive configuration
- `k8s/deployment.yaml` - Application deployment
- `k8s/service.yaml` - Service definitions
- `k8s/ingress.yaml` - Ingress configuration
- `k8s/hpa.yaml` - Horizontal Pod Autoscaler

### CI/CD Pipeline
- `.github/workflows/azure-deploy.yml` - Complete CI/CD pipeline
- `scripts/azure-setup.sh` - Infrastructure setup script

## 📈 **Monitoring & Scaling**

### Auto-scaling Configuration
- **Min replicas**: 3
- **Max replicas**: 10
- **CPU target**: 70%
- **Memory target**: 80%

### Health Checks
- **Liveness probe**: HTTP GET `/` every 10s
- **Readiness probe**: HTTP GET `/` every 5s

### Resource Allocation
- **Requests**: 250m CPU, 512Mi memory
- **Limits**: 500m CPU, 1Gi memory

## 🔒 **Security**

- Non-root container execution
- Read-only root filesystem capability
- Security contexts enforced
- Secrets management with Kubernetes Secrets
- SSL termination with Let's Encrypt
- RBAC permissions

## 🏢 **Interview Talking Points**

### Multi-Agent Orchestration
- Demonstrate understanding of agent communication patterns
- Explain AutoGen's conversation flow
- Show knowledge of LLM integration patterns

### DevOps Expertise
- **CI/CD Pipeline**: GitHub Actions with Azure integration
- **Containerization**: Docker best practices and multi-stage builds
- **Kubernetes**: Deployments, Services, Ingress, ConfigMaps, Secrets
- **Infrastructure as Code**: Automated Azure resource provisioning
- **Monitoring**: Health checks, metrics, and observability

### Scalability & Production Readiness
- **Horizontal Pod Autoscaling**: CPU and memory-based scaling
- **Load Testing**: Locust-based performance validation
- **Security**: Container hardening and secrets management
- **High Availability**: Multi-replica deployments with rolling updates

### Cloud Native Best Practices
- **12-Factor App** compliance
- **Health checks** and graceful shutdowns
- **Configuration management** via environment variables
- **Observability** with structured logging

## 📚 **Next Steps**

1. **Add monitoring dashboard** with Grafana/Prometheus
2. **Implement distributed tracing** with Azure Application Insights
3. **Add database persistence** for workflow state
4. **Implement caching layer** with Redis
5. **Add authentication/authorization** with Azure AD

## 🤝 **Contributing**

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request


