from fastapi import HTTPException

from transcriber.backend.models.media import InvalidMediaPath, MediaNotFound
from transcriber.backend.models.queue import QueueRequest
from transcriber.backend.services.container import queue_service


def enqueue(request: QueueRequest) -> dict:
    try:
        return {"jobs": queue_service.enqueue(request.paths)}
    except InvalidMediaPath as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except MediaNotFound as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


def get_jobs() -> list[dict[str, str | float | None]]:
    return queue_service.snapshot()
