"""The Celery worker that computes palettes."""

from celery import Celery

from .extraction import extract_colors
from .settings import Settings
from .storage import get_storage, image_key

celery_app = Celery("color_extraction_tool", broker=Settings.from_env().redis_url)
celery_app.conf.update(task_ignore_result=True, broker_connection_retry_on_startup=True)


@celery_app.task(name="color_extraction_tool.process_image")
def process_image(image_id: str, n_colors: int) -> None:
    """Read an upload from storage, extract its colors and store the result.

    An unreadable image is stored as a failed result, so clients stop waiting.
    """
    storage = get_storage()
    found = storage.get(image_key(image_id))
    if found is None:
        raise LookupError(f"no such image: {image_id}")
    try:
        colors = extract_colors(found[0], n_colors)
    except ValueError as error:
        result = {"status": "failed", "error": str(error)}
    else:
        result = {"status": "done", "colors": [color.to_dict() for color in colors]}
    storage.put_result(image_id, n_colors, result)
