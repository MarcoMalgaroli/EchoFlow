from fastapi import HTTPException

from transcriber.backend.models.media import InvalidMediaPath, MediaNotFound
from transcriber.backend.services.container import media_service


def get_input_tree() -> list[dict]:
    return media_service.input_tree()


def get_transcriptions_tree() -> list[dict]:
    return media_service.transcriptions_tree()


def get_transcription(path: str) -> str:
    try:
        return media_service.read_transcription(path)
    except InvalidMediaPath as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except MediaNotFound as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
