import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

import webview

from generation import generate_study_material_with_timeout
from storage import LibraryStore


class VocalNotesApi:
    def __init__(self, store):
        self.store = store

    def get_library(self):
        return self.store.get_library()

    def create_folder(self, name):
        return self.store.create_folder(name)

    def create_note(self, folder_id, name):
        return self.store.create_note(folder_id, name)

    def save_recording(self, note_id, data, mime_type, seconds):
        return self.store.save_recording(note_id, data, mime_type, seconds)

    def load_recording(self, note_id):
        return self.store.load_recording(note_id)

    def update_note(self, note_id, text_notes):
        return self.store.update_note(note_id, text_notes)

    def generate_study_material(self, note_id):
        note = self.store.get_note(note_id)
        recording = self.store.load_recording(note_id)
        material = generate_study_material_with_timeout(
            note["title"],
            recording["data"],
            recording["mime_type"],
        )
        return self.store.save_study_material(note_id, material)


def choose_storage_folder():
    dialog_root = tk.Tk()
    dialog_root.withdraw()
    dialog_root.attributes("-topmost", True)
    try:
        return filedialog.askdirectory(
            parent=dialog_root,
            title="Choose where VocalNotes should store your folders and recordings",
            mustexist=True,
        )
    finally:
        dialog_root.destroy()


def main():
    storage_path = choose_storage_folder()
    if not storage_path:
        return

    project_root = Path(__file__).resolve().parent.parent
    app_page = project_root / "frontend" / "dist" / "index.html"
    if not app_page.is_file():
        messagebox.showerror(
            "VocalNotes is not built",
            "Build the frontend first by running `npm run build` in the frontend folder.",
        )
        return

    try:
        store = LibraryStore(Path(storage_path))
    except (OSError, RuntimeError) as error:
        messagebox.showerror("Could not open VocalNotes storage", str(error))
        return

    webview.create_window(
        "VocalNotes",
        app_page.as_uri(),
        js_api=VocalNotesApi(store),
        width=1360,
        height=900,
        min_size=(900, 600),
    )
    webview.start()


if __name__ == "__main__":
    main()
