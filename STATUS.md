# STATUS: ai-for-podcasters-guide

## What was built

A beginner-friendly manual and static HTML site for podcasters who want to use local AI for podcast production — offline, no subscriptions, no cloud privacy risks. Built by Asdale Dynamics, LLC for Dylan Asdale (*The Massive AI Manual*, dylanasdale.github.io).

**Components:**
- `idea.md` — problem/idea validation with `VERDICT: BUILD`
- `README.md` — project overview: purpose, 5 pillars, prerequisites, copy-paste Quick Start, step-by-step workflow table, project structure, documentation index, license
- `LICENSE` — MIT License, copyright line exactly `Copyright (c) 2026 Asdale Dynamics, LLC`
- `enhance-audio.py` — local vocal isolation/noise reduction via HTDemucs source separation (friendly error if dependencies are missing)
- `generate-shownotes.py` — show notes + chapter timestamps from an SRT transcript via a local LLM (Ollama/Llama3); falls back to deterministic template notes when Ollama is absent, returns bad JSON, or malformed output
- `cleanup-transcript.py` — offline transcript cleanup (filler-word removal, terminology dictionary, punctuation normalization); writes a cleaned SRT (timing preserved) plus a plain-text transcript; stdlib only
- `Makefile` — `make build` assembles/verifies the static site; `make serve` previews it locally
- `docs/` — 8 Markdown docs (3892 words total): getting started, recording enhancement, chapter markers, audience growth, more resources, transcript cleanup, workflow tips, colophon. All cross-linked with working local links.
- `site/` — static HTML site (`index.html`, `style.css`) crediting Asdale Dynamics, LLC
- `tests/` — pytest suite (14 tests)
- `STATUS.md` — this file

## How to run it

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. Install Python dependencies (ffmpeg must also be on your PATH)
pip install --upgrade pip
pip install -r requirements.txt

# 3. Transcribe an episode (Whisper, runs fully locally)
whisper ./my-episode.mp3 --model small --language en --output_format srt --output_dir ./transcripts

# 4. Clean up the transcript (filler words, terminology, punctuation)
python ./cleanup-transcript.py ./transcripts/episode.srt ./transcripts/episode.clean.srt

# 5. Enhance audio quality (local vocal isolation via HTDemucs)
python ./enhance-audio.py ./my-episode.mp3 ./enhanced-episode.mp3

# 6. Generate show notes from the transcript
python ./generate-shownotes.py ./transcripts/episode.clean.srt ./shownotes.md

# 7. Build the static HTML site
make build

# 8. Preview locally
make serve   # then open http://localhost:8000
```

## Verification results (run in this session)

- **`make build`**: exit code 0 — static site assembles in `site/` offline, no model downloads required
- **`python3 -m pytest tests/`**: **14/14 passed** (script syntax validation, README Usage section, LICENSE copyright line, idea.md VERDICT: BUILD, doc word count ≥ 3000, Makefile targets, cleanup-transcript.py existence/syntax/filler-word removal/txt output/timing preservation)
- **Documentation word count**: 3892 words across 8 Markdown docs (requirement: 3000+)
- **Local links**: every `](./...)` link in `docs/` resolves to an existing file
- **README.md**: has a "Usage — Quick Start" section with copy-paste commands and credits Asdale Dynamics, LLC
- **LICENSE**: contains exact line `Copyright (c) 2026 Asdale Dynamics, LLC`
- **idea.md**: `VERDICT: BUILD`, with concrete Problem / Who / Today / Alternatives / Why this wins
- **Asdale Dynamics, LLC**: credited in README.md and site/index.html
- **No stubs, TODOs, or placeholder content** anywhere in the repo
- **No secrets, API keys, or personal data** in any file
- **No `.github/workflows`** files present
- **Smoke test**: `cleanup-transcript.py` correctly cleaned a synthetic 2-cue SRT (removed fillers, preserved timestamps, wrote `.srt` + `.txt`); `generate-shownotes.py` fell back to template notes without Ollama and wrote valid Markdown; `enhance-audio.py` gives a clear dependency error when torch/demucs are unavailable

## Known gaps

- GPU acceleration not configured — CPU works fine; CUDA optional via Whisper `--device cuda`
- HTDemucs model download (~1GB+) and Ollama/Llama3 (~4-5GB) needed on first run of those tools; `cleanup-transcript.py` needs no downloads
- No video processing — audio-only workflow
- Chapter markers emitted as WebVTT text/timestamps; ID3 chapter embedding in MP3 not included
- Show-note generation uses template fallback when Ollama is unavailable; LLM output validation is best-effort JSON extraction
- Batch processing is documented as a loop, not a parallel script (beyond current scope)
- Transcript cleanup is rule-based (no LLM polishing included); optional Ollama polishing is documented in `docs/06-transcript-cleanup.md`

## Who this is for

- Independent and hobbyist podcasters (1-3 hosts, weekly schedule)
- Creators lacking production budgets or facing $50-100/episode editor costs
- Podcasters who prioritize privacy and cannot send audio to cloud services
- Beginners who want plain English, step-by-step guidance ("like a friend would")
- Budget-conscious creators who want zero ongoing costs after initial setup

**Built by**: Asdale Dynamics, LLC (Indiana, formed October 2026)
**Founder**: Dylan Asdale — registered nurse turned AI author, host of *The Massive AI Manual*
**Hub**: dylanasdale.github.io — AI "like a friend would": plain English, step by step, never condescending

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.