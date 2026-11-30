import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from generation import generate_study_material_with_timeout
from storage import LibraryStore

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIST = PROJECT_ROOT / "frontend" / "dist"


class FolderRequest(BaseModel):
    name: str


class NoteRequest(BaseModel):
    name: str


class RecordingRequest(BaseModel):
    data: str
    mime_type: str
    seconds: float


class NoteUpdateRequest(BaseModel):
    text_notes: str


def _library_store(request: Request) -> LibraryStore:
    store = request.app.state.store
    if store is None:
        storage_path = Path(request.app.state.storage_path)
        store = LibraryStore(storage_path)
        request.app.state.store = store
    return store


def _bad_request(error: ValueError) -> None:
    raise HTTPException(status_code=400, detail=str(error)) from error


def create_app(store: LibraryStore | None = None, frontend_dist: Path = FRONTEND_DIST) -> FastAPI:
    application = FastAPI(title="VocalNotes")
    application.state.store = store
    application.state.storage_path = os.getenv(
        "VOCALNOTES_DATA_DIR",
        str(Path.home() / ".vocalnotes"),
    )

    @application.get("/api/health")
    def health():
        return {"status": "ok"}

    @application.get("/api/library")
    def get_library(request: Request):
        return _library_store(request).get_library()

    @application.post("/api/folders")
    def create_folder(body: FolderRequest, request: Request):
        try:
            return _library_store(request).create_folder(body.name)
        except ValueError as error:
            _bad_request(error)

    @application.post("/api/folders/{folder_id}/notes")
    def create_note(folder_id: str, body: NoteRequest, request: Request):
        try:
            return _library_store(request).create_note(folder_id, body.name)
        except ValueError as error:
            _bad_request(error)

    @application.post("/api/notes/{note_id}/recording")
    def save_recording(note_id: str, body: RecordingRequest, request: Request):
        try:
            return _library_store(request).save_recording(
                note_id,
                body.data,
                body.mime_type,
                body.seconds,
            )
        except ValueError as error:
            _bad_request(error)

    @application.get("/api/notes/{note_id}/recording")
    def load_recording(note_id: str, request: Request):
        try:
            return _library_store(request).load_recording(note_id)
        except ValueError as error:
            _bad_request(error)

    @application.put("/api/notes/{note_id}")
    def update_note(note_id: str, body: NoteUpdateRequest, request: Request):
        try:
            return _library_store(request).update_note(note_id, body.text_notes)
        except ValueError as error:
            _bad_request(error)

    @application.post("/api/notes/{note_id}/study-material")
    def generate_study_material(note_id: str, request: Request):
        library = _library_store(request)
        try:
            note = library.get_note(note_id)
            recording = library.load_recording(note_id)
        except ValueError as error:
            _bad_request(error)

        try:
            material = generate_study_material_with_timeout(
                note["title"],
                recording["data"],
                recording["mime_type"],
            )
        except TimeoutError as error:
            raise HTTPException(status_code=504, detail=str(error)) from error
        except RuntimeError as error:
            if "not configured" in str(error).lower():
                raise HTTPException(
                    status_code=503,
                    detail="Groq API key not set. Add GROQ_API_KEY to enable study material generation.",
                ) from error
            raise HTTPException(status_code=502, detail=str(error)) from error

        try:
            return library.save_study_material(note_id, material)
        except ValueError as error:
            raise HTTPException(status_code=502, detail=str(error)) from error

    if frontend_dist.is_dir():
        application.mount(
            "/",
            StaticFiles(directory=str(frontend_dist), html=True),
            name="frontend",
        )

    return application


app = create_app()
