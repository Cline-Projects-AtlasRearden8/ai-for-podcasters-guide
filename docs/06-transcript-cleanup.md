# Transcript Cleanup with Local AI

Whisper produces surprisingly accurate transcripts, but "surprisingly accurate" is not the same as "publish-ready." Raw ASR output contains filler words, repeated phrases, missing punctuation, odd capitalization, and misspellings of proper nouns and industry terminology. This section shows how to clean a transcript locally — no cloud transcription service, no per-minute fees — using a small, dependency-light script plus optional polishing with a local LLM.

## Why Clean Transcripts Matter

A clean transcript does more than look professional:

- **Accessibility**: Deaf and hard-of-hearing listeners rely on transcripts; clean text is easier to read.
- **SEO**: Search engines index your show notes and transcript pages; clean, punctuated text ranks better.
- **Chapter markers**: Topic-boundary detection (see the chapter markers guide) works best on clean text.
- **Repurposing**: Newsletters, blog posts, and social media quotes all start from the transcript.

## The Cleanup Script

The guide includes `cleanup-transcript.py`, a fully local, offline-first transcript cleaner. It reads a Whisper `.srt` file, cleans each segment while preserving the original timing, and writes:

1. A cleaned `.srt` (same timings and cue numbers, cleaned text) — usable by video players and podcast platforms that support captions.
2. A plain-text `.txt` transcript — ready to paste into show notes or your website.

### Usage

```bash
python ./cleanup-transcript.py ./transcripts/episode.srt ./transcripts/episode.clean.srt
```

The command above also writes `./transcripts/episode.clean.txt` automatically. To use a custom terminology dictionary (useful for proper nouns, guest names, and podcast-specific terms Whisper keeps misspelling):

```bash
python ./cleanup-transcript.py \
  ./transcripts/episode.srt \
  ./transcripts/episode.clean.srt \
  --terminology ./terminology.json \
  --txt ./transcripts/episode.clean.txt
```

`terminology.json` maps misspellings to correct spellings:

```json
{
  "Langchain": "LangChain",
  "huggingface": "Hugging Face",
  "dylanasdale": "Dylan Asdale",
  "RAG": "RAG"
}
```

### What the cleaner does

- Removes common filler words and false starts: *um, uh, like, you know, i mean, sort of, basically, actually*, and similar.
- Collapses repeated words (*"and and the"* → *"and the"*).
- Applies your terminology dictionary so names and technical terms are spelled consistently.
- Fixes spacing before punctuation (*"hello , world"* → *"hello, world"*).
- Normalizes whitespace and sentence capitalization.
- Preserves every SRT timestamp and cue number, so the cleaned file stays in sync with the audio.

## Optional: Local LLM Polishing

For a second pass, run the cleaned transcript through a local LLM (Ollama + Llama3) to fix remaining grammar, add paragraph breaks, and flag uncertain passages:

```bash
ollama run llama3 "Proofread this podcast transcript. Fix grammar and paragraph breaks, but do not rewrite or invent content. Mark unclear passages with [UNCLEAR]: $(cat ./transcripts/episode.clean.txt)"
```

Because the LLM runs locally, nothing leaves your machine. If Ollama is not installed, the rule-based cleaner above is complete on its own — you can publish the cleaned SRT and TXT immediately.

## Quick Quality Checklist

Before publishing, spend 5-10 minutes reviewing:

- [ ] Speaker names are spelled correctly throughout.
- [ ] No important information was removed by the filler-word filter (spot-check against the audio).
- [ ] Timestamps still line up with the audio (spot-check a few cues).
- [ ] The plain-text version reads naturally in paragraphs.

## Related Guides

- [Getting Started](./01-getting-started.md) — installation and your first local AI workflow
- [Recording Enhancement Techniques](./02-enhancement-techniques.md) — clean audio before you transcribe
- [Chapter Markers From Transcript Content](./03-chapter-markers.md) — cleaned text gives better chapter boundaries
- [Audience Growth Ideas Using Local AI](./04-audience-growth.md) — publish transcripts for SEO and accessibility
- [Workflow Tips for Local AI Podcast Production](./07-workflow-tips.md) — where cleanup fits in your weekly schedule

License: MIT. Copyright (c) 2026 Asdale Dynamics, LLC.