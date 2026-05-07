import asyncio
import logging
from app.workers.celery_app import celery_app
from app.services.converter import process_image_to_svg
from app.database.engine import AsyncSessionLocal
from app.database.repositories.conversion_repo import ConversionRepository

logger = logging.getLogger(__name__)

async def _run_conversion_async(conversion_id: int, input_path: str, mode: str, results_dir: str, previews_dir: str):
    async with AsyncSessionLocal() as session:
        repo = ConversionRepository(session)
        
        try:
            await repo.update_status(conversion_id, status="processing")
            
            result = await process_image_to_svg(input_path, mode, results_dir, previews_dir)
            
            await repo.update_status(
                conversion_id,
                status="done",
                svg_path=result["svg_path"],
                preview_path=result["preview_path"],
                zip_path=result["zip_path"],
                file_size_svg=result["file_size_svg"],
                processing_time=result["processing_time"]
            )
            return result
        except Exception as e:
            logger.error(f"Task failed for conversion {conversion_id}: {e}")
            await repo.update_status(conversion_id, status="failed", error_message=str(e))
            raise

@celery_app.task(bind=True, max_retries=2)
def convert_image_task(self, conversion_id: int, input_path: str, mode: str, results_dir: str, previews_dir: str):
    """
    Celery task that acts as a synchronous wrapper around the async conversion process.
    """
    logger.info(f"Starting convert task for conversion_id={conversion_id}")
    try:
        # Run the async pipeline synchronously for celery
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
        result = loop.run_until_complete(
            _run_conversion_async(conversion_id, input_path, mode, results_dir, previews_dir)
        )
        return {"status": "success", "conversion_id": conversion_id, "data": result}
    except Exception as exc:
        logger.error(f"Error in convert_image_task: {exc}")
        self.retry(exc=exc, countdown=10)
