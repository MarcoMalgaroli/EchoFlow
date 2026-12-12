from transcriber.backend.repositories.media_repository import MediaRepository
from transcriber.backend.repositories.queue_repository import QueueRepository
from transcriber.backend.services.media_service import MediaService
from transcriber.backend.services.queue_service import QueueService
from transcriber.backend.transcribe import (
    INPUT_DIR,
    OUTPUT_DIR,
    load_model,
    transcribe_and_save,
)


media_repository = MediaRepository(INPUT_DIR, OUTPUT_DIR)
queue_repository = QueueRepository()
media_service = MediaService(media_repository, queue_repository)
queue_service = QueueService(
    media_repository,
    queue_repository,
    load_model,
    transcribe_and_save,
)
