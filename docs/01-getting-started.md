# Getting Started with Local AI for Podcast Production

Welcome to *The Massive AI Manual* guide for podcasters who want to harness local AI on their own hardware. This section covers the basics you need to get started.

## Why Local AI?

Many podcasters assume they need expensive cloud services or subscription software to produce professional-quality episodes. The reality is that powerful AI models like Whisper (speech-to-text), open-source vocal isolators, and language models can run completely offline on consumer hardware — your laptop or even a decent desktop — with zero ongoing costs and complete privacy.

Your audio never leaves your machine. No subscriptions. No data mining. Just you, your microphone, and tools you own forever.

## System Requirements

- **CPU-only is sufficient** for most steps. Whisper small model takes ~2-3x real-time on a modern laptop CPU.
- **8GB RAM minimum** — 16GB recommended for smoother experience.
- **Python 3.9+** required.
- Optional: NVIDIA GPU with CUDA for 5-10x speedup on Whisper, but not required.

## Installation

```bash
# Create a clean virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install the core dependencies
pip install --upgrade pip
pip install openai-whisper ffmpeg numpy scipy soundfile

# Verify ffmpeg is available
ffmpeg -version
# If ffmpeg is not found, install it:
#   macOS: brew install ffmpeg
#   Ubuntu: sudo apt install ffmpeg
#   Windows: Download from ffmpeg.org and add to PATH
```

## Your First Audio Enhancement Workflow

Let's run your first enhancement pipeline. We'll take a raw recording and apply local AI techniques to improve quality.

### Step 1: Transcribe with Whisper

```bash
whisper ./raw-episode.mp3 --model small --language en --output_format srt --output_dir ./transcripts
```

This generates `./transcripts/episode.srt` with your episode transcript. The `small` model offers a good balance of speed and accuracy. If you have GPU support, use `--model medium` for better accuracy.

### Step 2: Enhance Audio with Vocal Isolation

```bash
python ./enhance-audio.py ./raw-episode.mp3 ./enhanced-episode.mp3
```

This uses open-source source separation (HTDemucs or BCN model) to isolate the vocal track, reduce background noise, and produce a cleaner output. The process takes ~3-5x real-time on CPU.

### Step 3: Generate Show Notes from Transcript

```bash
python ./generate-shownotes.py ./transcripts/episode.srt ./shownotes.md
```

Uses a local language model to read your transcript and extract:
- A 2-3 sentence episode summary
- Key quotes worth highlighting
- Resource links mentioned during the episode
- A "timestamps" section with chapter markers

### Step 4: Build Static HTML for Publishing

```bash
make build
```

This generates a static `site/` directory with your episode page, show notes, and chapter navigation — ready to upload to your podcast host.

---

**Quick Check:** After running the commands above, you should have:
- `transcripts/episode.srt` — your automatic transcript
- `enhanced-episode.mp3` — noise-reduced, vocal-enhanced audio
- `shownotes.md` — automatically generated show notes with timestamps
- `site/` — static HTML files ready for publishing

## Related Guides

- [Recording Enhancement Techniques](./02-enhancement-techniques.md) — noise reduction, vocal isolation, and loudness normalization
- [Chapter Markers From Transcript Content](./03-chapter-markers.md) — WebVTT chapter markers generated from your transcript
- [Audience Growth Ideas Using Local AI](./04-audience-growth.md) — SEO show notes, outreach, and growth tactics
- [Workflow Tips for Local AI Podcast Production](./07-workflow-tips.md) — weekly schedule, pitfalls, and cost tracking