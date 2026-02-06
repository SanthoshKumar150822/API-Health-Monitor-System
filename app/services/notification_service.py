import boto3
from typing import Optional
from app.config import settings
from app.models.monitor import Monitor
from app.models.health_check import HealthCheckResult
import logging

logger = logging.getLogger(__name__)


class NotificationService:
    """Handle all notification logic (SNS, Email, Webhooks)"""
    
    def __init__(self):
        self.sns_client = None
        if settings.SNS_TOPIC_ARN:
            self.sns_client = boto3.client('sns', region_name=settings.AWS_REGION)
    
    def send_state_change_notification(
        self, 
        monitor: Monitor, 
        old_status: str, 
        new_status: str,
        result: HealthCheckResult
    ):
        """Send notification when monitor state changes"""
        
        # Build message
        subject = f"🚨 Alert: {monitor.name} is {new_status.upper()}"
        
        if new_status == "healthy":
            subject = f"✅ Recovery: {monitor.name} is HEALTHY"
        
        message = self._build_notification_message(
            monitor, old_status, new_status, result
        )
        
        # Send via available channels
        if settings.SNS_TOPIC_ARN and self.sns_client:
            self._send_sns(subject, message, monitor.user_email)
        else:
            # Fallback: log to console (for local development)
            logger.warning(f"📧 Would send notification: {subject}")
            logger.info(message)
    
    def _build_notification_message(
        self,
        monitor: Monitor,
        old_status: str,
        new_status: str,
        result: HealthCheckResult
    ) -> str:
        """Build formatted notification message"""
        
        status_emoji = "✅" if new_status == "healthy" else "❌"
        
        message = f"""
{status_emoji} Monitor Status Change

Monitor: {monitor.name}
Endpoint: {monitor.endpoint_url}
Status: {old_status.upper()} → {new_status.upper()}

Check Details:
- Status Code: {result.status_code or 'N/A'}
- Response Time: {result.response_time_ms or 'N/A'} ms
- Checked At: {result.checked_at}
- Error: {result.error_message or 'None'}

Consecutive Failures: {monitor.consecutive_failures}

---
API Health Monitor
        """.strip()
        
        return message
    
    def _send_sns(self, subject: str, message: str, user_email: str):
        """Send notification via AWS SNS"""
        try:
            # If you have email-specific topic
            # For now, publish to general topic
            response = self.sns_client.publish(
                TopicArn=settings.SNS_TOPIC_ARN,
                Subject=subject,
                Message=message,
                MessageAttributes={
                    'user_email': {
                        'DataType': 'String',
                        'StringValue': user_email
                    }
                }
            )
            logger.info(f"✅ SNS notification sent: {response['MessageId']}")
        except Exception as e:
            logger.error(f"❌ Failed to send SNS: {str(e)}")
    
    def send_test_notification(self, email: str):
        """Send a test notification"""
        if self.sns_client:
            try:
                self.sns_client.publish(
                    TopicArn=settings.SNS_TOPIC_ARN,
                    Subject="🧪 Test Notification - API Health Monitor",
                    Message=f"This is a test notification for {email}",
                )
                return {"success": True, "message": "Test notification sent"}
            except Exception as e:
                return {"success": False, "error": str(e)}
        else:
            return {"success": False, "error": "SNS not configured"}