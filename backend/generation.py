import base64
import multiprocessing
import os
from pathlib import Path
from queue import Empty

from dotenv import load_dotenv
from groq import Groq
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field, SecretStr, ValidationError

REQUEST_TIMEOUT_SECONDS = 90
MODEL_REQUEST_TIMEOUT_SECONDS = 75
TRANSCRIPTION_MODEL = "whisper-large-v3-turbo"
AUDIO_EXTENSIONS = {
    "audio/webm": ".webm",
    "audio/ogg": ".ogg",
    "audio/mp4": ".m4a",
    "audio/wav": ".wav",
    "audio/x-wav": ".wav",
}


class StudyMaterial(BaseModel):
    short_summary: str = Field(description="A concise overview in one or two sentences")
    summary_points: list[str] = Field(description="Five clear, concise key points")
    diagram: list[str] = Field(description="Four to six ordered steps for a simple flowchart")


def generate_study_material(note_title, audio_data, mime_type):
    backend_dir = Path(__file__).resolve().parent
    load_dotenv(backend_dir / ".env")
    load_dotenv(backend_dir.parent / ".env")
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Groq is not configured. Add GROQ_API_KEY=your-key to backend\\.env or the project .env file."
        )

    extension = AUDIO_EXTENSIONS.get(mime_type)
    if not extension:
        raise ValueError(f"Groq does not support this recording format: {mime_type}")
    try:
        audio_bytes = base64.b64decode(audio_data, validate=True)
    except (ValueError, TypeError) as error:
        raise ValueError("The recording data was invalid.") from error
    if not audio_bytes:
        raise ValueError("The recording is empty.")

    groq_client = Groq(
        api_key=api_key,
        timeout=MODEL_REQUEST_TIMEOUT_SECONDS,
        max_retries=0,
    )
    transcription = groq_client.audio.transcriptions.create(
        file=(f"recording{extension}", audio_bytes),
        model=os.getenv("GROQ_TRANSCRIPTION_MODEL", TRANSCRIPTION_MODEL),
        response_format="json",
    )
    transcript = transcription.text.strip()
    if not transcript:
        raise RuntimeError("Groq returned an empty transcript. Try recording your voice again.")

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "Create study material only from the provided voice transcript. Return one valid "
            "JSON object with exactly these keys: short_summary (a concise string), "
            "summary_points (an array of exactly five concise strings), and diagram (an "
            "array of four to six ordered strings). Do not use markdown or add other keys. "
            "Do not invent details that are not in the transcript.",
        ),
        (
            "human",
            "File title: {note_title}\n\nVoice transcript:\n{transcript}",
        ),
    ])
    model = ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        api_key=SecretStr(api_key),
        temperature=0.2,
        timeout=MODEL_REQUEST_TIMEOUT_SECONDS,
        max_retries=0,
        model_kwargs={"response_format": {"type": "json_object"}},
    )
    response = model.invoke(
        prompt.format_messages(
            note_title=note_title,
            transcript=transcript,
        )
    )
    if not isinstance(response.content, str):
        raise RuntimeError("Groq returned a non-text study material response.")
    try:
        material = StudyMaterial.model_validate_json(response.content)
    except ValidationError as error:
        raise ValueError("Groq returned invalid JSON study material. Please retry.") from error
    if len(material.summary_points) != 5:
        raise ValueError("Groq must return exactly five summary points.")
    if not 4 <= len(material.diagram) <= 6:
        raise ValueError("Groq must return four to six diagram steps.")
    return material.model_dump()


def _generation_worker(result_queue, note_title, audio_data, mime_type):
    try:
        result_queue.put({
            "material": generate_study_material(note_title, audio_data, mime_type),
        })
    except Exception as error:
        api_key = os.getenv("GROQ_API_KEY")
        message = str(error)
        if api_key:
            message = message.replace(api_key, "[redacted]")
        result_queue.put({"error": f"{type(error).__name__}: {message}"})


def generate_study_material_with_timeout(
    note_title,
    audio_data,
    mime_type,
    timeout=REQUEST_TIMEOUT_SECONDS,
):
    context = multiprocessing.get_context("spawn")
    result_queue = context.Queue()
    worker = context.Process(
        target=_generation_worker,
        args=(result_queue, note_title, audio_data, mime_type),
    )
    worker.start()
    worker.join(timeout)
    if worker.is_alive():
        worker.terminate()
        worker.join()
        result_queue.close()
        result_queue.cancel_join_thread()
        worker.close()
        raise TimeoutError(f"Groq did not respond within {timeout} seconds.")

    try:
        result = result_queue.get(timeout=1)
    except Empty as error:
        raise RuntimeError(
            f"Groq processing stopped without a response (exit code {worker.exitcode})."
        ) from error
    finally:
        result_queue.close()
        result_queue.cancel_join_thread()
        worker.close()

    if "error" in result:
        raise RuntimeError(result["error"])
    return result["material"]
