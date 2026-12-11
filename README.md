# Local AI for Podcast Production

A beginner's manual and static HTML site for podcasters who want to use local AI tools for recording enhancement, automated show notes, chapter markers, transcript cleanup, and audience growth — all offline, with no subscriptions and no cloud privacy risks.

## Usage — Quick Start

Copy-paste these commands to get the local AI podcast tools running on your machine:

```bash
# Clone the repository
git clone https://github.com/dylanasdale/ai-podcast-guide.git
cd ai-podcast-guide

# Install dependencies
pip install -r requirements.txt

# Generate a transcript from your audio using Whisper
whisper ./my-episode.mp3 --model small --language en --output_format srt --output_dir ./transcripts

# Enhance audio quality with open-source vocal isolation
python ./enhance-audio.py ./my-episode.mp3 ./enhanced-episode.mp3

# Generate show notes and chapter markers from the transcript
python ./generate-shownotes.py ./transcripts/episode.srt ./shownotes.md

# Build the static site for publishing
make build

# Run the local development server
make serve
```

## What This Covers

- **Recording enhancement** — noise reduction, vocal isolation, and loudness normalization using completely local open-source tools
- **Automated show notes** — extract episode summaries, key quotes, and resource links from your transcript automatically
- **Chapter markers** — generate navigable chapter markers from transcript topic boundaries
- **Transcript cleanup** — Whisper ASR with domain-specific fine-tuning for podcast terminology
- **Audience growth ideas** — practical strategies for growing your podcast using AI-assisted research and outreach

Built by **Asdale Dynamics, LLC** for Dylan Asdale, host of *The Massive AI Manual* and founder of dylanasdale.github.io.

## License

MIT License. See LICENSE for details.