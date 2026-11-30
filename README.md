# VocalNotes

VocalNotes helps learners capture spoken explanations and turn them into
summaries and simple diagrams. Recordings and notes are stored in the library
volume; Groq is only needed for transcription and study-material generation.

## Run with Docker

From the project root:

```sh
docker compose up --build
```

Open [http://localhost:8000](http://localhost:8000). The app starts and its main
screen is usable without a `.env` file or API key. Recording, creating folders,
and saving notes work without Groq. If generation is requested without a key,
the app explains that `GROQ_API_KEY` is required.

To enable transcription and generation, either export `GROQ_API_KEY` in the
shell before starting Compose or copy `.env.example` to `.env` and set the key.
If your key is already in `backend/.env`, start Compose with
`docker compose --env-file backend/.env up --build`; Compose does not load that
nested file automatically.
The Compose setup keeps library data in the `vocalnotes_data` named volume.

## Run the desktop app

Install the Python dependencies, build the frontend, then run the desktop entry
point:

```powershell
python -m pip install -r backend\requirements.txt
Push-Location frontend
npm install
npm run build
Pop-Location
python backend\app.py
```

See [backend/README.md](./backend/README.md) for provider configuration and
additional details.
