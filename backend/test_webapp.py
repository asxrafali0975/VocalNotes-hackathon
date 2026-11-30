import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from storage import LibraryStore
from webapp import create_app


class WebAppTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.store = LibraryStore(Path(self.temporary_directory.name))
        self.client = TestClient(create_app(store=self.store))

    def tearDown(self):
        self.temporary_directory.cleanup()

    def test_main_screen_and_library_are_available_without_groq_key(self):
        with patch.dict(os.environ, {"GROQ_API_KEY": ""}):
            page = self.client.get("/")
            library = self.client.get("/api/library")

        self.assertEqual(page.status_code, 200)
        self.assertIn("VocalNotes", page.text)
        self.assertEqual(library.status_code, 200)
        self.assertEqual(library.json(), {"folders": []})

    def test_browser_api_creates_and_saves_a_recording(self):
        folder_response = self.client.post("/api/folders", json={"name": "Biology"})
        folder_id = folder_response.json()["id"]
        note_response = self.client.post(
            f"/api/folders/{folder_id}/notes",
            json={"name": "Photosynthesis"},
        )
        note_id = note_response.json()["id"]

        saved = self.client.post(
            f"/api/notes/{note_id}/recording",
            json={
                "data": "YXVkaW8=",
                "mime_type": "audio/webm",
                "seconds": 12,
            },
        )
        loaded = self.client.get(f"/api/notes/{note_id}/recording")

        self.assertEqual(folder_response.status_code, 200)
        self.assertEqual(note_response.status_code, 200)
        self.assertEqual(saved.status_code, 200)
        self.assertTrue(saved.json()["audioKey"])
        self.assertEqual(loaded.json(), {"data": "YXVkaW8=", "mime_type": "audio/webm"})

    def test_missing_groq_key_has_a_clear_generation_message(self):
        folder = self.store.create_folder("Biology")
        note = self.store.create_note(folder["id"], "Photosynthesis")
        self.store.save_recording(note["id"], "YXVkaW8=", "audio/webm", 12)

        with patch(
            "webapp.generate_study_material_with_timeout",
            side_effect=RuntimeError("Groq is not configured."),
        ):
            response = self.client.post(
                f"/api/notes/{note['id']}/study-material",
            )

        self.assertEqual(response.status_code, 503)
        self.assertIn("GROQ_API_KEY", response.json()["detail"])


if __name__ == "__main__":
    unittest.main()
