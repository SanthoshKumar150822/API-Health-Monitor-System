"""
Background worker that performs health checks
"""
import time
import logging
from datetime import datetime
from sqlalchemy.orm import Session
from app.database.session import SessionLocal
from app.models.monitor import Monitor
from app.models.health_check import HealthCheckResult
from app.services.notification_service import NotificationService
from app.worker.health_checker import check_endpoint
from app.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_monitors_due_for_check(db: Session):
    """Get active monitors that need checking"""
    from sqlalchemy import or_, func
    
    now = datetime.utcnow()
    
    # Get monitors where:
    # - is_active = True
    # - Never checked OR (last_check + interval) has passed
    monitors = db.query(Monitor).filter(
        Monitor.is_active == True,
        or_(
            Monitor.last_check_at == None,
            func.extract('epoch', now - Monitor.last_check_at) >= Monitor.check_interval
        )
    ).all()
    
    return monitors


def process_monitor(monitor: Monitor, db: Session):
    """Check a single monitor and update state"""
    logger.info(f"🔍 Checking: {monitor.name} ({monitor.endpoint_url})")
    
    # Perform health check
    result = check_endpoint(monitor)
    
    # Detect state change
    old_status = monitor.current_status
    new_status = result.status
    
    # Update monitor state
    monitor.current_status = new_status
    monitor.last_check_at = datetime.utcnow()
    
    if new_status == "unhealthy":
        monitor.consecutive_failures += 1
    else:
        monitor.consecutive_failures = 0
    
    # Save health check result
    db.add(result)
    db.commit()
    
    # Send notification if state changed
    if old_status != new_status and old_status != "unknown":
        logger.warning(f"⚠️  State change: {monitor.name} {old_status} → {new_status}")
        notification_service = NotificationService()
        notification_service.send_state_change_notification(
            monitor, old_status, new_status, result
        )
    
    status_emoji = "✅" if new_status == "healthy" else "❌"
    logger.info(f"{status_emoji} {monitor.name}: {new_status} ({result.response_time_ms}ms)")


def main():
    """Main worker loop"""
    logger.info("🚀 Health Check Worker Starting...")
    logger.info(f"📊 Poll interval: {settings.WORKER_POLL_INTERVAL}s")
    
    while True:
        try:
            db = SessionLocal()
            
            # Get monitors to check
            monitors = get_monitors_due_for_check(db)
            
            if monitors:
                logger.info(f"📋 Found {len(monitors)} monitors to check")
                
                for monitor in monitors:
                    try:
                        process_monitor(monitor, db)
                    except Exception as e:
                        logger.error(f"❌ Error checking {monitor.name}: {str(e)}")
                        continue
            else:
                logger.debug("💤 No monitors due for checking")
            
            db.close()
            
        except Exception as e:
            logger.error(f"❌ Worker error: {str(e)}")
        
        # Sleep before next cycle
        time.sleep(settings.WORKER_POLL_INTERVAL)


if __name__ == "__main__":
    main()