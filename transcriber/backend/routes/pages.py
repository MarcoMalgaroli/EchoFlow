from fastapi import APIRouter
from fastapi.responses import FileResponse

from transcriber.backend.controllers.page_controller import (
    get_home_page,
    get_transcriptions_page,
)


router = APIRouter()


@router.get("/")
def home() -> FileResponse:
    return get_home_page()


@router.get("/transcriptions")
def transcriptions_page() -> FileResponse:
    return get_transcriptions_page()
