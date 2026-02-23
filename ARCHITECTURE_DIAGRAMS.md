# API Health Monitor - Architecture Diagrams

## 🏗️ System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              INTERNET                                    │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 │ HTTPS (443) / HTTP (80)
                                 │
                    ┌────────────▼────────────┐
                    │  Application Load       │
                    │  Balancer (ALB)         │
                    │  - Public Subnets       │
                    │  - Multi-AZ             │
                    └────────────┬────────────┘
                                 │
                    ┌────────────┴────────────┐
                    │                         │
         ┌──────────▼──────────┐   ┌─────────▼──────────┐
         │  EC2 Instance 1     │   │  EC2 Instance 2    │
         │  - FastAPI App      │   │  - FastAPI App     │
         │  - Background Worker│   │  - Background Worker│
         │  - Private Subnet   │   │  - Private Subnet  │
         │  - AZ: ap-south-1a  │   │  - AZ: ap-south-1b │
         └──────────┬──────────┘   └─────────┬──────────┘
                    │                         │
                    └────────────┬────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │  RDS PostgreSQL         │
                    │  - Multi-AZ             │
                    │  - Private Subnets      │
                    │  - Automated Backups    │
                    └─────────────────────────┘
```

## 🌐 Network Architecture (FIXED)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         VPC (10.0.0.0/16)                                │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │                      PUBLIC SUBNETS                              │   │
│  │                                                                   │   │
│  │  ┌──────────────────────┐      ┌──────────────────────┐        │   │
│  │  │  Public Subnet 1     │      │  Public Subnet 2     │        │   │
│  │  │  10.0.0.0/24         │      │  10.0.1.0/24         │        │   │
│  │  │  AZ: ap-south-1a     │      │  AZ: ap-south-1b     │        │   │
│  │  │                      │      │                      │        │   │
│  │  │  ┌────────────┐      │      │  ┌────────────┐     │        │   │
│  │  │  │    ALB     │      │      │  │    ALB     │     │        │   │
│  │  │  └────────────┘      │      │  └────────────┘     │        │   │
│  │  │  ┌────────────┐      │      │                      │        │   │
│  │  │  │ NAT Gateway│      │      │                      │        │   │
│  │  │  └────────────┘      │      │                      │        │   │
│  │  └──────────────────────┘      └──────────────────────┘        │   │
│  │           │                              │                      │   │
│  │           │ Public Route Table           │                      │   │
│  │           │ 0.0.0.0/0 → IGW             │                      │   │
│  │           │                              │                      │   │
│  └───────────┼──────────────────────────────┼──────────────────────┘   │
│              │                              │                           │
│              │ Internet Gateway (IGW)       │                           │
│              │                              │                           │
│  ┌───────────┼──────────────────────────────┼──────────────────────┐   │
│  │           │                              │                       │   │
│  │           │ Private Route Table (FIXED!) │                       │   │
│  │           │ 0.0.0.0/0 → NAT Gateway     │                       │   │
│  │           │                              │                       │   │
│  │  ┌────────▼──────────────┐      ┌───────▼──────────────┐       │   │
│  │  │  Private Subnet 1     │      │  Private Subnet 2    │       │   │
│  │  │  10.0.2.0/24          │      │  10.0.3.0/24         │       │   │
│  │  │  AZ: ap-south-1a      │      │  AZ: ap-south-1b     │       │   │
│  │  │                       │      │                      │       │   │
│  │  │  ┌────────────┐       │      │  ┌────────────┐     │       │   │
│  │  │  │  EC2 (API) │       │      │  │  EC2 (API) │     │       │   │
│  │  │  └────────────┘       │      │  └────────────┘     │       │   │
│  │  │  ┌────────────┐       │      │  ┌────────────┐     │       │   │
│  │  │  │    RDS     │       │      │  │ RDS Standby│     │       │   │
│  │  │  │  (Primary) │       │      │  │            │     │       │   │
│  │  │  └────────────┘       │      │  └────────────┘     │       │   │
│  │  └───────────────────────┘      └──────────────────────┘       │   │
│  │                      PRIVATE SUBNETS                            │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                                                           │
└─────────────────────────────────────────────────────────────────────────┘
```

## 🔄 Application Flow

```
┌──────────┐
│  User    │
└────┬─────┘
     │
     │ 1. HTTP Request
     │
┌────▼─────────────────────────────────────────────────────────────┐
│                    Application Load Balancer                      │
│  - Receives requests on port 80                                   │
│  - Distributes traffic across EC2 instances                       │
│  - Health checks: /healthz every 30s                              │
└────┬──────────────────────────────────────────────────────────────┘
     │
     │ 2. Forward to EC2
     │
┌────▼─────────────────────────────────────────────────────────────┐
│                    EC2 Instance (FastAPI)                         │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │  FastAPI Application (Port 8000)                           │  │
│  │  - API Endpoints: /monitors, /health-checks, /system      │  │
│  │  - Swagger UI: /docs                                       │  │
│  │  - ReDoc: /redoc                                           │  │
│  └────┬───────────────────────────────────────────────────────┘  │
│       │                                                            │
│  ┌────▼───────────────────────────────────────────────────────┐  │
│  │  Background Worker (Separate Process)                      │  │
│  │  - Polls database every 30s                                │  │
│  │  - Checks monitors due for health check                    │  │
│  │  - Sends HTTP requests to monitored APIs                   │  │
│  │  - Saves results to database                               │  │
│  │  - Sends notifications on state changes                    │  │
│  └────┬───────────────────────────────────────────────────────┘  │
└───────┼────────────────────────────────────────────────────────────┘
        │
        │ 3. Database Operations
        │
┌───────▼────────────────────────────────────────────────────────────┐
│                    RDS PostgreSQL                                   │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  Tables:                                                     │  │
│  │  - monitors (API endpoint configurations)                   │  │
│  │  - health_check_results (historical check data)             │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

## 🔔 Notification Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Background Worker                                 │
│                                                                      │
│  1. Check API Endpoint                                              │
│     ┌────────────────────────────────────────────────────┐         │
│     │  check_endpoint(monitor)                           │         │
│     │  - Send HTTP request                               │         │
│     │  - Measure response time                           │         │
│     │  - Validate status code                            │         │
│     │  - Check response body (optional)                  │         │
│     └────────────┬───────────────────────────────────────┘         │
│                  │                                                   │
│  2. Detect State Change                                             │
│     ┌────────────▼───────────────────────────────────────┐         │
│     │  old_status: "healthy"                             │         │
│     │  new_status: "unhealthy"                           │         │
│     │  State changed? YES                                │         │
│     └────────────┬───────────────────────────────────────┘         │
│                  │                                                   │
│  3. Send Notification                                               │
│     ┌────────────▼───────────────────────────────────────┐         │
│     │  notification_service.send_state_change()          │         │
│     │  - Build formatted message                         │         │
│     │  - Include monitor details                         │         │
│     │  - Include error information                       │         │
│     └────────────┬───────────────────────────────────────┘         │
└──────────────────┼──────────────────────────────────────────────────┘
                   │
                   │ 4. Publish to SNS
                   │
┌──────────────────▼──────────────────────────────────────────────────┐
│                    AWS SNS Topic                                     │
│  - Topic: api-health-monitor-alerts                                 │
│  - Subscribers: Email addresses                                     │
└──────────────────┬──────────────────────────────────────────────────┘
                   │
                   │ 5. Deliver Email
                   │
┌──────────────────▼──────────────────────────────────────────────────┐
│                    User Email                                        │
│  Subject: 🚨 Alert: API Name is UNHEALTHY                           │
│  Body:                                                               │
│    Monitor: API Name                                                │
│    Endpoint: https://api.example.com                                │
│    Status: HEALTHY → UNHEALTHY                                      │
│    Status Code: 500                                                 │
│    Response Time: N/A                                               │
│    Error: Connection error                                          │
└──────────────────────────────────────────────────────────────────────┘
```

## 🔄 Health Check Cycle

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Worker Main Loop (Infinite)                       │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              │ Every 30 seconds
                              │
                    ┌─────────▼─────────┐
                    │  Get monitors due │
                    │  for checking     │
                    └─────────┬─────────┘
                              │
                    ┌─────────▼─────────┐
                    │  Found monitors?  │
                    └─────────┬─────────┘
                              │
                    ┌─────────▼─────────┐
                    │  For each monitor │
                    └─────────┬─────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
┌───────▼────────┐  ┌─────────▼────────┐  ┌────────▼───────┐
│  Monitor 1     │  │  Monitor 2       │  │  Monitor 3     │
│  check_interval│  │  check_interval  │  │  check_interval│
│  = 60s         │  │  = 120s          │  │  = 300s        │
└───────┬────────┘  └─────────┬────────┘  └────────┬───────┘
        │                     │                     │
        │ Send HTTP Request   │                     │
        │                     │                     │
┌───────▼────────┐  ┌─────────▼────────┐  ┌────────▼───────┐
│  Response      │  │  Response        │  │  Response      │
│  200 OK        │  │  500 Error       │  │  Timeout       │
│  150ms         │  │  N/A             │  │  N/A           │
└───────┬────────┘  └─────────┬────────┘  └────────┬───────┘
        │                     │                     │
        │ Status: healthy     │ Status: unhealthy   │ Status: unhealthy
        │                     │                     │
┌───────▼────────┐  ┌─────────▼────────┐  ┌────────▼───────┐
│  Save to DB    │  │  Save to DB      │  │  Save to DB    │
│  Update monitor│  │  Update monitor  │  │  Update monitor│
└───────┬────────┘  └─────────┬────────┘  └────────┬───────┘
        │                     │                     │
        │ No change           │ State changed!      │ State changed!
        │                     │                     │
        │                     │ Send notification   │ Send notification
        │                     │                     │
        └─────────────────────┴─────────────────────┘
                              │
                    ┌─────────▼─────────┐
                    │  Sleep 30 seconds │
                    └─────────┬─────────┘
                              │
                              │ Loop back to start
                              │
                    ┌─────────▼─────────┐
                    │  Repeat forever   │
                    └───────────────────┘
```

## 🗄️ Database Schema

```
┌─────────────────────────────────────────────────────────────────────┐
│                         monitors                                     │
├─────────────────────────────────────────────────────────────────────┤
│  id                      VARCHAR(36)  PRIMARY KEY                   │
│  name                    VARCHAR(255) NOT NULL                      │
│  endpoint_url            TEXT         NOT NULL                      │
│  http_method             VARCHAR(10)  DEFAULT 'GET'                 │
│  check_interval          INTEGER      DEFAULT 60                    │
│  timeout                 INTEGER      DEFAULT 10                    │
│  expected_status_code    INTEGER      DEFAULT 200                   │
│  expected_response_body  TEXT         NULL                          │
│  headers                 TEXT         NULL                          │
│  user_email              VARCHAR(255) NOT NULL                      │
│  is_active               BOOLEAN      DEFAULT TRUE                  │
│  current_status          VARCHAR(20)  DEFAULT 'unknown'             │
│  last_check_at           TIMESTAMP    NULL                          │
│  consecutive_failures    INTEGER      DEFAULT 0                     │
│  created_at              TIMESTAMP    DEFAULT NOW()                 │
│  updated_at              TIMESTAMP    DEFAULT NOW()                 │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              │ 1:N relationship
                              │
┌─────────────────────────────▼───────────────────────────────────────┐
│                    health_check_results                              │
├─────────────────────────────────────────────────────────────────────┤
│  id                VARCHAR(36)  PRIMARY KEY                         │
│  monitor_id        VARCHAR(36)  FOREIGN KEY → monitors.id           │
│  status            VARCHAR(20)  NOT NULL                            │
│  status_code       INTEGER      NULL                                │
│  response_time_ms  FLOAT        NULL                                │
│  error_message     TEXT         NULL                                │
│  checked_at        TIMESTAMP    DEFAULT NOW()                       │
└─────────────────────────────────────────────────────────────────────┘

Indexes:
- monitors.is_active (for quick filtering of active monitors)
- monitors.last_check_at (for finding monitors due for check)
- health_check_results.monitor_id (for quick lookup of check history)
- health_check_results.checked_at (for time-based queries)
```

## 🔐 Security Groups

```
┌─────────────────────────────────────────────────────────────────────┐
│                    ALB Security Group                                │
├─────────────────────────────────────────────────────────────────────┤
│  Inbound:                                                            │
│    - Port 80 (HTTP) from 0.0.0.0/0                                  │
│    - Port 443 (HTTPS) from 0.0.0.0/0 [TODO]                        │
│  Outbound:                                                           │
│    - All traffic to 0.0.0.0/0                                       │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              │ Allows traffic to
                              │
┌─────────────────────────────▼───────────────────────────────────────┐
│                    EC2 Security Group                                │
├─────────────────────────────────────────────────────────────────────┤
│  Inbound:                                                            │
│    - Port 80 from ALB Security Group                                │
│  Outbound:                                                           │
│    - All traffic to 0.0.0.0/0                                       │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              │ Allows traffic to
                              │
┌─────────────────────────────▼───────────────────────────────────────┐
│                    RDS Security Group                                │
├─────────────────────────────────────────────────────────────────────┤
│  Inbound:                                                            │
│    - Port 5432 (PostgreSQL) from EC2 Security Group                 │
│  Outbound:                                                           │
│    - All traffic to 0.0.0.0/0                                       │
└─────────────────────────────────────────────────────────────────────┘
```

## 📊 Traffic Flow (Before vs After Fix)

### ❌ BEFORE FIX (Broken)
```
EC2 Instance (Private Subnet)
    │
    │ Tries to reach internet
    │
    ▼
Default Route Table
    │
    │ No route to internet
    │
    ✗ FAILED - No internet access
```

### ✅ AFTER FIX (Working)
```
EC2 Instance (Private Subnet)
    │
    │ Tries to reach internet
    │
    ▼
Custom Private Route Table
    │
    │ Route: 0.0.0.0/0 → NAT Gateway
    │
    ▼
NAT Gateway (Public Subnet)
    │
    │ Translates private IP to public IP
    │
    ▼
Internet Gateway
    │
    │ Routes to internet
    │
    ▼
Internet
    │
    ✓ SUCCESS - Internet access via NAT
```

## 🔄 Auto Scaling Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                    CloudWatch Metrics                                │
│  - CPU Utilization                                                   │
│  - Memory Usage                                                      │
│  - Network Traffic                                                   │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              │ Monitors
                              │
┌─────────────────────────────▼───────────────────────────────────────┐
│                    Auto Scaling Group                                │
│  - Min: 1 instance                                                   │
│  - Max: 2 instances                                                  │
│  - Desired: 1 instance                                               │
│  - Health Check: EC2                                                 │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              │ Manages
                              │
        ┌─────────────────────┴─────────────────────┐
        │                                           │
┌───────▼────────┐                         ┌────────▼───────┐
│  EC2 Instance 1│                         │  EC2 Instance 2│
│  (Always On)   │                         │  (Scale Up)    │
│  AZ: 1a        │                         │  AZ: 1b        │
└────────────────┘                         └────────────────┘

Scaling Triggers:
- Scale Up: CPU > 70% for 5 minutes
- Scale Down: CPU < 30% for 10 minutes
```

## 🎯 Request/Response Flow

```
User Request
    │
    │ POST /monitors/
    │ {
    │   "name": "Google",
    │   "endpoint_url": "https://google.com",
    │   "check_interval": 60
    │ }
    │
    ▼
ALB (Load Balancer)
    │
    │ Forward to healthy EC2
    │
    ▼
FastAPI Application
    │
    │ 1. Validate request (Pydantic)
    │
    ▼
API Endpoint (monitors.py)
    │
    │ 2. Call service layer
    │
    ▼
Monitor Service
    │
    │ 3. Create database record
    │
    ▼
Database (PostgreSQL)
    │
    │ 4. Save monitor
    │
    ▼
Monitor Service
    │
    │ 5. Return created monitor
    │
    ▼
API Endpoint
    │
    │ 6. Format response (Pydantic)
    │
    ▼
FastAPI Application
    │
    │ 7. Return JSON response
    │
    ▼
ALB
    │
    │ 8. Forward to user
    │
    ▼
User
    │
    │ Response: 201 Created
    │ {
    │   "id": "uuid",
    │   "name": "Google",
    │   "current_status": "unknown",
    │   ...
    │ }
```

---

## 📝 Legend

```
┌─────┐
│ Box │  = Component/Service
└─────┘

   │
   ▼     = Data/Traffic Flow

   ✓     = Success/Working

   ✗     = Failure/Not Working

  [TODO] = Feature not yet implemented
```

---

**These diagrams show the complete architecture of your API Health Monitoring System, including the route table fix that ensures proper internet connectivity for EC2 instances in private subnets.**
