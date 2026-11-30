import json
import tempfile
import unittest
from pathlib import Path

from storage import LibraryStore


class LibraryStoreTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        self.store = LibraryStore(self.root)

    def tearDown(self):
        self.temporary_directory.cleanup()

    def test_library_and_empty_notes_persist(self):
        folder = self.store.create_folder("Python")
        note = self.store.create_note(folder["id"], "Loops")

        reopened = LibraryStore(self.root)
        library = reopened.get_library()

        self.assertEqual(library["folders"][0]["name"], "Python")
        self.assertEqual(library["folders"][0]["topics"][0]["title"], "Loops")
        self.assertFalse(library["folders"][0]["topics"][0]["audioKey"])
        self.assertTrue((self.root / "Python" / "Loops.vnote").is_file())
        self.assertEqual(note["duration"], "0:00")

    def test_recording_is_saved_and_loaded_from_selected_folder(self):
        folder = self.store.create_folder("Python")
        note = self.store.create_note(folder["id"], "Loops")

        updated = self.store.save_recording(note["id"], "YXVkaW8=", "audio/webm", 83)

        self.assertTrue(updated["audioKey"])
        self.assertEqual(updated["duration"], "1:23")
        self.assertEqual(
            self.store.load_recording(note["id"]),
            {"data": "YXVkaW8=", "mime_type": "audio/webm"},
        )
        self.assertEqual((self.root / "Python" / "Loops.webm").read_bytes(), b"audio")

    def test_invalid_names_and_duplicate_entries_are_rejected(self):
        with self.assertRaises(ValueError):
            self.store.create_folder("../outside")
        folder = self.store.create_folder("Python")
        with self.assertRaises(ValueError):
            self.store.create_folder("python")
        self.store.create_note(folder["id"], "Loops")
        with self.assertRaises(ValueError):
            self.store.create_note(folder["id"], "loops")

    def test_rerecording_and_text_notes_persist(self):
        folder = self.store.create_folder("Python")
        note = self.store.create_note(folder["id"], "Loops")
        self.store.save_recording(note["id"], "b2xk", "audio/webm", 12)

        updated = self.store.save_recording(note["id"], "bmV3", "audio/webm;codecs=opus", 95)
        self.store.update_note(note["id"], "Remember the loop condition.")

        reopened = LibraryStore(self.root)
        saved_note = reopened.get_library()["folders"][0]["topics"][0]
        self.assertEqual(updated["duration"], "1:35")
        self.assertEqual(reopened.load_recording(note["id"])["data"], "bmV3")
        self.assertEqual(saved_note["textNotes"], "Remember the loop condition.")
        self.assertEqual((self.root / "Python" / "Loops.webm").read_bytes(), b"new")

    def test_generated_study_material_persists_in_note_file_and_library(self):
        folder = self.store.create_folder("Biology")
        note = self.store.create_note(folder["id"], "Photosynthesis")
        material = {
            "short_summary": "Plants convert light into chemical energy.",
            "summary_points": ["Light is absorbed"] * 5,
            "diagram": ["Light", "Chlorophyll", "Glucose", "Oxygen"],
        }

        updated = self.store.save_study_material(note["id"], material)
        reopened = LibraryStore(self.root)
        saved = reopened.get_library()["folders"][0]["topics"][0]
        note_file = json.loads((self.root / "Biology" / "Photosynthesis.vnote").read_text(encoding="utf-8"))

        self.assertEqual(updated["shortSummary"], material["short_summary"])
        self.assertEqual(saved["summary"], material["summary_points"])
        self.assertEqual(saved["diagram"], material["diagram"])
        self.assertEqual(note_file["short_summary"], material["short_summary"])
        self.assertNotIn("quiz", saved)
        self.assertNotIn("transcript", saved)

    def test_recording_does_not_overwrite_an_unmanaged_file(self):
        folder = self.store.create_folder("Python")
        note = self.store.create_note(folder["id"], "Loops")
        existing_file = self.root / "Python" / "Loops.webm"
        existing_file.write_bytes(b"keep")

        with self.assertRaises(ValueError):
            self.store.save_recording(note["id"], "bmV3", "audio/webm", 12)

        self.assertEqual(existing_file.read_bytes(), b"keep")


if __name__ == "__main__":
    unittest.main()
