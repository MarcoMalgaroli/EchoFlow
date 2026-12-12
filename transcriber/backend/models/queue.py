from dataclasses import asdict, dataclass
from typing import Literal

from pydantic import BaseModel, Field


class QueueRequest(BaseModel):
    paths: list[str] = Field(min_length=1)


@dataclass
class Job:
    path: str
    status: Literal["queued", "processing", "completed", "failed"]
    error: str | None = None
    progress: float | None = None
    current_seconds: float | None = None
    total_seconds: float | None = None

    def to_dict(self) -> dict[str, str | float | None]:
        return asdict(self)
