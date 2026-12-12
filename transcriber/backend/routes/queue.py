from fastapi import APIRouter

from transcriber.backend.controllers.queue_controller import enqueue, get_jobs
from transcriber.backend.models.queue import QueueRequest


router = APIRouter(prefix="/api")


@router.post("/queue")
def queue_media(request: QueueRequest) -> dict:
    return enqueue(request)


@router.get("/jobs")
def jobs() -> list[dict[str, str | float | None]]:
    return get_jobs()
