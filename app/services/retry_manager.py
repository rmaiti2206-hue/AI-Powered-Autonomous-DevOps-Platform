import asyncio
from app.core.config import settings

async def retry_operation(operation, attempts: int | None = None):
    max_attempts = (attempts if attempts is not None else settings.max_pipeline_retries) + 1
    last_error = None
    for attempt in range(max_attempts):
        try:
            return await operation(attempt)
        except Exception as exc:
            last_error = exc
            if attempt == max_attempts - 1:
                break
            await asyncio.sleep(settings.retry_base_delay_seconds * (2 ** attempt))
    raise RuntimeError(f"Operation failed after {max_attempts} attempts") from last_error
