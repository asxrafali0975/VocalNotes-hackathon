import base64
import binascii
import json
import re
import shutil
import uuid
from pathlib import Path
from threading import RLock


class LibraryStore:
    def __init__(self, root: Path):
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.metadata_path = self.root / ".vocalnotes-library.json"
        self._lock = RLock()
        self._data = self._load()

    def _load(self):
        if not self.metadata_path.exists():
            return {"folders": [], "notes": []}
        try:
            data = json.loads(self.metadata_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise RuntimeError(f"Could not read the VocalNotes library: {error}") from error
        if not isinstance(data, dict) or not isinstance(data.get("folders"), list) or not isinstance(data.get("notes"), list):
            raise RuntimeError("The VocalNotes library file has an invalid format.")
        return data

    def _save(self):
        temporary_path = self.metadata_path.with_suffix(".tmp")
        temporary_path.write_text(json.dumps(self._data, indent=2), encoding="utf-8")
        temporary_path.replace(self.metadata_path)

    @staticmethod
    def _validate_name(name):
        if not isinstance(name, str):
            raise ValueError("A folder or note name is required.")
        clean_name = name.strip()
        if not clean_name or clean_name in {".", ".."}:
            raise ValueError("Enter a non-empty name.")
        if len(clean_name) > 100 or re.search(r'[<>:"/\\|?*\x00-\x1f]', clean_name):
            raise ValueError("Names must be 1–100 characters and cannot contain \\ / : * ? \" < > |.")
        if clean_name.endswith((".", " ")):
            raise ValueError("Names cannot end with a period or space.")
        if re.fullmatch(r"(?i)(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?", clean_name):
            raise ValueError("That name is reserved by Windows.")
        return clean_name

    def _folder(self, folder_id):
        for folder in self._data["folders"]:
            if folder["id"] == folder_id:
                return folder
        raise ValueError("That folder no longer exists.")

    def _folder_path(self, folder_id):
        folder = self._folder(folder_id)
        folder_path = (self.root / self._validate_name(folder["name"])).resolve()
        if folder_path.parent != self.root:
            raise ValueError("The folder path is outside the selected library.")
        return folder_path

    def _note(self, note_id):
        for note in self._data["notes"]:
            if note["id"] == note_id:
                return note
        raise ValueError("That file no longer exists.")

    def get_note(self, note_id):
        with self._lock:
            return self._public_note(self._note(note_id))

    def _public_note(self, note):
        return {
            "id": note["id"],
            "title": note["name"],
            "updated": note.get("updated", "Just now"),
            "duration": note.get("duration", "0:00"),
            "audioKey": note.get("audio_name") is not None,
            "textNotes": note.get("text_notes", ""),
            "shortSummary": note.get("short_summary"),
            "summary": note.get("summary_points"),
            "diagram": note.get("diagram"),
        }

    def get_library(self):
        with self._lock:
            return {
                "folders": [
                    {
                        "id": folder["id"],
                        "name": folder["name"],
                        "color": folder.get("color", "blue"),
                        "topics": [
                            self._public_note(note)
                            for note in self._data["notes"]
                            if note["folder_id"] == folder["id"]
                        ],
                    }
                    for folder in self._data["folders"]
                ]
            }

    def create_folder(self, name):
        clean_name = self._validate_name(name)
        with self._lock:
            if any(folder["name"].casefold() == clean_name.casefold() for folder in self._data["folders"]):
                raise ValueError("A folder with that name already exists.")
            (self.root / clean_name).mkdir()
            folder = {"id": str(uuid.uuid4()), "name": clean_name, "color": "blue"}
            self._data["folders"].append(folder)
            try:
                self._save()
            except OSError:
                (self.root / clean_name).rmdir()
                self._data["folders"].remove(folder)
                raise
            return folder

    def create_note(self, folder_id, name):
        clean_name = self._validate_name(name)
        with self._lock:
            folder_path = self._folder_path(folder_id)
            if any(
                note["folder_id"] == folder_id and note["name"].casefold() == clean_name.casefold()
                for note in self._data["notes"]
            ):
                raise ValueError("A file with that name already exists in this folder.")
            note = {
                "id": str(uuid.uuid4()),
                "name": clean_name,
                "folder_id": folder_id,
                "duration": "0:00",
                "updated": "Just now",
                "audio_name": None,
                "text_notes": "",
            }
            note_path = folder_path / f"{clean_name}.vnote"
            note_path.write_text(json.dumps({"id": note["id"], "name": clean_name}), encoding="utf-8")
            self._data["notes"].append(note)
            try:
                self._save()
            except OSError:
                note_path.unlink(missing_ok=True)
                self._data["notes"].remove(note)
                raise
            return self._public_note(note)

    def save_recording(self, note_id, encoded_audio, mime_type, seconds):
        if not isinstance(mime_type, str):
            raise ValueError("The recording format is missing.")
        if not isinstance(encoded_audio, str):
            raise ValueError("The recording data is missing.")
        mime_type = mime_type.split(";", 1)[0].strip().lower()
        extensions = {
            "audio/webm": ".webm",
            "audio/ogg": ".ogg",
            "audio/mp4": ".m4a",
            "audio/wav": ".wav",
            "audio/x-wav": ".wav",
        }
        extension = extensions.get(mime_type)
        if not extension:
            raise ValueError("This browser produced an unsupported audio format.")
        try:
            audio_data = base64.b64decode(encoded_audio, validate=True)
        except (binascii.Error, ValueError) as error:
            raise ValueError("The recording data was invalid.") from error
        if not audio_data:
            raise ValueError("The recording is empty.")
        formatted_duration = self._format_duration(seconds)
        with self._lock:
            note = self._note(note_id)
            folder_path = self._folder_path(note["folder_id"])
            audio_name = f"{self._validate_name(note['name'])}{extension}"
            audio_path = folder_path / audio_name
            temporary_path = audio_path.with_name(f".{note_id}.recording.tmp")
            previous_audio = note.get("audio_name")
            previous_note = dict(note)
            backup_path = audio_path.with_name(f".{note_id}.recording.backup")
            if audio_path.exists() and previous_audio != audio_name:
                raise ValueError("A file with this audio filename already exists.")
            try:
                if previous_audio == audio_name and audio_path.exists():
                    shutil.copy2(audio_path, backup_path)
                temporary_path.write_bytes(audio_data)
                temporary_path.replace(audio_path)
                note["audio_name"] = audio_name
                note["duration"] = formatted_duration
                note["updated"] = "Just now"
                self._save()
            except OSError:
                temporary_path.unlink(missing_ok=True)
                if backup_path.exists():
                    backup_path.replace(audio_path)
                elif previous_audio != audio_name:
                    audio_path.unlink(missing_ok=True)
                note.clear()
                note.update(previous_note)
                raise
            finally:
                backup_path.unlink(missing_ok=True)
            if previous_audio and previous_audio != audio_name:
                (folder_path / previous_audio).unlink(missing_ok=True)
            return self._public_note(note)

    def load_recording(self, note_id):
        with self._lock:
            note = self._note(note_id)
            audio_name = note.get("audio_name")
            if not audio_name:
                raise ValueError("No recording exists for this file.")
            if Path(audio_name).name != audio_name:
                raise RuntimeError("The recording path in the library is invalid.")
            audio_path = self._folder_path(note["folder_id"]) / audio_name
            try:
                contents = audio_path.read_bytes()
            except OSError as error:
                raise RuntimeError(f"Could not read this recording: {error}") from error
            mime_type = {
                ".webm": "audio/webm",
                ".ogg": "audio/ogg",
                ".m4a": "audio/mp4",
                ".wav": "audio/wav",
            }[audio_path.suffix]
            return {"data": base64.b64encode(contents).decode("ascii"), "mime_type": mime_type}

    def update_note(self, note_id, text_notes):
        if not isinstance(text_notes, str):
            raise ValueError("Note content must be text.")
        with self._lock:
            note = self._note(note_id)
            previous_value = note.get("text_notes", "")
            note["text_notes"] = text_notes
            try:
                self._save()
            except OSError:
                note["text_notes"] = previous_value
                raise
            return self._public_note(note)

    def save_study_material(self, note_id, material):
        if not isinstance(material, dict):
            raise ValueError("Generated study material must be an object.")
        fields = {
            "short_summary": material.get("short_summary"),
            "summary_points": material.get("summary_points"),
            "diagram": material.get("diagram"),
            "quiz": material.get("quiz"),
        }
        if (
            not isinstance(fields["short_summary"], str)
            or not fields["short_summary"].strip()
            or not isinstance(fields["summary_points"], list)
            or not all(isinstance(point, str) and point.strip() for point in fields["summary_points"])
            or len(fields["summary_points"]) != 5
            or not isinstance(fields["diagram"], list)
            or not all(isinstance(step, str) and step.strip() for step in fields["diagram"])
            or not 4 <= len(fields["diagram"]) <= 6
        ):
            raise ValueError("Generated study material has an invalid format.")

        with self._lock:
            note = self._note(note_id)
            folder_path = self._folder_path(note["folder_id"])
            note_path = folder_path / f"{self._validate_name(note['name'])}.vnote"
            previous_note = dict(note)
            previous_note_file = note_path.read_bytes()
            try:
                note.update(fields)
                note.pop("transcript", None)
                note.pop("quiz", None)
                note["updated"] = "Just now"
                temporary_path = note_path.with_suffix(".tmp")
                temporary_path.write_text(
                    json.dumps(note, indent=2),
                    encoding="utf-8",
                )
                temporary_path.replace(note_path)
                self._save()
            except OSError as error:
                temporary_path = note_path.with_suffix(".tmp")
                temporary_path.unlink(missing_ok=True)
                note.clear()
                note.update(previous_note)
                try:
                    note_path.write_bytes(previous_note_file)
                    self._save()
                except OSError as rollback_error:
                    raise RuntimeError(
                        f"Could not save study material and could not restore the previous file: {rollback_error}"
                    ) from error
                raise
            return self._public_note(note)

    @staticmethod
    def _format_duration(seconds):
        try:
            duration = max(0, int(seconds))
        except (TypeError, ValueError):
            raise ValueError("Recording duration must be a non-negative number.")
        return f"{duration // 60}:{duration % 60:02d}"
