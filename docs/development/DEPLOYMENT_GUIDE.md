# 部署指南

## 概述

本指南详细介绍了TradingAgents-CN项目的各种部署方式，包括本地开发部署、Docker容器化部署、云平台部署和生产环境部署。每种部署方式都提供了详细的步骤说明、配置示例和故障排除方法。

## 部署前准备

### 1. 系统要求

#### 最低配置
- **CPU**: 2核心
- **内存**: 4GB RAM
- **存储**: 10GB 可用空间
- **网络**: 稳定的互联网连接
- **操作系统**: Linux (Ubuntu 20.04+), macOS (10.15+), Windows 10+

#### 推荐配置
- **CPU**: 4核心或更多
- **内存**: 8GB RAM 或更多
- **存储**: 20GB 可用空间
- **网络**: 高速互联网连接
- **操作系统**: Linux (Ubuntu 22.04 LTS)

#### 生产环境配置
- **CPU**: 8核心或更多
- **内存**: 16GB RAM 或更多
- **存储**: 50GB SSD
- **网络**: 企业级网络连接
- **负载均衡**: 支持多实例部署

### 2. 依赖软件

#### 必需软件
- Python 3.10+
- Git
- curl/wget

#### 可选软件
- Docker & Docker Compose
- Redis (用于缓存)
- MongoDB (用于数据存储)
- Nginx (用于反向代理)

### 3. API密钥准备

在部署前，请确保已获取以下API密钥：

#### 必需的API密钥
```bash
# 阿里百炼 (必需)
DASHSCOPE_API_KEY=your_dashscope_api_key

# Finnhub (必需，用于美股数据)
FINNHUB_API_KEY=your_finnhub_api_key
```

#### 推荐的API密钥
```bash
# Tushare (推荐，用于A股数据)
TUSHARE_TOKEN=your_tushare_token
```

#### 可选的API密钥
```bash
# 其他LLM提供商
OPENAI_API_KEY=your_openai_api_key
GOOGLE_API_KEY=your_google_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key
DEEPSEEK_API_KEY=your_deepseek_api_key

# 其他数据源
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key
QUANDL_API_KEY=your_quandl_key
```

## 本地开发部署

### 1. 环境搭建

#### 步骤1：克隆项目

```bash
# 克隆项目
git clone https://github.com/your-repo/TradingAgents-CN.git
cd TradingAgents-CN

# 检查项目结构
ls -la
```

#### 步骤2：创建虚拟环境

**使用 uv (推荐)**：
```bash
# 安装 uv
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.bashrc

# 创建虚拟环境
uv venv
source .venv/bin/activate  # Linux/Mac
# 或 .venv\Scripts\activate  # Windows

# 安装依赖
uv pip install -r requirements.txt
```

**使用 pip**：
```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 升级pip
pip install --upgrade pip

# 安装依赖
pip install -r requirements.txt
```

**使用 conda**：
```bash
# 创建conda环境
conda create -n tradingagents python=3.11
conda activate tradingagents

# 安装依赖
pip install -r requirements.txt
```

#### 步骤3：配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑环境变量文件
vim .env
# 或使用其他编辑器
nano .env
```

**环境变量配置示例**：
```bash
# .env 文件内容

# ===== LLM API配置 =====
# 阿里百炼 (必需)
DASHSCOPE_API_KEY=sk-your-dashscope-api-key

# OpenAI (可选)
OPENAI_API_KEY=sk-your-openai-api-key

# Google AI (可选)
GOOGLE_API_KEY=your-google-api-key

# Anthropic (可选)
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key

# DeepSeek (可选)
DEEPSEEK_API_KEY=sk-your-deepseek-key

# ===== 数据源API配置 =====
# Finnhub (必需)
FINNHUB_API_KEY=your-finnhub-api-key

# Tushare (推荐)
TUSHARE_TOKEN=your-tushare-token

# Alpha Vantage (可选)
ALPHA_VANTAGE_API_KEY=your-alpha-vantage-key

# ===== 应用配置 =====
# 日志级别
LOG_LEVEL=INFO

# 缓存配置
CACHE_ENABLED=true
CACHE_TTL=3600

# 调试模式
DEBUG_MODE=false

# ===== 数据库配置 (可选) =====
# MongoDB
MONGODB_ENABLED=false
MONGODB_URL=mongodb://localhost:27017
MONGODB_DATABASE=tradingagents

# Redis
REDIS_ENABLED=false
REDIS_URL=redis://localhost:6379
REDIS_DB=0

# ===== 目录配置 =====
RESULTS_DIR=./results
DATA_DIR=./data
CACHE_DIR=./cache
LOGS_DIR=./logs
```

### 2. 验证安装

#### 步骤1：运行测试

```bash
# 运行单元测试
python -m pytest tests/unit/ -v

# 运行集成测试 (需要API密钥)
python -m pytest tests/integration/ -v

# 运行API连接测试
python -c "from tradingagents.utils.api_test import test_all_apis; test_all_apis()"
```

#### 步骤2：启动Web界面

```bash
# 启动Streamlit应用
streamlit run web/app.py

# 应用将在 http://localhost:8501 启动
```

#### 步骤3：测试CLI工具

```bash
# 查看CLI帮助
python cli/main.py --help

# 测试股票分析
python cli/main.py analyze AAPL --output console

# 检查配置
python cli/main.py config --check
```

### 3. 开发环境优化

#### 启用开发模式

```bash
# 在.env文件中设置
DEBUG_MODE=true
LOG_LEVEL=DEBUG

# 启用热重载
streamlit run web/app.py --server.runOnSave=true
```

#### 配置IDE

**VS Code配置** (`.vscode/settings.json`)：
```json
{
    "python.defaultInterpreterPath": "./.venv/bin/python",
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": true,
    "python.formatting.provider": "black",
    "python.testing.pytestEnabled": true,
    "python.testing.pytestArgs": [
        "tests"
    ]
}
```

**PyCharm配置**：
1. 设置Python解释器为虚拟环境中的Python
2. 配置代码格式化工具为Black
3. 启用pytest作为测试运行器

## Docker容器化部署

### 1. 单容器部署

#### 步骤1：构建镜像

```bash
# 构建Docker镜像
docker build -t tradingagents-cn:latest .

# 查看镜像
docker images | grep tradingagents-cn
```

#### 步骤2：运行容器

```bash
# 基本运行
docker run -p 8501:8501 \
  -e DASHSCOPE_API_KEY=your_key \
  -e FINNHUB_API_KEY=your_key \
  tradingagents-cn:latest

# 带数据卷的运行
docker run -p 8501:8501 \
  -e DASHSCOPE_API_KEY=your_key \
  -e FINNHUB_API_KEY=your_key \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/results:/app/results \
  tradingagents-cn:latest

# 后台运行
docker run -d \
  --name tradingagents \
  -p 8501:8501 \
  --env-file .env \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  tradingagents-cn:latest
```

#### 步骤3：管理容器

```bash
# 查看运行状态
docker ps

# 查看日志
docker logs tradingagents

# 进入容器
docker exec -it tradingagents bash

# 停止容器
docker stop tradingagents

# 删除容器
docker rm tradingagents
```

### 2. Docker Compose部署

#### 步骤1：创建docker-compose.yml

```yaml
# docker-compose.yml
version: '3.8'

services:
  tradingagents:
    build: .
    container_name: tradingagents-app
    ports:
      - "8501:8501"
    environment:
      - DASHSCOPE_API_KEY=${DASHSCOPE_API_KEY}
      - FINNHUB_API_KEY=${FINNHUB_API_KEY}
      - TUSHARE_TOKEN=${TUSHARE_TOKEN}
      - REDIS_URL=redis://redis:6379
      - MONGODB_URL=mongodb://mongo:27017
      - REDIS_ENABLED=true
      - MONGODB_ENABLED=true
    depends_on:
      - redis
      - mongo
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
      - ./results:/app/results
      - ./cache:/app/cache
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8501/_stcore/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    networks:
      - tradingagents-network

  redis:
    image: redis:7-alpine
    container_name: tradingagents-redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped
    command: redis-server --appendonly yes --maxmemory 512mb --maxmemory-policy allkeys-lru
    networks:
      - tradingagents-network

  mongo:
    image: mongo:6
    container_name: tradingagents-mongo
    ports:
      - "27017:27017"
    environment:
      - MONGO_INITDB_ROOT_USERNAME=admin
      - MONGO_INITDB_ROOT_PASSWORD=${MONGO_PASSWORD:-defaultpassword}
      - MONGO_INITDB_DATABASE=tradingagents
    volumes:
      - mongo_data:/data/db
      - ./scripts/mongo-init.js:/docker-entrypoint-initdb.d/mongo-init.js:ro
    restart: unless-stopped
    networks:
      - tradingagents-network

  nginx:
    image: nginx:alpine
    container_name: tradingagents-nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./nginx/ssl:/etc/nginx/ssl:ro
      - ./nginx/logs:/var/log/nginx
    depends_on:
      - tradingagents
    restart: unless-stopped
    networks:
      - tradingagents-network

volumes:
  redis_data:
    driver: local
  mongo_data:
    driver: local

networks:
  tradingagents-network:
    driver: bridge
```

#### 步骤2：创建Nginx配置

```nginx
# nginx/nginx.conf
events {
    worker_connections 1024;
}

http {
    upstream tradingagents {
        server tradingagents:8501;
    }

    # HTTP重定向到HTTPS
    server {
        listen 80;
        server_name your-domain.com;
        return 301 https://$server_name$request_uri;
    }

    # HTTPS配置
    server {
        listen 443 ssl http2;
        server_name your-domain.com;

        # SSL证书配置
        ssl_certificate /etc/nginx/ssl/cert.pem;
        ssl_certificate_key /etc/nginx/ssl/key.pem;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
        ssl_prefer_server_ciphers off;
        ssl_session_cache shared:SSL:10m;
        ssl_session_timeout 10m;

        # 安全头
        add_header X-Frame-Options DENY;
        add_header X-Content-Type-Options nosniff;
        add_header X-XSS-Protection "1; mode=block";
        add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload";

        # 代理配置
        location / {
            proxy_pass http://tradingagents;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # WebSocket支持
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            
            # 超时配置
            proxy_connect_timeout 60s;
            proxy_send_timeout 60s;
            proxy_read_timeout 60s;
        }

        # 静态文件缓存
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
            proxy_pass http://tradingagents;
            expires 1y;
            add_header Cache-Control "public, immutable";
        }

        # 健康检查
        location /health {
            proxy_pass http://tradingagents/_stcore/health;
            access_log off;
        }
    }

    # 日志格式
    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for"';

    access_log /var/log/nginx/access.log main;
    error_log /var/log/nginx/error.log warn;

    # Gzip压缩
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript application/javascript application/xml+rss application/json;
}
```

#### 步骤3：启动服务

```bash
# 启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f tradingagents

# 停止服务
docker-compose down

# 重新构建并启动
docker-compose up --build -d
```

### 3. 多阶段构建优化

#### 优化的Dockerfile

```dockerfile
# 多阶段构建Dockerfile
# 构建阶段
FROM python:3.11-slim-bookworm as builder

# 设置构建参数
ARG DEBIAN_FRONTEND=noninteractive

# 安装构建依赖
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 安装uv包管理器
RUN pip install uv

# 设置工作目录
WORKDIR /build

# 复制依赖文件
COPY requirements.txt .

# 创建虚拟环境并安装依赖
RUN uv venv /opt/venv
RUN /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# 生产阶段
FROM python:3.11-slim-bookworm as production

# 设置环境变量
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONPATH="/app"

# 安装运行时依赖
RUN apt-get update && apt-get install -y \
    wkhtmltopdf \
    xvfb \
    fonts-wqy-zenhei \
    fonts-liberation \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# 复制虚拟环境
COPY --from=builder /opt/venv /opt/venv

# 创建应用用户
RUN groupadd -r appuser && useradd -r -g appuser -u 1000 appuser

# 创建应用目录
WORKDIR /app

# 创建必要的目录
RUN mkdir -p /app/data /app/logs /app/results /app/cache \
    && chown -R appuser:appuser /app

# 复制应用代码
COPY --chown=appuser:appuser . .

# 切换到应用用户
USER appuser

# 暴露端口
EXPOSE 8501

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# 启动命令
CMD ["streamlit", "run", "web/app.py", \
     "--server.port=8501", \
     "--server.address=0.0.0.0", \
     "--server.headless=true", \
     "--server.enableCORS=false", \
     "--server.enableXsrfProtection=false"]
```

## 云平台部署

### 1. AWS部署

#### 使用AWS ECS

**步骤1：创建ECS任务定义**

```json
{
  "family": "tradingagents-cn",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::account:role/ecsTaskRole",
  "containerDefinitions": [
    {
      "name": "tradingagents",
      "image": "your-account.dkr.ecr.region.amazonaws.com/tradingagents-cn:latest",
      "portMappings": [
        {
          "containerPort": 8501,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "REDIS_URL",
          "value": "redis://elasticache-endpoint:6379"
        }
      ],
      "secrets": [
        {
          "name": "DASHSCOPE_API_KEY",
          "valueFrom": "arn:aws:secretsmanager:region:account:secret:tradingagents/api-keys:DASHSCOPE_API_KEY::"
        },
        {
          "name": "FINNHUB_API_KEY",
          "valueFrom": "arn:aws:secretsmanager:region:account:secret:tradingagents/api-keys:FINNHUB_API_KEY::"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/tradingagents-cn",
          "awslogs-region": "us-west-2",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "healthCheck": {
        "command": [
          "CMD-SHELL",
          "curl -f http://localhost:8501/_stcore/health || exit 1"
        ],
        "interval": 30,
        "timeout": 5,
        "retries": 3,
        "startPeriod": 60
      }
    }
  ]
}
```

**步骤2：创建ECS服务**

```bash
# 创建ECS集群
aws ecs create-cluster --cluster-name tradingagents-cluster

# 注册任务定义
aws ecs register-task-definition --cli-input-json file://task-definition.json

# 创建服务
aws ecs create-service \
  --cluster tradingagents-cluster \
  --service-name tradingagents-service \
  --task-definition tradingagents-cn:1 \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-12345,subnet-67890],securityGroups=[sg-abcdef],assignPublicIp=ENABLED}"
```

#### 使用AWS Lambda (无服务器)

**步骤1：创建Lambda函数**

```python
# lambda_function.py
import json
import os
from tradingagents.graph.trading_graph import create_trading_graph

def lambda_handler(event, context):
    """AWS Lambda处理函数"""
    
    try:
        # 解析请求参数
        body = json.loads(event.get('body', '{}'))
        symbol = body.get('symbol')
        date = body.get('date')
        
        if not symbol:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'Missing symbol parameter'})
            }
        
        # 创建交易图
        graph = create_trading_graph(
            model=os.environ.get('LLM_MODEL', 'qwen-plus-latest'),
            provider=os.environ.get('LLM_PROVIDER', 'dashscope')
        )
        
        # 执行分析
        initial_state = {
            "company_of_interest": symbol,
            "trade_date": date or datetime.now().strftime("%Y-%m-%d"),
            "messages": []
        }
        
        result = graph.invoke(initial_state)
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'symbol': symbol,
                'analysis': result.get('trader_investment_plan'),
                'reports': {
                    'market': result.get('market_report'),
                    'news': result.get('news_report'),
                    'fundamentals': result.get('fundamentals_report')
                }
            })
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
```

**步骤2：部署配置**

```yaml
# serverless.yml
service: tradingagents-cn

provider:
  name: aws
  runtime: python3.11
  region: us-west-2
  timeout: 300
  memorySize: 3008
  environment:
    DASHSCOPE_API_KEY: ${ssm:/tradingagents/dashscope-api-key}
    FINNHUB_API_KEY: ${ssm:/tradingagents/finnhub-api-key}
    TUSHARE_TOKEN: ${ssm:/tradingagents/tushare-token}

functions:
  analyze:
    handler: lambda_function.lambda_handler
    events:
      - http:
          path: /analyze
          method: post
          cors: true
    layers:
      - arn:aws:lambda:us-west-2:123456789012:layer:tradingagents-dependencies:1

plugins:
  - serverless-python-requirements

custom:
  pythonRequirements:
    dockerizePip: true
    layer: true
```

### 2. Google Cloud Platform部署

#### 使用Cloud Run

**步骤1：构建并推送镜像**

```bash
# 配置gcloud
gcloud auth configure-docker

# 构建镜像
docker build -t gcr.io/your-project/tradingagents-cn:latest .

# 推送镜像
docker push gcr.io/your-project/tradingagents-cn:latest
```

**步骤2：部署到Cloud Run**

```bash
# 部署服务
gcloud run deploy tradingagents-cn \
  --image gcr.io/your-project/tradingagents-cn:latest \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2 \
  --timeout 300 \
  --concurrency 10 \
  --set-env-vars REDIS_URL=redis://redis-instance:6379 \
  --set-secrets DASHSCOPE_API_KEY=dashscope-key:latest,FINNHUB_API_KEY=finnhub-key:latest
```

#### 使用GKE (Kubernetes)

**步骤1：创建Kubernetes配置**

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: tradingagents-cn
  labels:
    app: tradingagents-cn
spec:
  replicas: 3
  selector:
    matchLabels:
      app: tradingagents-cn
  template:
    metadata:
      labels:
        app: tradingagents-cn
    spec:
      containers:
      - name: tradingagents
        image: gcr.io/your-project/tradingagents-cn:latest
        ports:
        - containerPort: 8501
        env:
        - name: REDIS_URL
          value: "redis://redis-service:6379"
        - name: DASHSCOPE_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: dashscope-api-key
        - name: FINNHUB_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: finnhub-api-key
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /_stcore/health
            port: 8501
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /_stcore/health
            port: 8501
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: tradingagents-service
spec:
  selector:
    app: tradingagents-cn
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8501
  type: LoadBalancer
```

**步骤2：部署到GKE**

```bash
# 创建GKE集群
gcloud container clusters create tradingagents-cluster \
  --num-nodes 3 \
  --machine-type e2-standard-2 \
  --zone us-central1-a

# 获取集群凭据
gcloud container clusters get-credentials tradingagents-cluster --zone us-central1-a

# 创建密钥
kubectl create secret generic api-secrets \
  --from-literal=dashscope-api-key=your-key \
  --from-literal=finnhub-api-key=your-key

# 部署应用
kubectl apply -f k8s/

# 查看部署状态
kubectl get pods
kubectl get services
```

### 3. Azure部署

#### 使用Azure Container Instances

```bash
# 创建资源组
az group create --name tradingagents-rg --location eastus

# 创建容器实例
az container create \
  --resource-group tradingagents-rg \
  --name tradingagents-cn \
  --image your-registry.azurecr.io/tradingagents-cn:latest \
  --cpu 2 \
  --memory 4 \
  --ports 8501 \
  --environment-variables REDIS_URL=redis://redis-instance:6379 \
  --secure-environment-variables DASHSCOPE_API_KEY=your-key FINNHUB_API_KEY=your-key \
  --dns-name-label tradingagents-cn
```

#### 使用Azure App Service

```bash
# 创建App Service计划
az appservice plan create \
  --name tradingagents-plan \
  --resource-group tradingagents-rg \
  --sku P1V2 \
  --is-linux

# 创建Web应用
az webapp create \
  --resource-group tradingagents-rg \
  --plan tradingagents-plan \
  --name tradingagents-cn \
  --deployment-container-image-name your-registry.azurecr.io/tradingagents-cn:latest

# 配置环境变量
az webapp config appsettings set \
  --resource-group tradingagents-rg \
  --name tradingagents-cn \
  --settings DASHSCOPE_API_KEY=your-key FINNHUB_API_KEY=your-key
```

## 生产环境部署

### 1. 高可用性配置

#### 负载均衡配置

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  tradingagents-1:
    build: .
    environment:
      - INSTANCE_ID=1
      - REDIS_URL=redis://redis:6379
    depends_on:
      - redis
      - mongo
    networks:
      - app-network

  tradingagents-2:
    build: .
    environment:
      - INSTANCE_ID=2
      - REDIS_URL=redis://redis:6379
    depends_on:
      - redis
      - mongo
    networks:
      - app-network

  tradingagents-3:
    build: .
    environment:
      - INSTANCE_ID=3
      - REDIS_URL=redis://redis:6379
    depends_on:
      - redis
      - mongo
    networks:
      - app-network

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx-prod.conf:/etc/nginx/nginx.conf:ro
      - ./nginx/ssl:/etc/nginx/ssl:ro
    depends_on:
      - tradingagents-1
      - tradingagents-2
      - tradingagents-3
    networks:
      - app-network

  redis:
    image: redis:7-alpine
    command: redis-server --appendonly yes --maxmemory 1gb --maxmemory-policy allkeys-lru
    volumes:
      - redis_data:/data
    networks:
      - app-network

  mongo:
    image: mongo:6
    environment:
      - MONGO_INITDB_ROOT_USERNAME=admin
      - MONGO_INITDB_ROOT_PASSWORD=${MONGO_PASSWORD}
    volumes:
      - mongo_data:/data/db
    networks:
      - app-network

volumes:
  redis_data:
  mongo_data:

networks:
  app-network:
    driver: bridge
```

#### Nginx负载均衡配置

```nginx
# nginx/nginx-prod.conf
events {
    worker_connections 1024;
}

http {
    upstream tradingagents_backend {
        least_conn;
        server tradingagents-1:8501 max_fails=3 fail_timeout=30s;
        server tradingagents-2:8501 max_fails=3 fail_timeout=30s;
        server tradingagents-3:8501 max_fails=3 fail_timeout=30s;
    }

    # 限流配置
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=login:10m rate=1r/s;

    server {
        listen 80;
        server_name your-domain.com;
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl http2;
        server_name your-domain.com;

        # SSL配置
        ssl_certificate /etc/nginx/ssl/cert.pem;
        ssl_certificate_key /etc/nginx/ssl/key.pem;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
        ssl_prefer_server_ciphers off;
        ssl_session_cache shared:SSL:10m;
        ssl_session_timeout 10m;

        # 安全头
        add_header X-Frame-Options DENY;
        add_header X-Content-Type-Options nosniff;
        add_header X-XSS-Protection "1; mode=block";
        add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload";
        add_header Referrer-Policy "strict-origin-when-cross-origin";

        # 主要代理配置
        location / {
            limit_req zone=api burst=20 nodelay;
            
            proxy_pass http://tradingagents_backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # WebSocket支持
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            
            # 超时配置
            proxy_connect_timeout 60s;
            proxy_send_timeout 60s;
            proxy_read_timeout 60s;
            
            # 缓冲配置
            proxy_buffering on;
            proxy_buffer_size 4k;
            proxy_buffers 8 4k;
        }

        # API端点限流
        location /api/ {
            limit_req zone=api burst=10 nodelay;
            proxy_pass http://tradingagents_backend;
        }

        # 健康检查
        location /health {
            proxy_pass http://tradingagents_backend/_stcore/health;
            access_log off;
        }

        # 静态文件缓存
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
            proxy_pass http://tradingagents_backend;
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }

    # 日志配置
    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for" '
                    'rt=$request_time uct="$upstream_connect_time" '
                    'uht="$upstream_header_time" urt="$upstream_response_time"';

    access_log /var/log/nginx/access.log main;
    error_log /var/log/nginx/error.log warn;

    # Gzip压缩
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_comp_level 6;
    gzip_types
        text/plain
        text/css
        text/xml
        text/javascript
        application/javascript
        application/xml+rss
        application/json
        image/svg+xml;
}
```

### 2. 监控和日志

#### Prometheus监控配置

```yaml
# monitoring/docker-compose.monitoring.yml
version: '3.8'

services:
  prometheus:
    image: prom/prometheus:latest
    container_name: prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus/prometheus.yml:/etc/prometheus/prometheus.yml:ro
      - ./prometheus/rules:/etc/prometheus/rules:ro
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/etc/prometheus/console_libraries'
      - '--web.console.templates=/etc/prometheus/consoles'
      - '--storage.tsdb.retention.time=30d'
      - '--web.enable-lifecycle'
    networks:
      - monitoring

  grafana:
    image: grafana/grafana:latest
    container_name: grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin123
      - GF_USERS_ALLOW_SIGN_UP=false
    volumes:
      - grafana_data:/var/lib/grafana
      - ./grafana/dashboards:/etc/grafana/provisioning/dashboards:ro
      - ./grafana/datasources:/etc/grafana/provisioning/datasources:ro
    networks:
      - monitoring

  node-exporter:
    image: prom/node-exporter:latest
    container_name: node-exporter
    ports:
      - "9100:9100"
    volumes:
      - /proc:/host/proc:ro
      - /sys:/host/sys:ro
      - /:/rootfs:ro
    command:
      - '--path.procfs=/host/proc'
      - '--path.rootfs=/rootfs'
      - '--path.sysfs=/host/sys'
      - '--collector.filesystem.mount-points-exclude=^/(sys|proc|dev|host|etc)($$|/)'
    networks:
      - monitoring

  loki:
    image: grafana/loki:latest
    container_name: loki
    ports:
      - "3100:3100"
    volumes:
      - ./loki/loki.yml:/etc/loki/local-config.yaml:ro
      - loki_data:/loki
    command: -config.file=/etc/loki/local-config.yaml
    networks:
      - monitoring

  promtail:
    image: grafana/promtail:latest
    container_name: promtail
    volumes:
      - /var/log:/var/log:ro
      - ./promtail/promtail.yml:/etc/promtail/config.yml:ro
      - ../logs:/app/logs:ro
    command: -config.file=/etc/promtail/config.yml
    networks:
      - monitoring

volumes:
  prometheus_data:
  grafana_data:
  loki_data:

networks:
  monitoring:
    driver: bridge
```

#### 应用监控指标

```python
# tradingagents/utils/metrics.py
from prometheus_client import Counter, Histogram, Gauge, start_http_server
import time
from functools import wraps

# 定义指标
REQUEST_COUNT = Counter('tradingagents_requests_total', 'Total requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('tradingagents_request_duration_seconds', 'Request duration')
ACTIVE_USERS = Gauge('tradingagents_active_users', 'Active users')
ANALYSIS_COUNT = Counter('tradingagents_analysis_total', 'Total analysis', ['symbol', 'status'])
API_CALLS = Counter('tradingagents_api_calls_total', 'API calls', ['provider', 'status'])
ERROR_COUNT = Counter('tradingagents_errors_total', 'Total errors', ['type'])

def monitor_request(func):
    """监控请求的装饰器"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            REQUEST_COUNT.labels(method='POST', endpoint=func.__name__).inc()
            return result
        except Exception as e:
            ERROR_COUNT.labels(type=type(e).__name__).inc()
            raise
        finally:
            REQUEST_DURATION.observe(time.time() - start_time)
    return wrapper

def start_metrics_server(port=8000):
    """启动指标服务器"""
    start_http_server(port)
```

### 3. 备份和恢复

#### 数据备份脚本

```bash
#!/bin/bash
# scripts/backup.sh

set -e

# 配置
BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=30

# 创建备份目录
mkdir -p $BACKUP_DIR

# 备份MongoDB
echo "备份MongoDB..."
docker exec tradingagents-mongo mongodump --out /tmp/backup_$DATE
docker cp tradingagents-mongo:/tmp/backup_$DATE $BACKUP_DIR/mongo_$DATE

# 备份Redis
echo "备份Redis..."
docker exec tradingagents-redis redis-cli BGSAVE
docker cp tradingagents-redis:/data/dump.rdb $BACKUP_DIR/redis_$DATE.rdb

# 备份应用数据
echo "备份应用数据..."
tar -czf $BACKUP_DIR/app_data_$DATE.tar.gz ./data ./logs ./results

# 备份配置文件
echo "备份配置文件..."
tar -czf $BACKUP_DIR/config_$DATE.tar.gz .env docker-compose.yml nginx/

# 清理旧备份
echo "清理旧备份..."
find $BACKUP_DIR -name "*" -type f -mtime +$RETENTION_DAYS -delete

echo "备份完成: $DATE"
```

#### 恢复脚本

```bash
#!/bin/bash
# scripts/restore.sh

set -e

if [ -z "$1" ]; then
    echo "用法: $0 <备份日期>"
    echo "例如: $0 20240101_120000"
    exit 1
fi

BACKUP_DATE=$1
BACKUP_DIR="/backups"

# 停止服务
echo "停止服务..."
docker-compose down

# 恢复MongoDB
echo "恢复MongoDB..."
docker-compose up -d mongo
sleep 10
docker cp $BACKUP_DIR/mongo_$BACKUP_DATE tradingagents-mongo:/tmp/
docker exec tradingagents-mongo mongorestore /tmp/mongo_$BACKUP_DATE

# 恢复Redis
echo "恢复Redis..."
docker-compose up -d redis
sleep 5
docker cp $BACKUP_DIR/redis_$BACKUP_DATE.rdb tradingagents-redis:/data/dump.rdb
docker restart tradingagents-redis

# 恢复应用数据
echo "恢复应用数据..."
tar -xzf $BACKUP_DIR/app_data_$BACKUP_DATE.tar.gz

# 恢复配置文件
echo "恢复配置文件..."
tar -xzf $BACKUP_DIR/config_$BACKUP_DATE.tar.gz

# 启动所有服务
echo "启动服务..."
docker-compose up -d

echo "恢复完成: $BACKUP_DATE"
```

### 4. 安全配置

#### SSL证书配置

```bash
# 使用Let's Encrypt获取免费SSL证书
# 安装certbot
sudo apt-get update
sudo apt-get install certbot python3-certbot-nginx

# 获取证书
sudo certbot --nginx -d your-domain.com

# 自动续期
sudo crontab -e
# 添加以下行
0 12 * * * /usr/bin/certbot renew --quiet
```

#### 防火墙配置

```bash
# 配置UFW防火墙
sudo ufw enable
sudo ufw default deny incoming
sudo ufw default allow outgoing

# 允许SSH
sudo ufw allow ssh

# 允许HTTP和HTTPS
sudo ufw allow 80
sudo ufw allow 443

# 允许特定IP访问管理端口
sudo ufw allow from YOUR_ADMIN_IP to any port 3000  # Grafana
sudo ufw allow from YOUR_ADMIN_IP to any port 9090  # Prometheus

# 查看状态
sudo ufw status
```

## 故障排除

### 1. 常见问题

#### 容器启动失败

```bash
# 查看容器日志
docker logs tradingagents

# 查看容器状态
docker ps -a

# 进入容器调试
docker exec -it tradingagents bash

# 检查端口占用
netstat -tulpn | grep 8501
```

#### API连接问题

```bash
# 测试API连接
curl -X POST http://localhost:8501/api/test \
  -H "Content-Type: application/json" \
  -d '{"symbol": "AAPL"}'

# 检查环境变量
docker exec tradingagents env | grep API_KEY

# 测试外部API
curl -H "X-Finnhub-Token: YOUR_TOKEN" \
  "https://finnhub.io/api/v1/quote?symbol=AAPL"
```

#### 内存不足

```bash
# 查看内存使用
docker stats

# 增加Docker内存限制
docker run --memory=4g tradingagents-cn

# 清理Docker缓存
docker system prune -a
```

#### 数据库连接问题

```bash
# 测试Redis连接
docker exec tradingagents-redis redis-cli ping

# 测试MongoDB连接
docker exec tradingagents-mongo mongo --eval "db.adminCommand('ismaster')"

# 检查网络连接
docker network ls
docker network inspect tradingagents_default
```

### 2. 性能优化

#### 容器资源优化

```yaml
# docker-compose.yml 资源限制
services:
  tradingagents:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 4G
        reservations:
          cpus: '1.0'
          memory: 2G
```

#### 缓存优化

```bash
# Redis配置优化
# 在redis.conf中添加
maxmemory 1gb
maxmemory-policy allkeys-lru
save 900 1
save 300 10
save 60 10000
```

### 3. 监控和告警

#### 健康检查脚本

```bash
#!/bin/bash
# scripts/health_check.sh

# 检查服务状态
check_service() {
    local service=$1
    local url=$2
    
    if curl -f -s $url > /dev/null; then
        echo "✅ $service is healthy"
        return 0
    else
        echo "❌ $service is unhealthy"
        return 1
    fi
}

# 检查各个服务
check_service "TradingAgents" "http://localhost:8501/_stcore/health"
check_service "Redis" "http://localhost:6379"
check_service "MongoDB" "http://localhost:27017"
check_service "Nginx" "http://localhost/health"

# 检查磁盘空间
DISK_USAGE=$(df / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ $DISK_USAGE -gt 80 ]; then
    echo "⚠️ Disk usage is high: ${DISK_USAGE}%"
else
    echo "✅ Disk usage is normal: ${DISK_USAGE}%"
fi

# 检查内存使用
MEM_USAGE=$(free | awk 'NR==2{printf "%.0f", $3*100/$2}')
if [ $MEM_USAGE -gt 80 ]; then
    echo "⚠️ Memory usage is high: ${MEM_USAGE}%"
else
    echo "✅ Memory usage is normal: ${MEM_USAGE}%"
fi
```

## 维护和更新

### 1. 滚动更新

```bash
#!/bin/bash
# scripts/rolling_update.sh

set -e

NEW_VERSION=$1

if [ -z "$NEW_VERSION" ]; then
    echo "用法: $0 <新版本号>"
    exit 1
fi

# 拉取新镜像
echo "拉取新镜像..."
docker pull tradingagents-cn:$NEW_VERSION

# 逐个更新实例
for i in 1 2 3; do
    echo "更新实例 $i..."
    
    # 停止旧实例
    docker-compose stop tradingagents-$i
    
    # 更新镜像版本
    sed -i "s/tradingagents-cn:.*/tradingagents-cn:$NEW_VERSION/" docker-compose.yml
    
    # 启动新实例
    docker-compose up -d tradingagents-$i
    
    # 等待健康检查通过
    echo "等待实例 $i 健康检查..."
    sleep 30
    
    # 验证实例状态
    if ! curl -f http://localhost:8501/_stcore/health; then
        echo "实例 $i 健康检查失败，回滚..."
        docker-compose stop tradingagents-$i
        sed -i "s/tradingagents-cn:.*/tradingagents-cn:previous/" docker-compose.yml
        docker-compose up -d tradingagents-$i
        exit 1
    fi
    
    echo "实例 $i 更新成功"
done

echo "滚动更新完成"
```

### 2. 数据迁移

```python
# scripts/migrate_data.py
import os
import pymongo
import redis
from datetime import datetime

def migrate_mongodb():
    """迁移MongoDB数据"""
    old_client = pymongo.MongoClient(os.getenv('OLD_MONGODB_URL'))
    new_client = pymongo.MongoClient(os.getenv('NEW_MONGODB_URL'))
    
    # 迁移数据库
    for db_name in old_client.list_database_names():
        if db_name not in ['admin', 'local', 'config']:
            old_db = old_client[db_name]
            new_db = new_client[db_name]
            
            for collection_name in old_db.list_collection_names():
                print(f"迁移集合: {db_name}.{collection_name}")
                
                old_collection = old_db[collection_name]
                new_collection = new_db[collection_name]
                
                # 批量迁移文档
                batch_size = 1000
                for i, doc in enumerate(old_collection.find()):
                    if i % batch_size == 0 and i > 0:
                        print(f"已迁移 {i} 个文档")
                    
                    new_collection.insert_one(doc)
    
    print("MongoDB迁移完成")

def migrate_redis():
    """迁移Redis数据"""
    old_redis = redis.Redis.from_url(os.getenv('OLD_REDIS_URL'))
    new_redis = redis.Redis.from_url(os.getenv('NEW_REDIS_URL'))
    
    # 迁移所有键
    for key in old_redis.scan_iter():
        value = old_redis.get(key)
        ttl = old_redis.ttl(key)
        
        if ttl > 0:
            new_redis.setex(key, ttl, value)
        else:
            new_redis.set(key, value)
    
    print("Redis迁移完成")

if __name__ == "__main__":
    print(f"开始数据迁移: {datetime.now()}")
    migrate_mongodb()
    migrate_redis()
    print(f"数据迁移完成: {datetime.now()}")
```

## 相关文档

- [项目架构文档](../architecture/PROJECT_ARCHITECTURE.md)
- [开发者指南](./DEVELOPER_GUIDE.md)
- [API参考文档](./API_REFERENCE.md)
- [智能体系统设计](../architecture/AGENTS_SYSTEM.md)
- [数据流系统设计](../architecture/DATA_FLOW_SYSTEM.md)
- [用户界面设计](../architecture/USER_INTERFACE.md)

## 总结

本部署指南涵盖了TradingAgents-CN项目的完整部署流程，从本地开发环境到生产环境的各种部署方式。通过遵循本指南，您可以：

1. **快速搭建开发环境**：使用uv、pip或conda快速安装依赖
2. **容器化部署**：使用Docker和Docker Compose进行标准化部署
3. **云平台部署**：在AWS、GCP、Azure等主流云平台上部署
4. **生产环境配置**：实现高可用、负载均衡、监控告警
5. **维护和更新**：进行滚动更新、数据备份恢复

选择适合您需求的部署方式，并根据实际情况调整配置参数。如有问题，请参考故障排除章节或查阅相关文档。