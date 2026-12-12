from threading import Lock

from transcriber.backend.models.queue import Job


class QueueRepository:
    def __init__(self) -> None:
        self._jobs: dict[str, Job] = {}
        self._pending: list[str] = []
        self._lock = Lock()
        self._worker_started = False

    def enqueue(self, paths: list[str]) -> tuple[list[Job], bool]:
        added = []
        with self._lock:
            for path in paths:
                existing = self._jobs.get(path)
                if existing and existing.status in {"queued", "processing"}:
                    continue
                job = Job(path=path, status="queued")
                self._jobs[path] = job
                self._pending.append(path)
                added.append(Job(path=job.path, status=job.status, error=job.error))

            start_worker = bool(added) and not self._worker_started
            if start_worker:
                self._worker_started = True
        return added, start_worker

    def claim_next(self) -> Job | None:
        with self._lock:
            if not self._pending:
                self._worker_started = False
                return None

            path = self._pending.pop(0)
            job = self._jobs[path]
            job.status = "processing"
            return Job(path=job.path, status=job.status, error=job.error)

    def complete(self, path: str) -> None:
        with self._lock:
            job = self._jobs[path]
            job.status = "completed"
            job.error = None
            job.progress = 100.0
            if job.total_seconds is not None:
                job.current_seconds = job.total_seconds

    def fail(self, path: str, error: str) -> None:
        with self._lock:
            self._jobs[path].status = "failed"
            self._jobs[path].error = error

    def update_progress(
        self,
        path: str,
        current_seconds: float,
        total_seconds: float,
    ) -> None:
        with self._lock:
            job = self._jobs[path]
            if total_seconds <= 0:
                job.current_seconds = None
                job.total_seconds = None
                job.progress = None
                return

            total = float(total_seconds)
            current = min(max(float(current_seconds), 0.0), total)
            job.current_seconds = current
            job.total_seconds = total
            job.progress = round(current / total * 100, 1)

    def fail_pending(self, error: str) -> None:
        with self._lock:
            for path in self._pending:
                job = self._jobs[path]
                job.status = "failed"
                job.error = error
            self._pending.clear()
            self._worker_started = False

    def snapshot(self) -> list[dict[str, str | float | None]]:
        with self._lock:
            return [job.to_dict() for job in self._jobs.values()]
