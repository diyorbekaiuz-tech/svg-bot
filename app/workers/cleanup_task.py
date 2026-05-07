import os
import time
import asyncio
import logging
from app.workers.celery_app import celery_app
from app.config import settings
from app.database.engine import AsyncSessionLocal
from app.database.repositories.user_repo import UserRepository

logger = logging.getLogger(__name__)

# Files older than 24 hours will be deleted
MAX_AGE_SECONDS = 24 * 60 * 60

@celery_app.task
def cleanup_old_files():
    """
    Deletes files older than MAX_AGE_SECONDS from the media directories.
    """
    logger.info("Starting old files cleanup task.")
    
    dirs_to_clean = [
        settings.media_dir / "uploads",
        settings.media_dir / "results",
        settings.media_dir / "previews"
    ]
    
    current_time = time.time()
    deleted_count = 0
    
    for directory in dirs_to_clean:
        if not directory.exists():
            continue
            
        for root, _, files in os.walk(directory):
            for file in files:
                file_path = os.path.join(root, file)
                try:
                    file_mtime = os.path.getmtime(file_path)
                    if current_time - file_mtime > MAX_AGE_SECONDS:
                        os.remove(file_path)
                        deleted_count += 1
                except Exception as e:
                    logger.error(f"Failed to delete {file_path}: {e}")
                    
    logger.info(f"Cleanup finished. Deleted {deleted_count} old files.")
    return {"deleted_count": deleted_count}


async def _reset_daily_limits_async():
    async with AsyncSessionLocal() as session:
        repo = UserRepository(session)
        try:
            await repo.reset_daily_limits()
            logger.info("Successfully reset daily limits for all users.")
        except Exception as e:
            logger.error(f"Failed to reset daily limits: {e}")
            raise

@celery_app.task
def reset_daily_limits_task():
    """
    Resets the daily usage limits for all free tier users.
    """
    logger.info("Starting daily limits reset task.")
    
    loop = asyncio.get_event_loop()
    if loop.is_closed():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
    loop.run_until_complete(_reset_daily_limits_async())
