# VocalNotes

**Turn what you say into study notes you can use again.**

VocalNotes is a voice-first study app. Create a folder for a subject, record
your explanation, and get a short summary, five key points, and a simple
diagram. You can play your recording and return to your notes later.

## The problem

Students often record lectures or write long notes, but it can be hard to find
the important ideas and review them later. Rewriting notes takes time, and
spoken explanations can be lost after a class or study session.

## The solution

VocalNotes lets you explain a topic out loud. It turns your recording into
organized study material and keeps it with the note you created. This gives
you a quick way to review the main ideas in your own words.

## What it can do

- Record, pause, save, and replay a voice note.
- Organize notes into folders.
- Generate a short summary, five key points, and a step-by-step diagram.
- Search your notes.
- Save the library in Docker so it remains after the app restarts.

## How it works

1. Record your voice in the app.
2. VocalNotes saves the recording with your selected note.
3. When you generate study material, the audio is sent to Groq's Whisper
   transcription service.
4. The transcript is sent to the configured Groq language model.
5. VocalNotes saves the generated summary and diagram with your note.

An internet connection and a Groq API key are needed for transcription and
generation. The app itself can start without a key, but those AI features will
show a message until a key is configured.

## Run the web app with Docker

Docker is the recommended way to try VocalNotes. Docker builds the frontend and
backend and runs them together.

### 1. Install Docker Desktop

Install Docker Desktop for Windows, start it, and wait until it says the Docker
engine is running.

### 2. Download the project

Open PowerShell and run:

```powershell
git clone https://github.com/asxrafali0975/VocalNotes-hackathon.git
cd VocalNotes-hackathon
```

### 3. Add a Groq API key (optional)

You can skip this step to open the app and explore its interface. A key is
required to generate summaries and diagrams.

Copy the example settings file:

```powershell
Copy-Item .env.example .env
notepad .env
```

Replace `your-groq-api-key` with your own key, then save the file. The key must
be on a line like this:

```text
GROQ_API_KEY=your-real-key
```

Keep `.env` private. It is excluded from Git; never paste your key into GitHub
or share it in screenshots.

The other settings in `.env.example` are:

- `PORT` sets the web app port. The default is `8000`.
- `GROQ_MODEL` selects the language model used to create study material.
- `GROQ_TRANSCRIPTION_MODEL` selects the audio transcription model.
- `VOCALNOTES_DATA_DIR` is the Docker data path. Keep `/data` for the standard
  setup so saved notes remain in the Docker volume.

If you already keep your key in `backend\.env`, start Docker with:

```powershell
docker compose --env-file backend\.env up --build
```

### 4. Start VocalNotes

From the project folder, run:

```powershell
docker compose up --build
```

The first build may take a few minutes. Leave this PowerShell window open while
you use the app.

### 5. Open the app

Visit [http://localhost:8000](http://localhost:8000) in your browser.

## Use VocalNotes

1. Click **New folder** and give the folder a name, such as `Biology`.
2. Click **Add file** beside the folder and name the topic, such as `Cell
   structure`.
3. Select the new file and click **New voice note**.
4. Allow microphone access when your browser asks.
5. Explain the topic. Use **Pause** if you need a break, then click **Save
   note** when you are finished.
6. With a Groq key configured, VocalNotes creates the summary and diagram.
   You can also click **Generate summary & diagram** beside a saved recording
   to try again.
7. Use the play button to listen to your recording or search to find a note.

AI-generated notes may be incomplete or incorrect. Check important facts
against your course material.

## Stop the app and keep your notes

Press `Ctrl+C` in the PowerShell window to stop the foreground Docker app, or
run this in another PowerShell window:

```powershell
docker compose down
```

Your library is stored in a Docker volume and is kept when you stop the app.
**Do not run `docker compose down -v` unless you want to delete that saved
library.**

## Optional: run the Windows desktop app

The project also supports a Windows desktop window. Install Python 3.12, Node.js
22, and the Microsoft Edge WebView2 Runtime first. From the project folder, run:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
Push-Location frontend
npm install
npm run build
Pop-Location
python backend\app.py
```

Set `GROQ_API_KEY` in the project-root `.env` or `backend\.env` before using AI
generation in the desktop app.

## Troubleshooting

- **Docker cannot connect to its engine:** Start Docker Desktop and wait for
  the engine to finish starting, then run the Docker command again.
- **“Groq API key not set”:** Check that `.env` has a non-empty
  `GROQ_API_KEY=...` line. Restart Docker after changing the file.
- **Port 8000 is already in use:** In PowerShell, run
  `$env:PORT=8001` before `docker compose up --build`, then open
  `http://localhost:8001`.
- **The app looks unchanged after an update:** Refresh the browser with
  `Ctrl+F5`.

## Privacy and prototype limits

VocalNotes is a hackathon prototype and does not have user accounts or
per-person libraries. On a public server, visitors may share the same library.
Do not store private recordings on a public deployment. When you request AI
generation, your audio and its transcript are sent to Groq for processing.

## Built with

- React and Vite for the web interface.
- FastAPI and Python for the backend.
- Groq Whisper for transcription and a Groq language model for study materials.
- Docker Compose for running the web app.
