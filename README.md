# Local AI for Podcast Production

A beginner's manual and static HTML site for podcasters who want to use local AI tools for recording enhancement, automated show notes, chapter markers, transcript cleanup, and audience growth — all offline, with no subscriptions and no cloud privacy risks.

Built by **Asdale Dynamics, LLC**.

## What You'll Learn

- **Recording enhancement** — noise reduction, vocal isolation (HTDemucs), and loudness normalization to -16 LUFS, all running locally on your own hardware
- **Automated show notes** — episode summaries, topics, resources, and timestamps generated from your Whisper transcript via a local LLM (Ollama/Llama3), with a template fallback when Ollama is unavailable
- **Chapter markers** — WebVTT chapter markers from transcript topic boundaries, so listeners can navigate your episodes
- **Transcript cleanup** — remove filler words, fix terminology, and normalize punctuation from raw Whisper output before publishing
- **Audience growth ideas** — AI-assisted research, SEO show notes, outreach templates, and accessibility tactics, all private and local

## Prerequisites

- Python 3.9+
- ffmpeg on your PATH (macOS: `brew install ffmpeg`; Ubuntu: `sudo apt install ffmpeg`; Windows: ffmpeg.org)
- Optional: NVIDIA GPU with CUDA for 5-10x faster Whisper/HTDemucs (CPU works fine)

## Usage — Quick Start

Copy-paste these commands to get the local AI podcast tools running on your machine:

```bash
# Clone the repository
git clone https://github.com/dylanasdale/ai-podcast-guide.git
cd ai-podcast-guide

# Create a virtual environment and install dependencies
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt

# Transcribe an episode with Whisper (fully local)
whisper ./my-episode.mp3 --model small --language en --output_format srt --output_dir ./transcripts

# Clean up the transcript (filler words, terminology, punctuation)
python ./cleanup-transcript.py ./transcripts/episode.srt ./transcripts/episode.clean.srt

# Enhance audio quality with local vocal isolation (HTDemucs)
python ./enhance-audio.py ./my-episode.mp3 ./enhanced-episode.mp3

# Generate show notes and chapter timestamps from the transcript
python ./generate-shownotes.py ./transcripts/episode.clean.srt ./shownotes.md

# Build the static site for publishing
make build

# Run the local development server
make serve   # then open http://localhost:8000
```

## How the Pieces Fit Together

| Step | Tool | Command | What it does |
|------|------|---------|--------------|
| 1 | Whisper | `whisper episode.mp3 --model small ...` | Transcribes audio to SRT, fully local |
| 2 | cleanup-transcript.py | `python ./cleanup-transcript.py ...` | Removes filler words, fixes terminology |
| 3 | enhance-audio.py | `python ./enhance-audio.py in.mp3 out.mp3` | HTDemucs vocal isolation and noise reduction |
| 4 | generate-shownotes.py | `python ./generate-shownotes.py transcript.srt shownotes.md` | Local-LLM show notes, template fallback |
| 5 | Makefile | `make build` | Assembles/verifies the static site in `site/` |

## Project Structure

- `enhance-audio.py` — local vocal isolation/noise reduction via HTDemucs
- `generate-shownotes.py` — show notes + chapter timestamps from an SRT transcript
- `cleanup-transcript.py` — offline transcript cleanup (filler words, terminology, punctuation)
- `docs/` — 8 Markdown docs covering every stage of the workflow
- `site/` — static HTML site (`index.html`, `style.css`) ready to publish
- `tests/` — pytest suite validating scripts, docs, LICENSE, and Makefile
- `Makefile` — `make build` / `make serve`
- `LICENSE` — MIT License, Copyright (c) 2026 Asdale Dynamics, LLC

## Documentation

Beginner-friendly, step-by-step guides in `docs/`, all cross-linked:

1. Getting Started — installation and your first local AI workflow
2. Recording Enhancement Techniques — noise reduction, vocal isolation, loudness
3. Chapter Markers From Transcript Content — WebVTT chapters from topic boundaries
4. Audience Growth Ideas Using Local AI — SEO, outreach, accessibility
5. More Resources — CLI references, virtualenv tips, batch processing
6. Transcript Cleanup — cleaning Whisper output before publishing
7. Workflow Tips — weekly schedule, pitfalls, cost tracking
8. Colophon — attribution, design principles, version

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE for details.

Built by **Asdale Dynamics, LLC** — plain-English, step-by-step AI guides for podcasters.