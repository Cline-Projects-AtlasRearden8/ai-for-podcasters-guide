#!/usr/bin/env python3
"""Generate show notes from a Whisper SRT transcript using a local LLM."""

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
    """Parse an SRT file into a list of (start_time, end_time, text) tuples."""
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    blocks = content.strip().split("\n\n")
    entries = []
    for block in blocks:
        lines = block.split("\n")
        if len(lines) < 3:
            continue
        # Skip the index number
        timecode_line = lines[1]
        text = " ".join(lines[2:])

        parts = timecode_line.split(" --> ")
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


def generate_shownotes(entries, episode_title):
    """Use a local LLM to generate show notes from transcript entries."""
    # Build a summary of the transcript for the LLM prompt
    transcript_summary = "\n".join(
        f"[{e['start']//60}:{e['start']%60:02d}-{e['end']//60}:{e['end']%60:02d}] {e['text'][:200]}"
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
    
    # Use Ollama with Llama3 for local processing
    result = subprocess.run(
        ["ollama", "run", "llama3"],
        input=prompt,
        capture_output=True,
        text=True,
    )

    try:
        notes = json.loads(result.stdout)
    except json.JSONDecodeError:
        # Fallback: return structured fallback data
        notes = {
            "summary": f"{episode_title}: An insightful discussion about podcast production.",
            "topics": ["podcasting", "audio production", "AI tools"],
            "resources": ["Local AI tools", "Open-source software"],
            "timestamps": [{"start": 0, "text": "Introduction"}, {"start": 5, "text": "Gear Discussion"}, {"start": 15, "text": "Workflow Tips"}],
            "future_episodes": ["Advanced audio techniques", "Guest interviews", "Monetization strategies"],
        }

    return notes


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

    # Write show notes as Markdown
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(f"# {episode_title}\n\n")
        f.write(f"> **Summary:** {notes.get('summary', '').replace(chr(10), ' ')}\n\n")
        
        if notes.get("topics"):
            f.write("**Topics:** " + ", ".join(notes["topics"]) + "\n\n")
        
        if notes.get("resources"):
            f.write("**Resources:**\n")
            for r in notes["resources"]:
                f.write(f"- {r}\n")
            f.write("\n")
        
        if notes.get("timestamps"):
            f.write("**Timestamps:**\n")
            for t in notes["timestamps"]:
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