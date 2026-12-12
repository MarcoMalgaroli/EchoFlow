from pathlib import Path

from fastapi.responses import FileResponse


FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"


def get_home_page() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "views" / "index.html")


def get_transcriptions_page() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "views" / "transcriptions.html")
