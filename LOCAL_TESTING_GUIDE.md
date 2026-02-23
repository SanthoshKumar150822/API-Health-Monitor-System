# Local Testing Guide - Step by Step

## Prerequisites Check

```bash
# Verify installations
docker --version          # Should show: Docker version 20.10+
docker-compose --version  # Should show: Docker Compose version 2.0+
python --version          # Should show: Python 3.11+
```

---

## Test 1: Docker Compose Setup (5 minutes)

### Step 1: Start All Services
```bash
cd d:\Santhosh\Hyperverge\api-health-monitor
docker-compose up -d
```

**Expected Output:**
```
✔ Container api_monitor_db      Started
✔ Container api_monitor_api     Started
✔ Container api_monitor_worker  Started
```

### Step 2: Verify Containers Running
```bash
docker-compose ps
```

**Expected Output:**
```
NAME                  STATUS    PORTS
api_monitor_db        running   0.0.0.0:5433->5432/tcp
api_monitor_api       running   0.0.0.0:8000->8000/tcp
api_monitor_worker    running
```

**✅ Pass Criteria**: All 3 containers show "running"  
**❌ If Failed**: Check logs with `docker-compose logs api` or `docker-compose logs db`

---

## Test 2: API Health Check (1 minute)

### Step 1: Test Health Endpoint
```bash
curl http://localhost:8000/healthz
```

**Expected Output:**
```json
{"status":"healthy"}
```

### Step 2: Test Root Endpoint
```bash
curl http://localhost:8000/
```

**Expected Output:**
```json
{
  "message": "API Health Monitor",
  "version": "1.0.0",
  "docs": "/docs",
  "health": "/healthz"
}
```

**✅ Pass Criteria**: Both return JSON responses  
**❌ If Failed**: Check API logs with `docker-compose logs api`

---

## Test 3: API Documentation (1 minute)

### Step 1: Open Swagger UI
Open browser: http://localhost:8000/docs

**Expected**: Interactive API documentation with all endpoints listed

### Step 2: Open ReDoc
Open browser: http://localhost:8000/redoc

**Expected**: Alternative API documentation

**✅ Pass Criteria**: Both pages load successfully  
**❌ If Failed**: API container might not be running

---

## Test 4: Database Connection (2 minutes)

### Step 1: Check Database Tables
```bash
docker-compose exec db psql -U postgres -d api_monitor -c "\dt"
```

**Expected Output:**
```
                List of relations
 Schema |         Name          | Type  |  Owner
--------+-----------------------+-------+----------
 public | health_check_results  | table | postgres
 public | monitors              | table | postgres
```

### Step 2: Count Monitors
```bash
docker-compose exec db psql -U postgres -d api_monitor -c "SELECT COUNT(*) FROM monitors;"
```

**Expected Output:**
```
 count
-------
     0
(1 row)
```

**✅ Pass Criteria**: Tables exist, count returns 0  
**❌ If Failed**: Database might not be initialized

---

## Test 5: Create Monitor (3 minutes)

### Step 1: Create a Test Monitor
```bash
curl -X POST http://localhost:8000/monitors/ \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Google Health Check\",
    \"endpoint_url\": \"https://www.google.com\",
    \"check_interval\": 60,
    \"expected_status_code\": 200,
    \"user_email\": \"test@example.com\"
  }"
```

**Expected Output:**
```json
{
  "id": "uuid-here",
  "name": "Google Health Check",
  "endpoint_url": "https://www.google.com",
  "current_status": "unknown",
  "is_active": true,
  ...
}
```

### Step 2: Verify Monitor Created
```bash
curl http://localhost:8000/monitors/
```

**Expected Output:**
```json
[
  {
    "id": "uuid-here",
    "name": "Google Health Check",
    ...
  }
]
```

**✅ Pass Criteria**: Monitor created and appears in list  
**❌ If Failed**: Check API logs for validation errors

---

## Test 6: Background Worker (3 minutes)

### Step 1: Watch Worker Logs
```bash
docker-compose logs -f worker
```

**Expected Output (within 60 seconds):**
```
🔍 Checking: Google Health Check (https://www.google.com)
✅ Google Health Check: healthy (150ms)
```

### Step 2: Verify Status Updated
```bash
curl http://localhost:8000/monitors/
```

**Expected**: `current_status` changed from "unknown" to "healthy"

**✅ Pass Criteria**: Worker checks monitor and updates status  
**❌ If Failed**: Worker might not be running or has errors

---

## Test 7: Health Check History (2 minutes)

### Step 1: Get Monitor ID
```bash
curl http://localhost:8000/monitors/ | grep -o '"id":"[^"]*"' | head -1
```

### Step 2: Get Health Check History
```bash
# Replace {monitor_id} with actual ID from Step 1
curl http://localhost:8000/health-checks/{monitor_id}
```

**Expected Output:**
```json
[
  {
    "id": "uuid",
    "monitor_id": "monitor-uuid",
    "status": "healthy",
    "status_code": 200,
    "response_time_ms": 150.5,
    "checked_at": "2024-02-07T10:30:00"
  }
]
```

**✅ Pass Criteria**: Returns array with at least 1 health check result  
**❌ If Failed**: Worker might not have run yet (wait 60 seconds)

---

## Test 8: System Statistics (1 minute)

### Step 1: Get System Stats
```bash
curl http://localhost:8000/system/stats
```

**Expected Output:**
```json
{
  "total_monitors": 1,
  "active_monitors": 1,
  "healthy_monitors": 1,
  "unhealthy_monitors": 0,
  "total_checks_performed": 1
}
```

**✅ Pass Criteria**: Stats show correct counts  
**❌ If Failed**: Database queries might be failing

---

## Test 9: State Change Detection (5 minutes)

### Step 1: Create a Failing Monitor
```bash
curl -X POST http://localhost:8000/monitors/ \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Broken API\",
    \"endpoint_url\": \"https://httpbin.org/status/500\",
    \"check_interval\": 30,
    \"expected_status_code\": 200,
    \"user_email\": \"test@example.com\"
  }"
```

### Step 2: Watch Worker Detect Failure
```bash
docker-compose logs -f worker
```

**Expected Output (within 30 seconds):**
```
🔍 Checking: Broken API (https://httpbin.org/status/500)
⚠️  State change: Broken API unknown → unhealthy
❌ Broken API: unhealthy
📧 Would send notification: Alert: Broken API is UNHEALTHY
```

**✅ Pass Criteria**: Worker detects state change and logs notification  
**❌ If Failed**: Check worker logs for errors

---

## Test 10: Update Monitor (2 minutes)

### Step 1: Get Monitor ID
```bash
curl http://localhost:8000/monitors/ | grep -o '"id":"[^"]*"' | head -1
```

### Step 2: Update Monitor
```bash
# Replace {monitor_id} with actual ID
curl -X PUT http://localhost:8000/monitors/{monitor_id} \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Google Health Check - Updated\",
    \"check_interval\": 120
  }"
```

**Expected Output:**
```json
{
  "id": "uuid",
  "name": "Google Health Check - Updated",
  "check_interval": 120,
  ...
}
```

**✅ Pass Criteria**: Monitor updated successfully  
**❌ If Failed**: Check if monitor ID is correct

---

## Test 11: Delete Monitor (1 minute)

### Step 1: Delete Monitor
```bash
# Replace {monitor_id} with actual ID
curl -X DELETE http://localhost:8000/monitors/{monitor_id}
```

**Expected**: No output (204 No Content)

### Step 2: Verify Deletion
```bash
curl http://localhost:8000/monitors/
```

**Expected**: Monitor no longer in list

**✅ Pass Criteria**: Monitor deleted successfully  
**❌ If Failed**: Check API logs

---

## Test 12: Error Handling (2 minutes)

### Step 1: Test Invalid Monitor Creation
```bash
curl -X POST http://localhost:8000/monitors/ \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Invalid\",
    \"endpoint_url\": \"not-a-url\"
  }"
```

**Expected Output:**
```json
{
  "detail": [
    {
      "loc": ["body", "endpoint_url"],
      "msg": "invalid or missing URL scheme",
      "type": "value_error.url.scheme"
    }
  ]
}
```

### Step 2: Test Non-Existent Monitor
```bash
curl http://localhost:8000/monitors/invalid-id
```

**Expected Output:**
```json
{
  "detail": "Monitor invalid-id not found"
}
```

**✅ Pass Criteria**: API returns proper error messages  
**❌ If Failed**: Validation might not be working

---

## Test 13: Cleanup (1 minute)

### Step 1: Stop All Containers
```bash
docker-compose down
```

**Expected Output:**
```
✔ Container api_monitor_worker  Removed
✔ Container api_monitor_api     Removed
✔ Container api_monitor_db      Removed
```

### Step 2: Remove Volumes (Optional - Fresh Start)
```bash
docker-compose down -v
```

**Expected**: All containers and volumes removed

**✅ Pass Criteria**: Clean shutdown  
**❌ If Failed**: Force remove with `docker-compose down -v --remove-orphans`

---

## Quick Test Summary Checklist

```
□ Test 1: Docker Compose Setup          (5 min)
□ Test 2: API Health Check              (1 min)
□ Test 3: API Documentation             (1 min)
□ Test 4: Database Connection           (2 min)
□ Test 5: Create Monitor                (3 min)
□ Test 6: Background Worker             (3 min)
□ Test 7: Health Check History          (2 min)
□ Test 8: System Statistics             (1 min)
□ Test 9: State Change Detection        (5 min)
□ Test 10: Update Monitor               (2 min)
□ Test 11: Delete Monitor               (1 min)
□ Test 12: Error Handling               (2 min)
□ Test 13: Cleanup                      (1 min)
─────────────────────────────────────────────────
Total Time: ~30 minutes
```

---

## Common Issues & Solutions

### Issue: Port 8000 already in use
**Solution:**
```bash
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID)
taskkill /PID <PID> /F

# Or change port in docker-compose.yml
ports:
  - "8001:8000"
```

### Issue: Database connection failed
**Solution:**
```bash
# Check if PostgreSQL container is running
docker-compose ps

# Restart database
docker-compose restart db

# Check database logs
docker-compose logs db
```

### Issue: Worker not checking monitors
**Solution:**
```bash
# Check worker logs
docker-compose logs worker

# Restart worker
docker-compose restart worker

# Verify WORKER_POLL_INTERVAL in .env (default: 30)
```

### Issue: Docker Compose not found
**Solution:**
```bash
# Try with hyphen
docker-compose --version

# Or without hyphen (newer versions)
docker compose --version
```

---

## Success Criteria Summary

**All Tests Pass If:**
- ✅ All 3 containers start and run
- ✅ API responds to health checks
- ✅ Database tables created
- ✅ Can create/read/update/delete monitors
- ✅ Worker checks monitors automatically
- ✅ Health check history is saved
- ✅ State changes are detected
- ✅ Error handling works correctly

**Your system is working if 12/13 tests pass!**

---

## Next Steps After Local Testing

1. ✅ All local tests pass → Apply Terraform fix for AWS
2. ⚠️ Some tests fail → Check logs and fix issues
3. ❌ Many tests fail → Review .env configuration

---

**Estimated Total Time**: 30 minutes  
**Difficulty**: Easy  
**Prerequisites**: Docker, Docker Compose installed
