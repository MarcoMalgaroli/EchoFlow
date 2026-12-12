from transcriber.backend.repositories.media_repository import MediaRepository
from transcriber.backend.repositories.queue_repository import QueueRepository


class MediaService:
    def __init__(
        self,
        media_repository: MediaRepository,
        queue_repository: QueueRepository,
    ) -> None:
        self.media_repository = media_repository
        self.queue_repository = queue_repository

    def input_tree(self) -> list[dict]:
        tree = self.media_repository.list_tree(self.media_repository.input_dir)
        jobs = {job["path"]: job for job in self.queue_repository.snapshot()}

        def annotate(nodes: list[dict]) -> None:
            for node in nodes:
                if node["type"] == "folder":
                    annotate(node["children"])
                else:
                    node["status"] = jobs.get(node["path"], {}).get(
                        "status",
                        "completed"
                        if self.media_repository.input_transcription_exists(node["path"])
                        else "pending",
                    )

        annotate(tree)
        return tree

    def transcriptions_tree(self) -> list[dict]:
        return self.media_repository.list_tree(
            self.media_repository.output_dir,
            extension=".txt",
        )

    def read_transcription(self, path: str) -> str:
        return self.media_repository.read_transcription(path)
