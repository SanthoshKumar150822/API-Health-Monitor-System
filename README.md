# API Health Monitoring System

A production-ready system for monitoring HTTP/HTTPS endpoint availability and performance with real-time alerts.

## Features

- Real-time Health Checks - Monitor multiple endpoints with configurable intervals
- Performance Tracking - Track response times and status codes
- Smart Alerts - Email notifications via AWS SNS on state changes
- Historical Data - Store and query health check history
- Docker Ready - Fully containerized with Docker Compose
- AWS Deployment - Infrastructure as Code with Terraform
- Auto Documentation - Interactive Swagger/ReDoc API docs
- Auto Scaling - AWS Auto Scaling Group with Load Balancer and CloudWatch alarms

---

## Prerequisites

### Required Software

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.11+ | Application runtime |
| pip | Latest | Python package manager |
| venv | Built-in | Virtual environment |
| Docker | 20.10+ | Containerization |
| Docker Compose | 2.0+ | Multi-container orchestration |
| Git | 2.30+ | Version control |
| AWS CLI | 2.0+ | AWS infrastructure management |
| Terraform | 1.5+ | Infrastructure as Code |

### Installation Commands

#### Windows
```bash
# Python (download from python.org)
python --version

# Docker Desktop (download from docker.com)
docker --version
docker-compose --version

# Git (download from git-scm.com)
git --version

# AWS CLI
msiexec.exe /i https://awscli.amazonaws.com/AWSCLIV2.msi

# Terraform (download from terraform.io)
terraform --version
```

#### Linux/macOS
```bash
# Python
sudo apt install python3.11 python3-pip python3-venv  # Ubuntu/Debian
brew install python@3.11                               # macOS

# Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Docker Compose
sudo apt install docker-compose-plugin  # Ubuntu/Debian
brew install docker-compose             # macOS

# Git
sudo apt install git  # Ubuntu/Debian
brew install git      # macOS

# AWS CLI
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install

# Terraform
wget https://releases.hashicorp.com/terraform/1.6.0/terraform_1.6.0_linux_amd64.zip
unzip terraform_1.6.0_linux_amd64.zip
sudo mv terraform /usr/local/bin/
```

---

## Phase 1: Local Development with FastAPI

### Step 1: Clone Repository
```bash
git clone <repository-url>
cd api-health-monitor
```

### Step 2: Create Virtual Environment
```bash
# Create venv
python -m venv venv

# Activate venv
# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment
```bash
# Copy example env file
cp .env.example .env

# Edit .env with your settings
# Windows
notepad .env

# Linux/macOS
nano .env
```

Example `.env`:
```env
DB_USER=postgres
DB_PASSWORD=postgres123
DB_HOST=localhost
DB_PORT=5433
DB_NAME=api_monitor
DATABASE_URL=postgresql://postgres:postgres123@localhost:5433/api_monitor
DEBUG=True
WORKER_POLL_INTERVAL=10
```

### Step 5: Run FastAPI Locally (Optional)
```bash
# Start PostgreSQL separately
docker run -d \
  --name postgres_dev \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres123 \
  -e POSTGRES_DB=api_monitor \
  -p 5433:5432 \
  postgres:15-alpine

# Run FastAPI
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Access API
# http://localhost:8000/docs
```

---

## Phase 2: Docker Compose (Local Testing)

### Step 1: Build and Start Containers
```bash
# Build and start all services
docker-compose up --build

# Or run in detached mode
docker-compose up -d --build
```

Expected Output:
```
Container api_monitor_db      Started
Container api_monitor_api     Started
Container api_monitor_worker  Started
```

### Step 2: Verify Containers
```bash
docker-compose ps
```

Expected Output:
```
NAME                  STATUS    PORTS
api_monitor_db        running   0.0.0.0:5433->5432/tcp
api_monitor_api       running   0.0.0.0:8000->8000/tcp
api_monitor_worker    running
```

### Step 3: Initialize Database
```bash
# Add sample monitors
docker-compose exec api python app/scripts/init_db.py
```

Expected Output:
```
Creating database tables...
Tables created
Added 3 sample monitors
```

### Step 4: Test API in Browser
Open: http://localhost:8000/docs

Try these endpoints:
- `GET /monitors/` → See 3 sample monitors
- `GET /system/stats` → See statistics (3 monitors)
- `POST /monitors/` → Add your own monitor

### Step 5: Watch Worker Logs
```bash
docker-compose logs -f worker
```

Expected Output:
```
Checking: Google Health Check
Google Health Check: healthy (200ms)
Checking: GitHub API
GitHub API: healthy (189ms)
```

### Step 6: Test State Change (Break an API)
Create a monitor that will fail:
```bash
curl -X POST http://localhost:8000/monitors/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Broken API",
    "endpoint_url": "https://httpbin.org/status/500",
    "check_interval": 30,
    "expected_status_code": 200,
    "user_email": "test@example.com"
  }'
```

Watch logs:
```bash
docker-compose logs -f worker
```

Expected Output:
```
Checking: Broken API
State change: Broken API unknown → unhealthy
Broken API: unhealthy
Would send notification: Alert: Broken API is UNHEALTHY
```

### Step 7: Stop Containers
```bash
# Stop containers
docker-compose down

# Stop and remove volumes (fresh start)
docker-compose down -v
```

---

## Phase 3: Build and Push Docker Image

### Step 1: Build Docker Image
```bash
# Build with latest tag
docker build -t psanthoshkumar150822/api-health-monitor:latest .

# Also tag with version for backup
docker tag psanthoshkumar150822/api-health-monitor:latest psanthoshkumar150822/api-health-monitor:v1
```

### Step 2: Test Image Locally
```bash
# Run container from built image
docker run -d \
  --name test_api \
  -p 8000:8000 \
  --env-file .env \
  psanthoshkumar150822/api-health-monitor:v1

# Check logs
docker logs test_api

# Stop and remove
docker stop test_api && docker rm test_api
```

### Step 3: Login to Docker Hub
```bash
docker login
# Enter username: psanthoshkumar150822
# Enter password: <your-docker-hub-token>
```

### Step 4: Push to Docker Hub
```bash
# Push latest tag (always use this)
docker push psanthoshkumar150822/api-health-monitor:latest

# Also push version tag for backup
docker push psanthoshkumar150822/api-health-monitor:v1
```

### Step 5: Verify Image
```bash
# Pull image on different machine
docker pull psanthoshkumar150822/api-health-monitor:v1

# Run pulled image
docker run -d \
  --name verify_api \
  -p 8000:8000 \
  --env-file .env \
  psanthoshkumar150822/api-health-monitor:v1

# Test
curl http://localhost:8000/healthz
```

---

## Phase 4: AWS Configuration

### Step 1: Create IAM User
1. Login to AWS Console as Root User
2. Navigate to IAM → Users → Create User
3. Username: `terraform-user`
4. Attach policies:
   - `AmazonEC2FullAccess`
   - `AmazonRDSFullAccess`
   - `AmazonVPCFullAccess`
   - `AmazonSNSFullAccess`
   - `SecretsManagerReadWrite`
   - `IAMFullAccess`
5. Create Access Key → Download credentials

### Step 2: Configure AWS CLI
```bash
aws configure
```

Enter credentials:
```
AWS Access Key ID: AKIA****************
AWS Secret Access Key: ****************************************
Default region name: us-east-1
Default output format: json
```

### Step 3: Verify Configuration
```bash
# Test AWS CLI
aws sts get-caller-identity

# Expected output
{
  "UserId": "AIDA****************",
  "Account": "123456789012",
  "Arn": "arn:aws:iam::123456789012:user/terraform-user"
}
```

---

## Phase 5: Terraform Deployment

### Step 1: Navigate to Terraform Directory
```bash
cd terraform
```

### Step 2: Create terraform.tfvars
```bash
# Create tfvars file
cat > terraform.tfvars << EOF
alert_email       = "your-email@example.com"
docker_image      = "psanthoshkumar150822/api-health-monitor:latest"
instance_type     = "t3.small"
db_username       = "postgres"
db_password       = "YourSecurePassword123!"
EOF
```

### Step 3: Initialize Terraform
```bash
terraform init
```

Expected Output:
```
Initializing modules...
Initializing provider plugins...
- Finding latest version of hashicorp/aws...
- Installing hashicorp/aws v5.x.x...

Terraform has been successfully initialized!
```

### Step 4: Plan Infrastructure
```bash
terraform plan -var-file=terraform.tfvars
```

Review output:
```
Plan: 25 to add, 0 to change, 0 to destroy.

Changes to Outputs:
  + alb_dns_name = (known after apply)
  + db_endpoint  = (known after apply)
```

### Step 5: Apply Infrastructure
```bash
terraform apply -var-file=terraform.tfvars -auto-approve
```

Wait 10-15 minutes for resources to provision.

### Step 6: Get Outputs
```bash
terraform output
```

Expected Output:
```
alb_dns_name = "api-monitor-alb-123456789.us-east-1.elb.amazonaws.com"
db_endpoint  = "api-monitor-db.abc123.us-east-1.rds.amazonaws.com:5432"
asg_name     = "api-monitor-asg"
```

### Step 7: Test Deployment
```bash
# Get ALB DNS
ALB_DNS=$(terraform output -raw alb_dns_name)

# Test health endpoint
curl http://$ALB_DNS/healthz

# Expected: {"status":"healthy"}

# Test API docs
echo "Open: http://$ALB_DNS/docs"
```

### Step 8: Destroy Infrastructure (When Done)
```bash
terraform destroy -var-file=terraform.tfvars -auto-approve
```

---

## Quick Test Checklist

### Local Testing
```bash
Containers running?          → docker-compose ps
API accessible?              → http://localhost:8000/docs
Database has monitors?       → GET /monitors/
Worker checking monitors?    → docker-compose logs -f worker
State changes detected?      → Create failing monitor
Notifications triggered?     → Check worker logs
```

### AWS Testing
```bash
Terraform applied?           → terraform output
ALB accessible?              → curl http://<ALB_DNS>/healthz
EC2 instances running?       → aws ec2 describe-instances
RDS database available?      → aws rds describe-db-instances
SNS topic created?           → aws sns list-topics
```

---

## API Endpoints

### Monitor Management
```bash
# Create monitor
POST /monitors/
{
  "name": "Google Health Check",
  "endpoint_url": "https://www.google.com",
  "check_interval": 60,
  "expected_status_code": 200,
  "user_email": "admin@example.com"
}

# List monitors
GET /monitors/?skip=0&limit=100

# Get monitor
GET /monitors/{monitor_id}

# Update monitor
PUT /monitors/{monitor_id}

# Delete monitor
DELETE /monitors/{monitor_id}
```

### Health Checks
```bash
# Get check history
GET /health-checks/{monitor_id}?skip=0&limit=100
```

### System
```bash
# System statistics
GET /system/stats

# Health check
GET /healthz

# API info
GET /
```

---

## Project Structure

```
api-health-monitor/
├── app/
│   ├── api/
│   │   └── endpoints/          # API route handlers
│   ├── database/               # Database config
│   ├── models/                 # SQLAlchemy models
│   ├── schemas/                # Pydantic schemas
│   ├── services/               # Business logic
│   ├── utils/                  # Helper functions
│   ├── worker/                 # Background worker
│   ├── config.py               # App configuration
│   └── main.py                 # FastAPI app
├── terraform/
│   ├── modules/
│   │   ├── compute/            # EC2, ASG, ALB
│   │   ├── database/           # RDS PostgreSQL
│   │   ├── networking/         # VPC, Subnets
│   │   └── notifications/      # SNS
│   ├── main.tf                 # Root module
│   ├── variables.tf            # Input variables
│   └── outputs.tf              # Output values
├── .env                        # Environment variables
├── .env.example                # Example env file
├── docker-compose.yml          # Local development
├── Dockerfile                  # Container image
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

---

## Environment Variables

```env
# Database
DB_USER=postgres
DB_PASSWORD=your_secure_password
DB_HOST=localhost
DB_PORT=5433
DB_NAME=api_monitor
DATABASE_URL=postgresql://user:pass@host:port/db

# Application
DEBUG=False
WORKER_POLL_INTERVAL=10
APP_NAME=API Health Monitor
APP_VERSION=1.0.0

# AWS (optional for local)
AWS_REGION=us-east-1
```

---

## Troubleshooting

### Docker Issues
```bash
# Container won't start
docker-compose logs api
docker-compose logs worker

# Database connection failed
docker-compose exec db psql -U postgres -d api_monitor

# Reset everything
docker-compose down -v
docker system prune -a
```

### Terraform Issues
```bash
# State locked
terraform force-unlock <lock-id>

# Resource already exists
terraform import <resource> <id>

# Refresh state
terraform refresh -var-file=terraform.tfvars
```

### AWS Issues
```bash
# Check EC2 instances
aws ec2 describe-instances --filters "Name=tag:Name,Values=api-monitor-*"

# Check RDS status
aws rds describe-db-instances --db-instance-identifier api-monitor-db

# Check ALB health
aws elbv2 describe-target-health --target-group-arn <arn>
```

---

## Performance Considerations

- Check Interval: Minimum 30s to avoid rate limiting
- Timeout: Default 10s, adjust based on endpoint
- Concurrent Checks: Worker processes monitors sequentially
- Database: Indexes on `is_active`, `monitor_id`, `checked_at`
- Scaling: Auto-scales based on CPU (70% threshold)

## Auto Scaling Behavior

**Normal Operation:** 1 instance runs when CPU < 70%

**Scale UP:** CPU > 70% for 10 min → Launch 2nd instance → ALB distributes traffic

**Scale DOWN:** CPU < 30% for 10 min → Terminate 2nd instance → Back to 1 instance

**CloudWatch Alarms:** `high-cpu` (>70%) and `low-cpu` (<30%) trigger scaling

**Instance Launch:** ASG → Install Docker → Pull `latest` image → Run container → Health check → Receive traffic

## Docker Image Versioning

**Using `latest` tag:** ASG always pulls newest version automatically

```bash
# Build and push
docker build -t psanthoshkumar150822/api-health-monitor:latest .
docker push psanthoshkumar150822/api-health-monitor:latest

# Best practice: Also tag with version
docker tag psanthoshkumar150822/api-health-monitor:latest psanthoshkumar150822/api-health-monitor:v2
docker push psanthoshkumar150822/api-health-monitor:v2
```

---

## Security Best Practices

- Store credentials in AWS Secrets Manager
- Use environment variables (never hardcode)
- RDS in private subnet (no public access)
- Security groups with least privilege
- Enable HTTPS on ALB (add ACM certificate)
- Implement API authentication (JWT recommended)
- Enable RDS encryption at rest
- Regular security updates

---

## Monitoring & Alerts

### Application Metrics
- Total monitors
- Active monitors
- Healthy/Unhealthy count
- Average response time
- Check success rate

### Infrastructure Metrics
- EC2 CPU/Memory usage
- RDS connections/CPU
- ALB request count/latency
- Network throughput

### Alerts
- State change notifications (SNS)
- Infrastructure alarms (CloudWatch)
- Error rate thresholds
- Resource utilization

---

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## Acknowledgments

- FastAPI for the excellent framework
- PostgreSQL for reliable database
- AWS for cloud infrastructure
- Docker for containerization
- Terraform for IaC

---

Built by Santhosh Kumar P
