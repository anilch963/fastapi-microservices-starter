import structlog

from app.tasks.celery_app import celery_app

logger = structlog.get_logger()


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_welcome_email(self, user_email: str, username: str) -> dict:
    try:
        # Replace with real email provider (SendGrid, SES, etc.)
        logger.info("sending_welcome_email", email=user_email, username=username)
        return {"status": "sent", "email": user_email}
    except Exception as exc:
        logger.error("welcome_email_failed", email=user_email, error=str(exc))
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_password_reset_email(self, user_email: str, reset_token: str) -> dict:
    try:
        logger.info("sending_password_reset", email=user_email)
        return {"status": "sent", "email": user_email}
    except Exception as exc:
        raise self.retry(exc=exc)
