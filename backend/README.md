# VocalNotes

## Run the web prototype

From the project root:

```sh
docker compose up --build
```

Open `http://localhost:8000`. The app starts without a `.env` file or Groq key;
recordings and notes work locally, while study-material generation displays a
key-not-set message until `GROQ_API_KEY` is configured. Docker stores the
library in the `vocalnotes_data` volume.

## Run the desktop app on Windows

```powershell
python -m pip install -r backend\requirements.txt
Push-Location frontend
npm install
npm run build
Pop-Location
python backend\app.py
```

The desktop window needs Microsoft Edge WebView2 Runtime. It is included with
most current Windows installations.

## Groq study materials

Copy the project-root `.env.example` to `.env` and set `GROQ_API_KEY` to your
Groq API key. The app also checks `backend\.env`. Keep `.env` private; it is
excluded from version control. `GROQ_MODEL` can select another model that
supports standard chat completions; `GROQ_TRANSCRIPTION_MODEL` can select
another Groq transcription model.

Create a file in a library folder and record your voice. When you save the
recording, VocalNotes sends it to Groq's Whisper transcription model, then sends
the transcript to the configured Groq language model to create a short summary,
five key points, and a flowchart. The recording and generated content are saved
with that file in the selected library folder. An internet connection is
required. Use **Generate summary & diagram** beside an existing recording to
create or regenerate its study material. Requests stop after 90 seconds if Groq
does not respond. The voice recording and transcript are sent to Groq for
processing.

To check the Groq API connection independently, run this from the project root:

```powershell
python backend\check_gemini_api.py
```

The check script keeps its existing filename and prints Groq's response; it
never prints the API key.
