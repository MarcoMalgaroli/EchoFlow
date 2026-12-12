from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from transcriber.backend.controllers.page_controller import FRONTEND_DIR
from transcriber.backend.routes.media import router as media_router
from transcriber.backend.routes.pages import router as pages_router
from transcriber.backend.routes.queue import router as queue_router


app = FastAPI(title="Videolesson Transcriber")
app.mount("/static", StaticFiles(directory=FRONTEND_DIR / "public"), name="static")
app.include_router(pages_router)
app.include_router(media_router)
app.include_router(queue_router)
