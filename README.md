# Michigan Legislature Transcriber

Monitors the Michigan House and Senate video archives, downloads newly published
hearing recordings, extracts their audio, and transcribes them to timestamped JSON.

## How it works

A single Python process runs a cycle on a fixed interval. Each cycle:

1. **Detect** — polls both sources for their current listings.
2. **Download** — fetches videos not yet processed (via `yt-dlp`).
3. **Extract** — pulls mono 16 kHz audio out of the video (via `ffmpeg`).
4. **Transcribe** — runs `faster-whisper` locally, writing JSON with per-segment timestamps.

Every video is a row in SQLite. Work is selected by **status**, not by an in-memory
queue, so the pipeline is safe to invoke repeatedly and recovers from crashes without
manual intervention.

```
discovered → downloading → downloaded → extracting audio
           → extracted audio → transcribing → transcribed
                                    ↓
                              failed  (after MAX_ATTEMPTS)
```

**Idempotency.** Discovery uses `INSERT OR IGNORE` on a primary key of
`{source}:{source_video_id}`, so re-polling a known video is a no-op. Each worker only
claims rows in its stage's starting status, so completed work is never redone. Files are
written to a `.partial` name and atomically renamed on completion — any file without
"partial" in its name is complete by definition.

**Failure handling.** Per-video failures are contained: the error text is recorded in
`last_error`, `attempts` is incremented, and the row is returned to its stage's retry
status. After `MAX_ATTEMPTS` the row parks at `failed` (a dead-letter queue) and is
skipped thereafter. Retries happen on subsequent cycles rather than in a tight loop,
which gives transient failures natural spacing.

**Crash recovery.** On startup, `reconcile_failures` deletes all `.partial` files and
all intermediate audio, then resets any row stuck mid-stage back to a status whose
prerequisites verifiably exist on disk. Killing the process at any point and restarting
it is a supported operation.

## Sources

| | Michigan Senate | Michigan House |
|---|---|---|
| Listing | Undocumented JSON API behind the Castus SPA (POST with channel id + pagination) | Server-rendered HTML, parsed with BeautifulSoup |
| Media | HLS playlist, URL templated from the video id | Direct MP4, URL templated from the filename |
| Identifier | Castus ObjectId | Archive filename |

Both adapters return the same `FoundVideo` record, so nothing downstream knows which
chamber a video came from. Adding a third source means writing one adapter file and
adding it to the tuple in `main.py`.

## Running it

Requires Python 3.12+ and `ffmpeg` on PATH.

```bash
pip install -r requirements.txt

python -m data_flow.main          # resident process, polls on an interval
python -m data_flow.main --once   # single cycle, for cron / Task Scheduler / Lambda
```

Both modes run identical code; the scheduler is a deployment detail because the pipeline
is idempotent either way.

Output lands in `data_storage/`:

```
data_storage/
├── state.db          # video registry and status
├── videos/           # downloaded source video
├── audio/            # transient WAV (always empty at rest)
└── transcriptions/   # deliverable JSON
```

Inspect progress at any time:

```bash
sqlite3 data_storage/state.db "SELECT source, status, COUNT(*) FROM videos GROUP BY source, status"
sqlite3 data_storage/state.db "SELECT title, attempts, last_error FROM videos WHERE status='failed'"
```

## Configuration

All tunables live in `data_flow/config.py`: poll interval, lookback window
(`LOOKBACK_DAYS`, default 60), per-cycle limits for each stage, `MAX_ATTEMPTS`, Whisper
model size, and transcription chunk length.

## Notable decisions

**SQLite over Postgres.** One writer, a few rows per hearing, no operational overhead,
ACID transactions for status changes, and the entire system state is one inspectable
file. The schema ports to Postgres unchanged if this ever needed concurrent workers, at
which point claiming would move to a single `UPDATE ... WHERE status = ?` statement (or
`SELECT ... FOR UPDATE SKIP LOCKED`).

**In-process scheduling over cron.** The Whisper model loads once and stays resident
across cycles rather than being re-initialized per invocation; a long transcription
naturally delays the next cycle instead of overlapping with it; and the behavior is
identical on every platform. `--once` preserves the external-scheduler path.

**No retry loop.** Retries are an emergent property of the queue: a failed row returns
to a pending status and is re-served on a later cycle, up to a bounded count. The attempt
count lives in the database, so a crash mid-retry loses nothing.

**Audio chunking.** Whisper's feature extraction allocates memory proportional to audio
length and fails outright on multi-hour sessions. Audio is split into 30-minute pieces
via ffmpeg, transcribed sequentially, and segment timestamps are offset back into a
single continuous timeline.

**TLS.** `house.mi.gov` serves an incomplete certificate chain. Browsers mask this;
strict clients do not. Discovery uses `truststore` to verify against the OS trust store;
downloads pass a bundled intermediate to the `yt-dlp` subprocess, since SSL context does
not cross process boundaries. See `certs/README.md`.

## Known limitations

- Some Senate listings reference media that was never successfully processed upstream
  (verified by attempting playback on the source site). These fail every attempt and park
  at `failed`; no client-side remediation exists.
- CPU transcription is slow — a multi-hour hearing takes hours with the `base` model.
  Model size is a config knob; GPU or a hosted API would be the production answer.
- Chunk boundaries can clip a word every 30 minutes. Overlap-and-merge windows would fix
  this and were left out deliberately.
- Schema changes during development are handled by deleting `state.db` and letting it
  rebuild, since all state is re-derivable from the sources. Production would need real
  migrations.
- Not containerized. The deployment shape would be `python:3.12-slim` + `ffmpeg` +
  `requirements.txt`, one volume mounted at `data_storage/`, `restart: unless-stopped`,
  and the Whisper model baked into the image so the first run doesn't have to fetch it.
