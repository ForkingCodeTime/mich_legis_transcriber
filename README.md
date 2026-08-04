Michigan Legislature Transcriber

Monitors the Michigan House and Senate video archives, downloads newly published hearing recordings, extracts their audio, and transcribes them to timestamped JSON.

How it works

A single Python process runs a cycle on a fixed interval. Each cycle:

Detect — polls both sources for their current listings.
Download — fetches videos not yet processed (via yt-dlp).
Extract — pulls mono 16 kHz audio out of the video (via ffmpeg).
Transcribe — runs faster-whisper locally, writing JSON with per-segment timestamps.

Every video is a row in SQLite. Work is selected by status, not by an in-memory queue, so the pipeline is safe to invoke repeatedly and recovers from crashes without manual intervention.

Running it

Requires Python 3.12+ and ffmpeg on PATH.

bash
pip install -r requirements.txt

python -m data_flow.main # resident process, polls on an interval
python -m data_flow.main --once # single cycle, for cron / Task Scheduler / Lambda

Both modes run identical code; the scheduler is a deployment detail because the pipeline is idempotent either way.

Output lands in data_storage/:

data_storage/
├── state.db # video registry and status
├── videos/ # downloaded source video
├── audio/ # transient WAV (always empty at rest)
└── transcriptions/ # deliverable JSON

Inspect progress at any time:

bash
sqlite3 data_storage/state.db "SELECT source, status, COUNT(\*) FROM videos GROUP BY source, status"
sqlite3 data_storage/state.db "SELECT title, attempts, last_error FROM videos WHERE status='failed'"
Configuration

All tunables live in data_flow/config.py: poll interval, lookback window (LOOKBACK_DAYS, default 60), per-cycle limits for each stage, MAX_ATTEMPTS, Whisper model size, and transcription chunk length.

Known limitations
Some Senate listings reference media that was never successfully processed upstream (verified by attempting playback on the source site). These fail every attempt and park at failed; no client-side remediation exists.
CPU transcription is slow — a multi-hour hearing takes hours with the base model. Model size is a config knob; GPU or a hosted API would be the production answer.
Chunk boundaries can clip a word every 30 minutes. Overlap-and-merge windows would fix this and were left out deliberately.
Schema changes during development are handled by deleting state.db and letting it rebuild, since all state is re-derivable from the sources. Production would need real migrations.
Not containerized. The deployment shape would be python:3.12-slim + ffmpeg + requirements.txt, one volume mounted at data_storage/, restart: unless-stopped, and the Whisper model baked into the image so the first run doesn't have to fetch it.
