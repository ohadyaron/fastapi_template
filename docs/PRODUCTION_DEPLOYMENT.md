# Production Deployment Guide

This guide covers deploying the FastAPI application to production environments.

## Table of Contents

- [Pre-deployment Checklist](#pre-deployment-checklist)
- [Environment Configuration](#environment-configuration)
- [Docker Deployment](#docker-deployment)
- [Kubernetes Deployment](#kubernetes-deployment)
- [AWS Deployment](#aws-deployment)
- [Database Migrations](#database-migrations)
- [Monitoring & Observability](#monitoring--observability)
- [Security Hardening](#security-hardening)

## Pre-deployment Checklist

Before deploying to production, ensure:

- [ ] All environment variables are properly configured
- [ ] Database migrations are tested and ready
- [ ] Secret keys and API keys are generated and secured
- [ ] CORS origins are properly restricted
- [ ] SSL/TLS certificates are configured
- [ ] Health check endpoints are working
- [ ] Logging is configured for production
- [ ] Monitoring and alerting are set up
- [ ] Backup strategy is in place
- [ ] CI/CD pipeline is tested

## Environment Configuration

### Required Environment Variables

Create a `.env.production` file with the following variables:

```bash
# Application
PROJECT_NAME=Modular Async Backend
ENVIRONMENT=production
SECRET_KEY=<generate-strong-secret-key>
API_KEY=<your-api-key>

# Database
DB_HOST=your-db-host.rds.amazonaws.com
DB_PORT=5432
DB_USER=app_user
DB_PASSWORD=<strong-password>
DB_NAME=production_db

# AWS
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=<your-access-key>
AWS_SECRET_ACCESS_KEY=<your-secret-key>
TASK_COMPLETED_SNS_ARN=arn:aws:sns:us-east-1:123456789012:task-completed

# Security
CORS_ORIGINS=https://yourdomain.com,https://app.yourdomain.com
ALLOWED_HOSTS=yourdomain.com,app.yourdomain.com

# Redis (optional)
REDIS_URL=redis://your-redis-host:6379/0
```

### Generate Secrets

```bash
# Generate SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Generate API_KEY
python -c "import secrets; print(secrets.token_hex(32))"
```

## Docker Deployment

### Using Docker Compose

1. **Build the images:**
```bash
docker-compose build
```

2. **Start the services:**
```bash
docker-compose up -d
```

3. **View logs:**
```bash
docker-compose logs -f web
docker-compose logs -f celery_worker
```

4. **Stop services:**
```bash
docker-compose down
```

### Production Docker Compose

For production, use a separate `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  web:
    image: your-registry/fastapi-app:latest
    restart: always
    environment:
      - ENVIRONMENT=production
    env_file:
      - .env.production
    ports:
      - "8000:8000"
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '1.0'
          memory: 1G
        reservations:
          cpus: '0.5'
          memory: 512M

  celery_worker:
    image: your-registry/fastapi-celery:latest
    restart: always
    env_file:
      - .env.production
    deploy:
      replicas: 2
```

Run with:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

## Kubernetes Deployment

### 1. Create ConfigMap

```yaml
# k8s/configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: fastapi-config
data:
  PROJECT_NAME: "Modular Async Backend"
  ENVIRONMENT: "production"
  DB_HOST: "postgres-service"
  DB_PORT: "5432"
  AWS_REGION: "us-east-1"
```

### 2. Create Secrets

```bash
kubectl create secret generic fastapi-secrets \
  --from-literal=SECRET_KEY='your-secret-key' \
  --from-literal=DB_PASSWORD='your-db-password' \
  --from-literal=AWS_ACCESS_KEY_ID='your-access-key' \
  --from-literal=AWS_SECRET_ACCESS_KEY='your-secret-key'
```

### 3. Deploy Application

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fastapi-app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: fastapi
  template:
    metadata:
      labels:
        app: fastapi
    spec:
      containers:
      - name: fastapi
        image: your-registry/fastapi-app:latest
        ports:
        - containerPort: 8000
        envFrom:
        - configMapRef:
            name: fastapi-config
        - secretRef:
            name: fastapi-secrets
        livenessProbe:
          httpGet:
            path: /health/liveness
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health/readiness
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
```

### 4. Create Service & Ingress

```yaml
# k8s/service.yaml
apiVersion: v1
kind: Service
metadata:
  name: fastapi-service
spec:
  selector:
    app: fastapi
  ports:
  - port: 80
    targetPort: 8000
  type: LoadBalancer
---
# k8s/ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: fastapi-ingress
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  tls:
  - hosts:
    - api.yourdomain.com
    secretName: fastapi-tls
  rules:
  - host: api.yourdomain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: fastapi-service
            port:
              number: 80
```

Apply configurations:
```bash
kubectl apply -f k8s/
```

## AWS Deployment

### AWS ECS (Elastic Container Service)

1. **Push images to ECR:**
```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build and push
docker build -t fastapi-app .
docker tag fastapi-app:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/fastapi-app:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/fastapi-app:latest
```

2. **Create ECS Task Definition:**
```json
{
  "family": "fastapi-task",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "fastapi-container",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/fastapi-app:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {"name": "ENVIRONMENT", "value": "production"}
      ],
      "secrets": [
        {"name": "SECRET_KEY", "valueFrom": "arn:aws:secretsmanager:..."},
        {"name": "DB_PASSWORD", "valueFrom": "arn:aws:secretsmanager:..."}
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/fastapi",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

3. **Create ECS Service with ALB**

### AWS App Runner (Simpler Alternative)

```bash
# Deploy directly from ECR
aws apprunner create-service \
  --service-name fastapi-app \
  --source-configuration '{
    "ImageRepository": {
      "ImageIdentifier": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/fastapi-app:latest",
      "ImageRepositoryType": "ECR",
      "ImageConfiguration": {
        "Port": "8000",
        "RuntimeEnvironmentVariables": {
          "ENVIRONMENT": "production"
        }
      }
    }
  }'
```

## Database Migrations

### Running Migrations

**Before deploying new code:**

1. **Create migration:**
```bash
poetry run alembic revision --autogenerate -m "Description of changes"
```

2. **Review the migration file** in `alembic/versions/`

3. **Test migration in staging:**
```bash
ENVIRONMENT=staging poetry run alembic upgrade head
```

4. **Deploy to production:**
```bash
# Option 1: Manual
ENVIRONMENT=production poetry run alembic upgrade head

# Option 2: As init container in Kubernetes
# Add to deployment.yaml:
initContainers:
- name: migrations
  image: your-registry/fastapi-app:latest
  command: ["poetry", "run", "alembic", "upgrade", "head"]
  envFrom:
  - configMapRef:
      name: fastapi-config
  - secretRef:
      name: fastapi-secrets
```

### Rollback Strategy

```bash
# Rollback one revision
poetry run alembic downgrade -1

# Rollback to specific revision
poetry run alembic downgrade <revision-id>
```

## Monitoring & Observability

### Prometheus Metrics

Metrics are exposed at `/metrics` endpoint. Configure Prometheus to scrape:

```yaml
# prometheus.yml
scrape_configs:
  - job_name: 'fastapi'
    static_configs:
      - targets: ['fastapi-service:8000']
    metrics_path: '/metrics'
```

### Logging

Logs are output in JSON format for production. Configure log aggregation:

**AWS CloudWatch:**
```bash
# Already configured in ECS task definition
```

**ELK Stack:**
```yaml
# docker-compose.yml
  filebeat:
    image: docker.elastic.co/beats/filebeat:8.0.0
    volumes:
      - ./filebeat.yml:/usr/share/filebeat/filebeat.yml
      - /var/lib/docker/containers:/var/lib/docker/containers:ro
```

### Application Performance Monitoring (APM)

**DataDog:**
```bash
pip install ddtrace

# Run with:
ddtrace-run uvicorn app.main:app --host 0.0.0.0 --port 8000
```

**New Relic:**
```bash
pip install newrelic

# Run with:
NEW_RELIC_CONFIG_FILE=newrelic.ini newrelic-admin run-program uvicorn app.main:app
```

## Security Hardening

### 1. Network Security

- Use VPC with private subnets for database and Celery workers
- Expose only API through load balancer
- Configure security groups to allow minimum required access
- Use AWS WAF for DDoS protection

### 2. Secrets Management

```bash
# Use AWS Secrets Manager
aws secretsmanager create-secret \
  --name fastapi/production/db-password \
  --secret-string "your-secure-password"

# Reference in ECS task definition
"secrets": [
  {
    "name": "DB_PASSWORD",
    "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789012:secret:fastapi/production/db-password"
  }
]
```

### 3. Database Security

- Enable SSL/TLS for database connections
- Use IAM authentication for RDS (AWS)
- Regular automated backups
- Encryption at rest

### 4. API Security

- Enable rate limiting (already configured)
- Use API Gateway for additional security layers
- Implement JWT authentication for user endpoints
- Regular security audits and dependency updates

### 5. Container Security

```bash
# Scan images for vulnerabilities
docker scan fastapi-app:latest

# Use minimal base images
# Run as non-root user (already configured in Dockerfile)
# Regularly update base images
```

## Performance Optimization

### 1. Database Connection Pooling

Already configured in SQLAlchemy with async support.

### 2. Caching with Redis

```python
# Add to your endpoints
from redis import asyncio as aioredis

redis = aioredis.from_url(settings.REDIS_URL)

@router.get("/users/{user_id}")
async def get_user(user_id: int):
    # Try cache first
    cached = await redis.get(f"user:{user_id}")
    if cached:
        return json.loads(cached)
    
    # Fetch from database
    user = await user_service.get_user(user_id)
    
    # Cache for 5 minutes
    await redis.setex(f"user:{user_id}", 300, json.dumps(user))
    
    return user
```

### 3. Horizontal Scaling

- Scale API pods/containers based on CPU/memory
- Scale Celery workers based on queue depth
- Use autoscaling groups in cloud providers

## Backup & Disaster Recovery

### Database Backups

**AWS RDS:**
```bash
# Automated backups (configured in RDS)
# Point-in-time recovery enabled
# Cross-region replication for DR
```

**Manual Backups:**
```bash
# PostgreSQL
pg_dump -h $DB_HOST -U $DB_USER -d $DB_NAME > backup_$(date +%Y%m%d).sql

# Restore
psql -h $DB_HOST -U $DB_USER -d $DB_NAME < backup_20231215.sql
```

### Application State

- Store session data in Redis (replicated)
- Use S3 for file uploads (with versioning)
- Regular testing of recovery procedures

## Troubleshooting

### Common Issues

1. **Database connection failures:**
   - Check security groups/firewall
   - Verify credentials
   - Check connection pool settings

2. **High memory usage:**
   - Review connection pool size
   - Check for memory leaks
   - Monitor Celery worker memory

3. **Slow response times:**
   - Check database query performance
   - Review N+1 queries
   - Implement caching
   - Add database indexes

### Debug Mode

Never enable debug mode in production. For troubleshooting:

```bash
# Increase log level temporarily
# In config.py, set log level to DEBUG for specific logger
logging.getLogger("app.modules.users").setLevel(logging.DEBUG)
```

## Support & Maintenance

- Monitor error rates and latency
- Set up alerting for critical metrics
- Regular security updates
- Database maintenance windows
- Load testing before major releases
