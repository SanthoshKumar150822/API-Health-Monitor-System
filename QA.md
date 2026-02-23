# API Health Monitor - Q&A Documentation

## Table of Contents
1. [Endpoints Folder](#endpoints-folder)
2. [Database Folder](#database-folder)
3. [Models Folder](#models-folder)
4. [Schemas Folder](#schemas-folder)
5. [Scripts Folder](#scripts-folder)
6. [Services Folder](#services-folder)
7. [Utils Folder](#utils-folder)
8. [Worker Folder](#worker-folder)
9. [API Status Codes](#api-status-codes)
10. [Monitoring & Performance](#monitoring-performance)

---

## Endpoints Folder

### Q: What is each file in the endpoints folder used for?

**A: There are 4 files in `app/api/endpoints/`:**

**1. health.py**
- **Purpose**: Retrieves health check history for monitored APIs
- **Endpoint**: `GET /health-checks/{monitor_id}`
- **Functionality**: Fetches recent 50 health check history logs (by default) for a specific monitor ID, ordered by most recent first

**2. monitors.py**
- **Purpose**: Full CRUD operations for API monitors
- **Endpoints**:
  - `POST /monitors/` - Create new monitor
  - `GET /monitors/` - List all monitors (with optional filtering by user email)
  - `GET /monitors/{monitor_id}` - Get specific monitor details
  - `PUT /monitors/{monitor_id}` - Update monitor configuration
  - `DELETE /monitors/{monitor_id}` - Delete a monitor
  - `GET /monitors/{monitor_id}/status` - Get current health status of a monitor

**3. system.py**
- **Purpose**: System-level operations and statistics
- **Endpoints**:
  - `GET /system/stats` - Get overall system statistics (total monitors, active/healthy/unhealthy counts, total checks performed)
  - `POST /system/notifications/test` - Send test notification to verify email configuration

**4. __init__.py**
- **Purpose**: Package initialization file (currently empty)

**Summary**: monitors.py manages the monitors themselves, health.py retrieves their check history, and system.py provides system-wide stats and utilities.

---

### Q: Does health.py fetch the most recent 50 health check history logs for a particular monitor ID?

**A:** Yes, exactly! The health.py endpoint fetches the **most recent 50 health check history logs** (by default) for a specific monitor ID, ordered by most recent first.

---

### Q: Is POST /system/notifications/test for local testing? Is real-time notification sending implemented?

**A:** 

**Test Notification (`POST /system/notifications/test`):**
- **Purpose**: Manual testing endpoint to verify SNS/email configuration is working
- **Use case**: For developers/admins to test if AWS SNS is properly configured
- **Trigger**: Manual API call

**Real-time Notifications (Already Implemented):**
- **Location**: `app/worker/main.py` (line 65-69)
- **Trigger**: Automatically sent when monitor status **changes** (healthy ↔ unhealthy)
- **Implementation**: 
  ```python
  if old_status != new_status and old_status != "unknown":
      notification_service.send_state_change_notification(
          monitor, old_status, new_status, result
      )
  ```
- **Channels**: 
  - AWS SNS (if configured with `SNS_TOPIC_ARN`)
  - Console logs (fallback for local development)

**Yes, real-time notifications are fully implemented!** They automatically trigger when a monitor's health status changes during the background worker's periodic checks.

---

## Database Folder

### Q: Explain the database folder

**A: The database/ folder handles all database connection and configuration using SQLAlchemy ORM.**

**Files:**

**1. base.py**
- Creates the base class for all database models
- `Base = declarative_base()`
- All models (Monitor, HealthCheckResult) inherit from this Base
- Provides ORM functionality to map Python classes to database tables

**2. session.py**
- Manages database connections and sessions

**Key components:**
- **`engine`**: The actual database connection
  - Uses `DATABASE_URL` from settings (PostgreSQL connection string)
  - `pool_pre_ping=True`: Checks if connection is alive before using it
  - `echo=settings.DEBUG`: Logs SQL queries when in debug mode

- **`SessionLocal`**: Factory for creating database sessions
  - `autocommit=False`: Manual transaction control
  - `autoflush=False`: Manual flush control
  - `bind=engine`: Connects to the database engine

- **`get_db()`**: Dependency function for FastAPI endpoints
  - Creates a new database session
  - Yields it to the endpoint (using Python generator)
  - Automatically closes the session after use (in `finally` block)
  - Ensures proper cleanup even if errors occur

**3. __init__.py**
- Makes the folder a Python package (currently empty)

**How it works:**
```
API Request → Depends(get_db) → Opens DB session → Execute query → Close session
```

This ensures:
- No connection leaks
- Proper transaction management
- Thread-safe database access
- Clean separation of concerns

---

## Models Folder

### Q: Explain the models folder

**A: The models/ folder contains SQLAlchemy ORM models that define your database tables and their structure.**

**Files:**

**1. monitor.py**
- Defines the `monitors` table - stores API endpoint configurations

**Key fields:**
- **Identity**: id, name, endpoint_url
- **Check Configuration**: http_method, check_interval, timeout, expected_status_code, expected_response_body, headers
- **User & Status**: user_email, is_active, current_status, last_check_at, consecutive_failures
- **Timestamps**: created_at, updated_at

**2. health_check.py**
- Defines the `health_check_results` table - stores historical check results

**Key fields:**
- id, monitor_id (foreign key), status, status_code, response_time_ms, error_message, checked_at

**Relationship:**
- Each monitor can have many health check results (one-to-many)
- When a monitor is deleted, all its health check results are automatically deleted (CASCADE)

**Database Schema:**
```
monitors (1) ----< (many) health_check_results
```

**Why separate tables:**
- `monitors`: Configuration data (changes rarely)
- `health_check_results`: Time-series data (grows continuously)
- Keeps queries efficient and data organized

---

### Q: Worker checks the endpoint every 60s → New row in health_check_results table. Will this make the API weak?

**A:** No, it won't make the API weak because the worker runs as a **separate background process** independent of the API server. The database writes happen asynchronously and don't block or slow down API requests - they're completely isolated operations.

**Think of it like two separate people doing different jobs:**

**Person 1 (API Server):**
- Handles user requests (create monitor, view history, etc.)
- Responds to users quickly
- Runs on its own

**Person 2 (Background Worker):**
- Checks endpoints every 60 seconds
- Writes results to database
- Runs separately, doesn't interrupt Person 1

They're **completely separate processes** - like two different programs running at the same time. The only shared resource is the database, and PostgreSQL handles multiple connections efficiently.

---

### Q: You mean it will fetch recent 50 health check history logs for a particular monitor id by sending requests every 60 seconds. Will this make the API which we are going to test weaker or throttle?

**A:** **Yes, you're right** - sending requests every 60 seconds does add load to the target API, but it's **minimal impact** (1 request per minute is very light).

**If the target API has rate limiting**, you can increase the `check_interval` to 300s (5 mins) or 600s (10 mins) to reduce frequency.

**This is standard practice** for health monitoring tools (Pingdom, UptimeRobot, etc.) - they all send periodic requests, and most APIs can easily handle this low-frequency traffic.

**To avoid throttling**, use longer intervals for production APIs or monitor dedicated health check endpoints (like `/health` or `/ping`) that are designed for this purpose and excluded from rate limits.

---

### Q: Is API healthy or unhealthy based on response code or anything else?

**A:** Based on your code, the API health is determined by **multiple factors:**

**Health Check Criteria:**

1. **Response Status Code** (Primary)
   - Checks if `response.status_code == expected_status_code` (default: 200)
   - If it doesn't match → **Unhealthy**

2. **Response Body Content** (Optional)
   - If `expected_response_body` is set, it checks if that text exists in the response
   - If expected text is missing → **Unhealthy**

3. **Timeout**
   - If request takes longer than `timeout` seconds (default: 10s) → **Unhealthy**
   - Error: "Timeout after 10s"

4. **Connection Errors**
   - If the API is unreachable (DNS failure, network issues, server down) → **Unhealthy**
   - Error: "Connection error"

5. **Other Exceptions**
   - Any other errors during the request → **Unhealthy**

**Summary:**
- **Healthy** = Status code matches + Response body matches (if specified) + No timeout + No errors
- **Unhealthy** = Any of the above conditions fail

---

### Q: Timeout - this means user taking long time to send a request. What is this error code?

**A:** No, you've got it backwards!

**Timeout means**: The **target API (server being monitored)** is taking too long to **respond**, not the user sending the request.

**Here's what happens:**
1. Your monitoring system sends a request to the target API (e.g., `https://api.example.com/health`)
2. Waits for a response with a 10-second limit
3. If the target API doesn't respond within 10 seconds → Timeout error

**Why this happens:**
- Target API server is overloaded/slow
- Database queries taking too long on their end
- Network issues between your monitor and their server
- Their server is struggling or about to crash

**Think of it like:** You call someone on the phone. If they don't pick up within 10 seconds (or the call keeps ringing), you hang up and mark them as "unavailable" - that's a timeout. It's **their response time**, not your dialing time.

---

## Schemas Folder

### Q: Explain the schemas folder

**A: The schemas/ folder contains Pydantic models for data validation and serialization (API request/response formatting).**

**Key Difference: Models vs Schemas**

| models/ (SQLAlchemy) | schemas/ (Pydantic) |
|----------------------|---------------------|
| Database table structure | API data validation |
| How data is stored | How data is sent/received |
| ORM objects | JSON serialization |

**Files:**

**1. monitor.py**
- **MonitorBase**: Base schema with common fields and validation rules
- **MonitorCreate**: Used when creating a new monitor (POST /monitors/)
- **MonitorUpdate**: Used when updating a monitor (PUT /monitors/{id}) - all fields optional
- **MonitorResponse**: Used when returning monitor data to user
- **MonitorStatusResponse**: Lightweight response for status checks

**2. health_check.py**
- **HealthCheckResponse**: Used when returning health check history
- Contains check result (status, status_code, response_time), error details, timestamp

**How They Work Together:**
```
User Request (JSON)
    ↓
Pydantic Schema (validates)
    ↓
SQLAlchemy Model (saves to DB)
    ↓
SQLAlchemy Model (reads from DB)
    ↓
Pydantic Schema (converts to JSON)
    ↓
API Response (JSON)
```

**Why Use Schemas?**
- ✅ Automatic validation
- ✅ Type safety
- ✅ Auto-generated API docs
- ✅ Separation of concerns
- ✅ Security - only expose fields you want users to see

---

## Scripts Folder

### Q: Explain the scripts folder

**A: The scripts/ folder contains utility scripts for development, testing, and database setup.**

**Files:**

**1. init_db.py**
- **Purpose**: Initialize the database with tables and sample data
- **What it does**:
  1. Creates all database tables using SQLAlchemy models
  2. Checks if data already exists (prevents duplicate initialization)
  3. Adds 3 sample monitors for testing (Google, GitHub API, JSONPlaceholder)
- **When to use**: First time setup, resetting database with fresh test data
- **How to run**: `python -m app.scripts.init_db`

**2. test_api.sh**
- **Purpose**: Automated API testing script using bash/curl
- **What it tests**:
  1. Health endpoint (`/healthz`)
  2. System stats (`/system/stats`)
  3. Create monitor (`POST /monitors/`)
  4. List all monitors (`GET /monitors/`)
  5. Get specific monitor (`GET /monitors/{id}`)
  6. Update monitor (`PUT /monitors/{id}`)
- **When to use**: Quick API functionality verification, manual testing during development
- **How to run**: `bash app/scripts/test_api.sh`
- **Requirements**: curl, jq, API server running on localhost:8000

---

### Q: Are init_db.py and test_api.sh for local testing or real-time deployment? Does test_api.sh test user-added API endpoints?

**A:**

**Both scripts are for LOCAL DEVELOPMENT/TESTING ONLY** ❌ Not for production

| Script | Purpose | Environment |
|--------|---------|-------------|
| init_db.py | Database setup with fake sample data | Local dev only |
| test_api.sh | Manual API testing | Local dev only |

**Why not production?**
- init_db.py adds **fake test data** (Google, GitHub APIs) - not real user monitors
- test_api.sh is a **manual testing tool** - not automated monitoring
- Production uses real user data added through the API

**Does test_api.sh test user-added API endpoints?**

**NO** ❌ - It tests **YOUR monitoring system's API endpoints**, not the user's monitored APIs.

**What it actually tests:**
```
test_api.sh tests YOUR API:
├── POST /monitors/          ← Creates a monitor
├── GET /monitors/           ← Lists monitors  
├── GET /monitors/{id}       ← Gets monitor details
└── PUT /monitors/{id}       ← Updates monitor
```

---

### Q: In my current setup for real-time, how are tables created and is test_api.sh functionality implemented?

**A:**

**1. How are tables created in real-time deployment?**

**✅ Tables are automatically created at startup!**

Look at `app/main.py` line 12:
```python
Base.metadata.create_all(bind=engine)
```

This runs automatically when:
- Docker container starts
- FastAPI application starts
- Before any API requests are handled

**So you DON'T need to run init_db.py in production!**

**2. Is test_api.sh functionality implemented in real-time?**

**✅ YES - All the API endpoints are fully implemented and working!**

| test_api.sh Tests | Real Implementation | Status |
|-------------------|---------------------|--------|
| POST /monitors/ | ✅ monitors.py line 16 | Working |
| GET /monitors/ | ✅ monitors.py line 26 | Working |
| GET /monitors/{id} | ✅ monitors.py line 39 | Working |
| PUT /monitors/{id} | ✅ monitors.py line 58 | Working |
| DELETE /monitors/{id} | ✅ monitors.py line 76 | Working |
| GET /system/stats | ✅ system.py line 13 | Working |
| GET /healthz | ✅ main.py line 57 | Working |

**Your Current Real-Time Setup:**
```
docker-compose up
    ↓
1. PostgreSQL starts (db container)
    ↓
2. API starts (api container)
   - Tables auto-created ✅
   - Endpoints ready ✅
    ↓
3. Worker starts (worker container)
   - Monitors user-added APIs ✅
```

**Summary:**

| Component | Local Dev | Production |
|-----------|-----------|------------|
| Table Creation | init_db.py (manual) | Base.metadata.create_all() (automatic) |
| Sample Data | init_db.py adds fake data | Users add real monitors via API |
| API Testing | test_api.sh (manual) | Users call endpoints directly |
| Monitoring | Background worker | Background worker (same) |

---

## Services Folder

### Q: Explain the services folder

**A: The services/ folder contains business logic services - reusable classes that handle complex operations.**

**Architecture Pattern:**
```
API Endpoint → Service Layer → Database Models
(controllers)   (business logic)  (data access)
```

**Files:**

**1. monitor_service.py**
- **Purpose**: Handles all monitor-related business logic and database operations
- **Class**: MonitorService
- **Methods**:
  - `create_monitor()` - Create new monitor
  - `get_monitors()` - List monitors with filtering
  - `get_monitor()` - Get single monitor by ID
  - `update_monitor()` - Update monitor fields
  - `delete_monitor()` - Delete monitor
  - `get_active_monitors_due_for_check()` - Get monitors needing checks

**2. notification_service.py**
- **Purpose**: Handles all notification logic (AWS SNS, emails, alerts)
- **Class**: NotificationService
- **Methods**:
  - `send_state_change_notification()` - Send alert when monitor status changes
  - `_build_notification_message()` - Format notification content
  - `_send_sns()` - Send via AWS SNS
  - `send_test_notification()` - Test notification setup

**How it works:**
1. Initialization: Checks if AWS SNS is configured
2. State Change Detection: Worker calls when status changes
3. Message Building: Creates formatted alert message
4. Delivery: If SNS configured → Sends via AWS SNS; If not → Logs to console

**Why Use Service Layer?**

✅ Separation of Concerns - Endpoints handle HTTP, services handle logic  
✅ Reusability - Same service used by multiple endpoints  
✅ Testability - Easy to unit test business logic  
✅ Maintainability - Changes in one place affect all users  
✅ Clean Code - Endpoints stay thin and readable

---

## Utils Folder

### Q: Explain the utils folder

**A: The utils/ folder contains utility/helper functions - small, reusable functions used across the application.**

**Files:**

**1. helpers.py**

**Functions:**
- `parse_headers(headers_str)` - Converts JSON string to Python dictionary
- `format_response_time(ms)` - Formats milliseconds into readable format (150ms or 2.50s)
- `is_healthy_status_code(code)` - Checks if HTTP status code is healthy (2xx range)
- `truncate_error(error, max_length=500)` - Shortens long error messages

**2. logger.py**

**Function:**
- `setup_logger(name)` - Creates a configured logger instance with consistent formatting

**What logger.py does:**
- Prints messages to console with timestamps
- Adds timestamp, module name, level (INFO/ERROR/DEBUG), and message
- Used in both local development and production (Docker logs, AWS CloudWatch)

**3. __init__.py**
- Makes the folder a Python package (empty)

---

### Q: Explain parse_headers - why stored as text, converted to dict?

**A:**

**The Problem:**
```python
# Database can only store TEXT
headers in DB: '{"Authorization": "Bearer token123"}'

# But requests library needs DICT
requests.get(url, headers={"Authorization": "Bearer token123"})
```

**The Solution:**
```python
# Step 1: Get from database (TEXT)
monitor.headers = '{"Authorization": "Bearer token123"}'

# Step 2: Convert to dict using parse_headers()
headers_dict = parse_headers(monitor.headers)
# Result: {"Authorization": "Bearer token123"}

# Step 3: Use in HTTP request
requests.get(monitor.endpoint_url, headers=headers_dict)
```

**Why**: Database stores text, Python code needs dictionary. parse_headers() bridges the gap.

---

### Q: What does logger.py do? Is it for local or production?

**A:**

**What logger.py does (Super Simple):**

logger.py = Prints messages to console with timestamps

**Without logger.py:**
```python
print("API started")
```
Output: `API started`

**With logger.py:**
```python
logger.info("API started")
```
Output: `2024-01-15 10:30:45 - app.main - INFO - API started`

**For Both Local AND Production!** ✅

- **Local**: See logs in your terminal while developing
- **Production**: Docker captures these logs, AWS CloudWatch collects them

---

## Worker Folder

### Q: Explain the worker folder

**A: The worker/ folder contains the background worker - the heart of your monitoring system that actually checks APIs.**

**Files:**

**1. main.py**
- The main worker loop that runs continuously in the background
- Infinite loop: Find monitors → Check each → Save results → Send notifications → Sleep → Repeat
- **Functions**:
  - `get_monitors_due_for_check()` - Finds monitors that need checking now
  - `process_monitor()` - Checks one monitor, updates status, saves result, sends notification if changed
  - `main()` - Infinite loop that runs forever, polls every 30 seconds

**2. health_checker.py**
- Contains the actual HTTP request logic
- **Function**: `check_endpoint(monitor)`
- Parses headers, sends HTTP request, measures response time, checks if response matches expectations
- Returns HealthCheckResult object
- Handles: Successful responses, Timeouts, Connection errors, Other exceptions

**3. __init__.py**
- Makes the folder a Python package (empty)

**How It Works:**
```
Loop forever:
  1. Find monitors due for check
  2. Send HTTP request to each
  3. Save result to database
  4. Send alert if status changed
  5. Sleep 30 seconds
  6. Repeat
```

**Simple Example:**
```
Worker checks your API every 60 seconds
↓
API responds with 200 OK → ✅ Healthy
↓
Next check: API responds with 500 Error → ❌ Unhealthy
↓
Status changed! → 📧 Send email notification
```

---

### Q: What do health_checker.py and main.py do in the worker folder? (2 lines each)

**A:**

**health_checker.py:**
- Sends HTTP request to the monitored API endpoint
- Returns result: healthy/unhealthy with response time and error details

**main.py:**
- Runs infinite loop that finds monitors needing checks every 30 seconds
- Calls health_checker.py for each monitor, saves results, and sends notifications if status changed

---

## API Status Codes

### Q: Could you list out API related codes error and success?

**A:**

**2xx - Success**
- 200 OK - Request succeeded
- 201 Created - Resource created successfully
- 202 Accepted - Request accepted, processing not complete
- 204 No Content - Success but no content to return
- 206 Partial Content - Partial resource returned

**3xx - Redirection**
- 301 Moved Permanently - Resource permanently moved
- 302 Found - Resource temporarily moved
- 304 Not Modified - Cached version is still valid
- 307 Temporary Redirect - Temporary redirect, same method
- 308 Permanent Redirect - Permanent redirect, same method

**4xx - Client Errors**
- 400 Bad Request - Invalid request syntax
- 401 Unauthorized - Authentication required
- 403 Forbidden - No permission to access
- 404 Not Found - Resource doesn't exist
- 405 Method Not Allowed - HTTP method not supported
- 408 Request Timeout - Client took too long to send request
- 409 Conflict - Request conflicts with current state
- 410 Gone - Resource permanently deleted
- 413 Payload Too Large - Request body too large
- 415 Unsupported Media Type - Content type not supported
- 422 Unprocessable Entity - Validation failed
- 429 Too Many Requests - Rate limit exceeded

**5xx - Server Errors**
- 500 Internal Server Error - Generic server error
- 501 Not Implemented - Feature not supported
- 502 Bad Gateway - Invalid response from upstream server
- 503 Service Unavailable - Server temporarily down/overloaded
- 504 Gateway Timeout - Upstream server didn't respond in time
- 505 HTTP Version Not Supported - HTTP version not supported

**In Your Monitoring Context:**
- **Healthy (by default)**: 200 OK
- **Unhealthy (everything else)**: 4xx errors, 5xx errors, Timeout, Connection errors

You can customize `expected_status_code` to accept other codes like 201, 204, etc.

---

## Monitoring & Performance

### Q: API endpoints with full file paths?

**A:**

| Endpoint | File Location | Line |
|----------|---------------|------|
| POST /monitors/ | app/api/endpoints/monitors.py | 16 |
| GET /monitors/ | app/api/endpoints/monitors.py | 26 |
| GET /monitors/{id} | app/api/endpoints/monitors.py | 39 |
| PUT /monitors/{id} | app/api/endpoints/monitors.py | 58 |
| DELETE /monitors/{id} | app/api/endpoints/monitors.py | 76 |
| GET /monitors/{id}/status | app/api/endpoints/monitors.py | 92 |
| GET /health-checks/{id} | app/api/endpoints/health.py | 11 |
| GET /system/stats | app/api/endpoints/system.py | 13 |
| POST /system/notifications/test | app/api/endpoints/system.py | 40 |
| GET /healthz | app/main.py | 57 |
| GET / | app/main.py | 48 |

All API endpoint files are in the **app/api/endpoints/** folder, except the root endpoints which are in **app/main.py**.

---

## Project Structure Summary

```
api-health-monitor/
└── app/
    ├── main.py                    # FastAPI app, root endpoints
    ├── config.py                  # Settings and configuration
    ├── api/
    │   ├── dependencies.py        # Dependency injection helpers
    │   └── endpoints/
    │       ├── monitors.py        # Monitor CRUD operations
    │       ├── health.py          # Health check history
    │       └── system.py          # System stats & notifications
    ├── database/
    │   ├── base.py                # SQLAlchemy base class
    │   └── session.py             # Database connection & sessions
    ├── models/
    │   ├── monitor.py             # Monitor table definition
    │   └── health_check.py        # Health check results table
    ├── schemas/
    │   ├── monitor.py             # Monitor Pydantic schemas
    │   └── health_check.py        # Health check Pydantic schemas
    ├── services/
    │   ├── monitor_service.py     # Monitor business logic
    │   └── notification_service.py # Notification logic (SNS)
    ├── utils/
    │   ├── helpers.py             # Helper functions
    │   └── logger.py              # Logging configuration
    ├── worker/
    │   ├── main.py                # Background worker loop
    │   └── health_checker.py      # HTTP health check logic
    └── scripts/
        ├── init_db.py             # Database initialization
        └── test_api.sh            # API testing script
```

---

**End of Q&A Documentation**
