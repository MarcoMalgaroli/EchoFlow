from fastapi import APIRouter
from fastapi.responses import PlainTextResponse

from transcriber.backend.controllers.media_controller import (
    get_input_tree,
    get_transcription,
    get_transcriptions_tree,
)


router = APIRouter(prefix="/api")


@router.get("/tree")
def input_tree() -> list[dict]:
    return get_input_tree()


@router.get("/transcriptions")
def transcriptions_tree() -> list[dict]:
    return get_transcriptions_tree()


@router.get("/transcriptions/{path:path}", response_class=PlainTextResponse)
def transcription(path: str) -> PlainTextResponse:
    return PlainTextResponse(get_transcription(path))
