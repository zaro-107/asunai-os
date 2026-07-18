# Deployment Guide

This document provides guidance for deploying AsunAI OS to various environments.

## Deployment Overview

AsunAI OS supports multiple deployment strategies:

- **Cloud SaaS**: Multi-tenant deployment on cloud infrastructure (AWS, GCP, Azure)
- **Self-Hosted**: On-premise or private cloud deployment
- **Hybrid**: Mix of cloud and on-premise components

## Pre-Deployment Checklist

- [ ] All tests passing (`make test`)
- [ ] Code linting successful (`make lint`)
- [ ] Environment variables configured
- [ ] Database migrations prepared
- [ ] Docker images built and tested
- [ ] Security scan completed
- [ ] Performance testing done
- [ ] Backup and disaster recovery plan reviewed

## Environment Configuration

### Development Environment

Configuration file: `.env.local`

```
ENVIRONMENT=development
API_DEBUG=true
DATABASE_URL=postgresql://asunai:password@localhost:5432/asunai_dev
REDIS_URL=redis://localhost:6379
API_LOG_LEVEL=debug
```

### Staging Environment

Configuration file: `.env.staging`

```
ENVIRONMENT=staging
API_DEBUG=false
DATABASE_URL=postgresql://user:password@staging-rds.aws.com:5432/asunai
REDIS_URL=redis://staging-redis.aws.com:6379
API_LOG_LEVEL=info
KEYCLOAK_URL=https://auth-staging.asunai.com
OPENAI_API_KEY=sk-...
```

### Production Environment

Configuration file: `.env.production`

Sensitive variables use:
- Environment variable injection
- Secrets management (AWS Secrets Manager, HashiCorp Vault)
- Never commit production credentials

```
ENVIRONMENT=production
API_DEBUG=false
DATABASE_URL=postgresql://user:${DB_PASSWORD}@prod-rds.aws.com:5432/asunai
REDIS_URL=redis://prod-redis.aws.com:6379
API_LOG_LEVEL=warn
```

## Docker Deployment

### Building Docker Images

```bash
# Build API image
docker build -f Dockerfile.api -t asunai-api:latest .

# Build Web image
docker build -f Dockerfile.web -t asunai-web:latest .

# Build Worker image
docker build -f Dockerfile.worker -t asunai-worker:latest .

# Tag for registry
docker tag asunai-api:latest myregistry.azurecr.io/asunai-api:1.0.0
```

### Running with Docker Compose

Development:
```bash
docker-compose up -d
```

Production:
```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### Container Registry

Push images to your container registry:

```bash
docker login myregistry.azurecr.io
docker push myregistry.azurecr.io/asunai-api:1.0.0
docker push myregistry.azurecr.io/asunai-web:1.0.0
docker push myregistry.azurecr.io/asunai-worker:1.0.0
```

## Kubernetes Deployment

### Prerequisites

- Kubernetes cluster (EKS, AKS, GKE, or self-managed)
- kubectl configured
- Helm (recommended)

### Deployment Steps

1. **Create Namespace**
```bash
kubectl create namespace asunai-prod
```

2. **Create Secrets**
```bash
kubectl create secret generic asunai-secrets \
  --from-literal=db-password=xxxxx \
  --from-literal=redis-password=xxxxx \
  --from-literal=openai-api-key=sk-xxxxx \
  -n asunai-prod
```

3. **Deploy with Helm** (when helm charts are available)
```bash
helm repo add asunai https://charts.asunai.com
helm install asunai asunai/asunai \
  -f values-prod.yaml \
  -n asunai-prod
```

4. **Verify Deployment**
```bash
kubectl get pods -n asunai-prod
kubectl logs deployment/asunai-api -n asunai-prod
kubectl get svc -n asunai-prod
```

### Kubernetes Configuration Example

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: asunai-api
  namespace: asunai-prod
spec:
  replicas: 3
  selector:
    matchLabels:
      app: asunai-api
  template:
    metadata:
      labels:
        app: asunai-api
    spec:
      containers:
      - name: api
        image: myregistry.azurecr.io/asunai-api:1.0.0
        ports:
        - containerPort: 8000
        env:
        - name: ENVIRONMENT
          value: "production"
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: asunai-secrets
              key: database-url
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
```

## Database Deployment

### PostgreSQL Setup

**AWS RDS**:
```bash
# Create RDS instance
aws rds create-db-instance \
  --db-instance-identifier asunai-db \
  --db-instance-class db.t3.medium \
  --engine postgres \
  --engine-version 15.3 \
  --allocated-storage 100 \
  --storage-encrypted \
  --backup-retention-period 30
```

**Azure Database for PostgreSQL**:
```bash
# Create database
az postgres server create \
  --name asunai-db \
  --resource-group asunai \
  --location eastus \
  --sku B_Gen5_2 \
  --storage-size 51200 \
  --backup-retention 30
```

### Migrations

Run migrations before deployment:

```bash
# In deployment pipeline
alembic upgrade head

# Or via Docker
docker exec asunai-api alembic upgrade head
```

### Backup Strategy

```bash
# Daily automated backups (configure in RDS/Azure)
# Manual backup before major releases
aws rds create-db-snapshot \
  --db-instance-identifier asunai-db \
  --db-snapshot-identifier asunai-db-backup-2024-01-01

# Restore from backup
aws rds restore-db-instance-from-db-snapshot \
  --db-instance-identifier asunai-db-restored \
  --db-snapshot-identifier asunai-db-backup-2024-01-01
```

## Redis Deployment

### AWS ElastiCache

```bash
aws elasticache create-cache-cluster \
  --cache-cluster-id asunai-cache \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --engine-version 7.0 \
  --num-cache-nodes 1
```

### Azure Cache for Redis

```bash
az redis create \
  --resource-group asunai \
  --name asunai-cache \
  --location eastus \
  --sku basic \
  --vm-size c0
```

## CI/CD Pipeline

### GitHub Actions Setup

`.github/workflows/deploy-prod.yml`:

```yaml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Build and push Docker images
        run: |
          docker build -f Dockerfile.api -t $REGISTRY/asunai-api:${{ github.sha }} .
          docker push $REGISTRY/asunai-api:${{ github.sha }}
      
      - name: Deploy to Kubernetes
        run: |
          kubectl set image deployment/asunai-api \
            asunai-api=$REGISTRY/asunai-api:${{ github.sha }} \
            -n asunai-prod
      
      - name: Run migrations
        run: |
          kubectl exec -it deployment/asunai-api \
            -n asunai-prod -- alembic upgrade head
      
      - name: Health check
        run: |
          kubectl rollout status deployment/asunai-api -n asunai-prod
```

## Monitoring & Observability

### Application Monitoring

Set up monitoring with OpenTelemetry:

```python
# In main.py
from opentelemetry import trace, metrics
from opentelemetry.exporter.prometheus import PrometheusMetricReader
from opentelemetry.exporter.jaeger.thrift import JaegerExporter

# Configure exporters
jaeger_exporter = JaegerExporter(
    agent_host_name="jaeger.asunai.com",
    agent_port=6831,
)

# Attach to app
app.add_middleware(OpenTelemetryMiddleware)
```

### Logging

Configure centralized logging:

```python
# logging_config.py
LOGGING_CONFIG = {
    "version": 1,
    "formatters": {
        "json": {
            "()": "pythonjsonlogger.jsonlogger.JsonFormatter"
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "json"
        },
        "syslog": {
            "class": "logging.handlers.SysLogHandler",
            "address": ("logs.asunai.com", 514),
            "formatter": "json"
        }
    }
}
```

### Alerts

Set up alerts via Prometheus + AlertManager:

```yaml
# prometheus.yml
groups:
- name: asunai
  rules:
  - alert: HighErrorRate
    expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.05
    for: 5m
    annotations:
      summary: "High error rate detected"
  
  - alert: DatabaseDown
    expr: pg_up == 0
    for: 1m
    annotations:
      summary: "PostgreSQL is down"
```

## Security Hardening

### Network Security

- [ ] Firewall rules (allow only necessary ports)
- [ ] VPC/Security Group configuration
- [ ] Load balancer with WAF
- [ ] DDoS protection
- [ ] TLS/SSL certificates

### Access Control

- [ ] API rate limiting enabled
- [ ] CORS properly configured
- [ ] RBAC enforced
- [ ] Organization isolation verified
- [ ] API key rotation policy

### Data Security

- [ ] Database encryption enabled
- [ ] Backup encryption enabled
- [ ] Secrets management configured
- [ ] SSL/TLS for database connections
- [ ] Data retention policies enforced

### Compliance

- [ ] GDPR compliance measures
- [ ] Data residency requirements
- [ ] Audit logging enabled
- [ ] Regular security audits
- [ ] Penetration testing completed

## Scaling Considerations

### Horizontal Scaling

API instances scale automatically based on load:

```yaml
# HorizontalPodAutoscaler
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: asunai-api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: asunai-api
  minReplicas: 3
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

### Database Scaling

- Read replicas for read-heavy workloads
- Partitioning for large tables
- Connection pooling (pgBouncer)
- Query optimization

### Caching Strategy

- Redis for session/cache layer
- CDN for static assets
- Query result caching
- Computed value caching

## Rollback Plan

### Quick Rollback

```bash
# Kubernetes rollback
kubectl rollout undo deployment/asunai-api -n asunai-prod

# Or manual rollback
kubectl set image deployment/asunai-api \
  asunai-api=$REGISTRY/asunai-api:previous-version \
  -n asunai-prod
```

### Database Rollback

```bash
# Downgrade schema
alembic downgrade -1

# Or restore from backup
aws rds restore-db-instance-from-db-snapshot ...
```

## Performance Optimization

### API Performance

- Enable gzip compression
- Implement query pagination
- Add caching headers
- Optimize database queries
- Use connection pooling

### Frontend Performance

- Enable next.js caching
- Use CDN for static assets
- Implement code splitting
- Image optimization
- Service worker caching

### Database Performance

- Create appropriate indexes
- Monitor slow queries
- Optimize N+1 queries
- Use EXPLAIN ANALYZE
- Regular VACUUM and ANALYZE

## Disaster Recovery

### RTO/RPO Targets

- RTO (Recovery Time Objective): 1 hour
- RPO (Recovery Point Objective): 15 minutes

### Backup Strategy

- Automated daily backups
- Weekly full backups
- Monthly archive backups
- Test restore procedures monthly

### Recovery Procedures

1. Restore database from backup
2. Deploy application code
3. Run migrations
4. Verify all systems
5. Update DNS/routing
6. Monitor for issues

## Post-Deployment

### Verification Steps

```bash
# Check health
curl https://api.asunai.com/health

# Check logs
kubectl logs deployment/asunai-api -n asunai-prod

# Run smoke tests
./scripts/smoke-tests.sh

# Monitor metrics
# Open monitoring dashboard
```

### Monitoring Post-Deployment

- Error rate should be < 0.1%
- Response times < 500ms p95
- Database connections healthy
- Redis cache hit rate > 80%
- Zero unresolved alerts

## Support & Troubleshooting

For issues during deployment:
- Check deployment logs: `kubectl logs -n asunai-prod`
- Review error metrics in monitoring dashboard
- Check database connectivity
- Verify environment variables
- Review security group/firewall rules

---

**Last Updated**: Phase 1
**Version**: 1.0.0
