from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.events import EVENT_JOB_ERROR, EVENT_JOB_EXECUTED
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from app.core.config import BASE_DIR, FOLLOWUP_DELAY_MINUTES
from app.services.hubspot_service import get_contact_by_id
from app.core.logger import get_logger
from app.services.telegram_service import send_telegram_message

logger = get_logger(__name__)

# A relative SQLite URL depends on the directory from which Uvicorn is started.
# Keep the persistent job store in the project root regardless of that directory.
JOB_STORE_URL = f"sqlite:///{(BASE_DIR / 'followups.sqlite').as_posix()}"

scheduler: BackgroundScheduler | None = None


def _log_job_result(event):
    if event.code == EVENT_JOB_ERROR:
        logger.error("Follow-up job %s failed: %s", event.job_id, event.exception)
    else:
        logger.info("Follow-up job %s completed", event.job_id)


def _create_scheduler() -> BackgroundScheduler:
    new_scheduler = BackgroundScheduler(
        jobstores={"default": SQLAlchemyJobStore(url=JOB_STORE_URL)},
        job_defaults={
            "misfire_grace_time": 7 * 24 * 60 * 60,
            "coalesce": True,
            "max_instances": 1,
        },
    )
    new_scheduler.add_listener(_log_job_result, EVENT_JOB_EXECUTED | EVENT_JOB_ERROR)
    return new_scheduler


def start_scheduler():
    """Start one scheduler for the current FastAPI application lifespan."""
    global scheduler

    # An APScheduler instance cannot safely be reused after shutdown because
    # its thread-pool executor has already been closed.
    if scheduler is None or not scheduler.running:
        scheduler = _create_scheduler()
        scheduler.start()
        logger.info("Scheduler started; pending jobs: %s", scheduler.get_jobs())


def stop_scheduler():
    if scheduler is not None and scheduler.running:
        scheduler.shutdown(wait=True)
        logger.info("Scheduler stopped")

def schedule_followup(contact_id: str):
    if scheduler is None or not scheduler.running:
        raise RuntimeError("Scheduler is not running; FastAPI lifespan must be active")

    scheduler.add_job(
        func=send_followup_reminder,
        trigger="date",
        run_date=datetime.now().astimezone() + timedelta(minutes=FOLLOWUP_DELAY_MINUTES),
        args=[contact_id],
        id=f"followup_{contact_id}",
        replace_existing=True
    )

    logger.info(
        "Follow-up scheduled for contact %s in %s minute(s)",
        contact_id,
        FOLLOWUP_DELAY_MINUTES,
    )

    
def send_followup_reminder(contact_id: str):

    contact = get_contact_by_id(contact_id)

    properties = contact["properties"]

    lead_status = properties.get("hs_lead_status")
    name = properties.get("firstname", "Unknown")

    if lead_status == "NEW":

        message = f"""
⏰ 24-HOUR FOLLOW-UP REMINDER

Lead: {name}
HubSpot Contact ID: {contact_id}

This lead is still NEW.
Please follow up with the customer.
"""

        send_telegram_message(message)
        logger.info(f"Follow-up reminder sent for {name}")

    else:
        logger.info(f"Follow-up skipped. Current status: {lead_status}")        
    
