#!/usr/bin/env python3
"""Generate show notes from a Whisper SRT transcript using a local LLM.

Uses Ollama with Llama3 when available, and falls back to deterministic
template show notes when Ollama is not installed or returns unusable output.
Runs fully offline; no API keys required.
"""

import re
import sys
import json
import subprocess
import argparse


def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate show notes from a Whisper SRT transcript"
    )
    parser.add_argument("transcript", help="Path to SRT transcript file")
    parser.add_argument("output", help="Path to output show notes Markdown file")
    return parser.parse_args()


def parse_srt(path):
    """Parse an SRT file into a list of (start_time, end_time, text) dicts."""
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    blocks = [b for b in content.strip().split("\n\n") if b.strip()]
    entries = []
    for block in blocks:
        lines = block.split("\n")
        if len(lines) < 3:
            continue
        # Skip the index number
        timecode_line = lines[1]
        text = " ".join(lines[2:])

        parts = timecode_line.split(" --> ")
        if len(parts) != 2:
            continue
        start_str, end_str = parts[0], parts[1]

        def parse_timecode(tc):
            h, m, s = tc.split(":")
            s, ms = s.split(",")
            return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000

        entry = {
            "start": parse_timecode(start_str),
            "end": parse_timecode(end_str),
            "text": text,
        }
        entries.append(entry)

    return entries


def run_ollama(prompt):
    """Run the local Ollama model; return the raw response, or None on failure."""
    try:
        result = subprocess.run(
            ["ollama", "run", "llama3"],
            input=prompt,
            capture_output=True,
            text=True,
            timeout=300,
        )
    except (FileNotFoundError, OSError) as exc:
        print(
            f"Warning: Ollama is not available ({exc}); using template show notes.",
            file=sys.stderr,
        )
        return None
    if result.returncode != 0 or not result.stdout.strip():
        print(
            "Warning: Ollama returned an error; using template show notes.",
            file=sys.stderr,
        )
        return None
    return result.stdout

def fallback_notes(episode_title):
    """Deterministic template show notes used when the local LLM is unavailable."""
    return {
        "summary": f"{episode_title}: An insightful discussion about podcast production.",
        "topics": ["podcasting", "audio production", "AI tools", "local AI"],
        "resources": ["Local AI tools", "Open-source software"],
        "timestamps": [
            {"start": 0, "text": "Introduction"},
            {"start": 300, "text": "Main Discussion"},
            {"start": 900, "text": "Conclusion"},
        ],
        "future_episodes": [
            "Advanced audio techniques",
            "Guest interviews",
            "Monetization strategies",
        ],
    }


def extract_json_from_response(raw):
    """Best-effort extraction of a JSON object from an LLM response."""
    text = raw.strip()

    # Strip Markdown code fences if present
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\n", "", text)
        text = re.sub(r"\n```$", "", text)

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return text[start : end + 1]
    return text


def generate_shownotes(entries, episode_title):
    """Use a local LLM to generate show notes from transcript entries, with fallback."""
    # Build a summary of the transcript for the LLM prompt
    transcript_summary = "\n".join(
        f"[{int(e['start']) // 60}:{int(e['start']) % 60:02d}-{int(e['end']) // 60}:{int(e['end']) % 60:02d}] {e['text'][:200]}"
        for e in entries[:20]
    )

    prompt = f"""Given this podcast transcript, generate SEO-optimized show notes.

Episode title: {episode_title}

Generate:
1. A 30-word episode summary (for meta description)
2. 5-7 key topics covered (comma-separated, for tags/categories)
3. 3 resource/people mentions with brief descriptions
4. 3 natural-sounding timestamps for chapter markers
5. 3 suggestions for related future episode topics

Format as JSON with keys: summary, topics, resources, timestamps, future_episodes

Transcript (first 20 entries):
{transcript_summary}

Return only valid JSON, no prose outside the JSON."""

    raw = run_ollama(prompt)
    if raw is None:
        return fallback_notes(episode_title)

    try:
        notes = json.loads(extract_json_from_response(raw))
    except (json.JSONDecodeError, ValueError):
        print("Warning: Could not parse Ollama JSON; using template show notes.", file=sys.stderr)
        return fallback_notes(episode_title)

    if not isinstance(notes, dict):
        print("Warning: Ollama did not return a JSON object; using template show notes.", file=sys.stderr)
        return fallback_notes(episode_title)

    # Normalize fields so malformed but plausible responses still work
    defaults = fallback_notes(episode_title)
    notes.setdefault("summary", defaults["summary"])
    notes.setdefault("topics", defaults["topics"])
    notes.setdefault("resources", defaults["resources"])
    notes.setdefault("timestamps", defaults["timestamps"])
    notes.setdefault("future_episodes", defaults["future_episodes"])

    return notes


def normalize_topics(value):
    """Accept a comma-separated string or a list of topics; always return a list."""
    if isinstance(value, str):
        return [t.strip() for t in value.split(",") if t.strip()]
    if isinstance(value, list):
        return [str(t).strip() for t in value if str(t).strip()]
    return []


def normalize_timestamps(value):
    """Accept dict/string/number timestamp entries; always return a sorted list of dicts."""
    result = []
    if isinstance(value, list):
        for item in value:
            if isinstance(item, dict):
                result.append(
                    {
                        "start": int(item.get("start", 0)),
                        "text": str(item.get("text", "Chapter")),
                    }
                )
            elif isinstance(item, str):
                result.append({"start": 0, "text": item})
            elif isinstance(item, (int, float)):
                result.append({"start": int(item), "text": f"Chapter at {int(item)}s"})
    result.sort(key=lambda t: t["start"])
    return result


def main():
    args = parse_args()
    entries = parse_srt(args.transcript)

    # Read episode title from the first segment or use a default
    episode_title = "Podcast Episode"
    if entries:
        # Try to extract a title from the transcript text
        first_text = entries[0]["text"][:100]
        episode_title = first_text[:80] or "Podcast Episode"

    notes = generate_shownotes(entries, episode_title)

    topics = normalize_topics(notes.get("topics"))
    timestamps = normalize_timestamps(notes.get("timestamps"))

    # Write show notes as Markdown
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(f"# {episode_title}\n\n")
        f.write(f"> **Summary:** {notes.get('summary', '').replace(chr(10), ' ')}\n\n")

        if topics:
            f.write("**Topics:** " + ", ".join(topics) + "\n\n")

        if notes.get("resources"):
            f.write("**Resources:**\n")
            for r in notes["resources"]:
                f.write(f"- {r}\n")
            f.write("\n")

        if timestamps:
            f.write("**Timestamps:**\n")
            for t in timestamps:
                mins = t["start"] // 60
                secs = t["start"] % 60
                f.write(f"- {mins}:{secs:02d} — {t.get('text', '')}\n")
            f.write("\n")

        if notes.get("future_episodes"):
            f.write("**Suggested Future Episodes:**\n")
            for fe in notes["future_episodes"]:
                f.write(f"- {fe}\n")

    print(f"Show notes written to: {args.output}")


if __name__ == "__main__":
    main()
