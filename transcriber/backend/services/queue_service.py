from threading import Thread
from typing import Callable

from transcriber.backend.models.queue import Job
from transcriber.backend.repositories.media_repository import MediaRepository
from transcriber.backend.repositories.queue_repository import QueueRepository


class QueueService:
    def __init__(
        self,
        media_repository: MediaRepository,
        queue_repository: QueueRepository,
        load_model: Callable,
        transcribe_and_save: Callable,
    ) -> None:
        self.media_repository = media_repository
        self.queue_repository = queue_repository
        self.load_model = load_model
        self.transcribe_and_save = transcribe_and_save

    def enqueue(self, paths: list[str]) -> list[Job]:
        for path in paths:
            self.media_repository.resolve_input_media(path)

        jobs, start_worker = self.queue_repository.enqueue(paths)
        if start_worker:
            try:
                Thread(target=self._run, daemon=True).start()
            except RuntimeError as error:
                self.queue_repository.fail_pending(str(error))
                raise
        return jobs

    def snapshot(self) -> list[dict[str, str | float | None]]:
        return self.queue_repository.snapshot()

    def _run(self) -> None:
        model = None
        while True:
            job = self.queue_repository.claim_next()
            if job is None:
                return

            try:
                media_path = self.media_repository.resolve_input_media(job.path)
                if model is None:
                    model = self.load_model()

                def report_progress(current_seconds: float, total_seconds: float) -> None:
                    self.queue_repository.update_progress(
                        job.path,
                        current_seconds,
                        total_seconds,
                    )

                self.transcribe_and_save(model, media_path, report_progress)
            except Exception as error:
                self.queue_repository.fail(job.path, str(error))
            else:
                self.queue_repository.complete(job.path)
