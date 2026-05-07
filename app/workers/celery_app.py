import os
from celery import Celery
from celery.schedules import crontab
from app.config import settings

celery_app = Celery(
    "svg_bot",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.workers.convert_task", "app.workers.cleanup_task"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    result_expires=3600,
    task_soft_time_limit=120,
    task_time_limit=180,
)

celery_app.conf.beat_schedule = {
    'cleanup-old-files-every-hour': {
        'task': 'app.workers.cleanup_task.cleanup_old_files',
        'schedule': crontab(minute=0),  # Top of every hour
    },
    'reset-daily-limits-midnight': {
        'task': 'app.workers.cleanup_task.reset_daily_limits_task',
        'schedule': crontab(hour=0, minute=0), # Midnight UTC
    }
}
