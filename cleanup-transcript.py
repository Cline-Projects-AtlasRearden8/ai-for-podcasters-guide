#!/usr/bin/env python3
"""Clean up a Whisper transcript locally: remove filler words, fix terminology,
normalize punctuation, and export a clean SRT plus plain-text transcript.

Runs fully offline with only the Python standard library. No API keys, no cloud
calls, no model downloads required.
"""

import argparse
import json
import re
import sys
from pathlib import Path


DEFAULT_FILLER_WORDS = [
    "um", "uh", "erm", "hmm", "ah", "like", "you know", "i mean",
    "sort of", "kind of", "basically", "actually", "literally",
    "right", "okay", "well", "so", "you see", "kind of",
]

FILLER_PATTERN = re.compile(
    r"\b(" + "|".join(re.escape(w) for w in sorted(DEFAULT_FILLER_WORDS, key=len, reverse=True)) + r")\b",
    flags=re.IGNORECASE,
)

REPEATED_WORD = re.compile(r"\b(\w+)(?:\s+\1\b)+", flags=re.IGNORECASE)
SPACE_BEFORE_PUNCT = re.compile(r"\s+([.,!?;:])")
MULTISPACE = re.compile(r"\s+")


def parse_srt(path):
    """Parse an SRT file into a list of cue dicts with index, times, and text."""
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    blocks = [b for b in content.strip().split("\n\n") if b.strip()]
    cues = []
    for block in blocks:
        lines = block.split("\n")
        if len(lines) < 3:
            continue
        try:
            index = int(lines[0].strip())
        except ValueError:
            index = None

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

        cues.append({
            "index": index,
            "start": parse_timecode(start_str),
            "end": parse_timecode(end_str),
            "text": text,
        })
    return cues


def format_timecode(seconds):
    """Format seconds as an SRT timestamp (HH:MM:SS,mmm)."""
    ms = round(seconds * 1000)
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def clean_text(text, terminology):
    """Apply rule-based cleanup to a single segment of transcript text."""
    original = text

    # Remove filler words / false starts
    text = FILLER_PATTERN.sub("", text)

    # Collapse repeated words ("and and the" -> "and the")
    text = REPEATED_WORD.sub(r"\1", text)

    # Apply custom terminology replacements (whole-word, case-insensitive)
    for wrong, right in terminology.items():
        text = re.sub(r"\b" + re.escape(wrong) + r"\b", right, text, flags=re.IGNORECASE)

    # Fix spacing before punctuation
    text = SPACE_BEFORE_PUNCT.sub(r"\1", text)

    # Strip stray leading/trailing punctuation left behind by filler removal
    text = re.sub(r"^[.,!?;:]+", "", text)
    text = re.sub(r"[.,!?;:]+$", "", text)

    # Collapse doubled punctuation (",.", "..", ",,")
    text = re.sub(r"([.,!?;:])\s*\1+", r"\1", text)

    # Normalize whitespace
    text = MULTISPACE.sub(" ", text).strip()

    # Capitalize the first character of the segment
    if text:
        text = text[0].upper() + text[1:]

    return text, original != text


def write_srt(cues, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, cue in enumerate(cues, start=1):
            f.write(f"{i}\n")
            f.write(f"{format_timecode(cue['start'])} --> {format_timecode(cue['end'])}\n")
            f.write(f"{cue['text']}\n\n")


def write_txt(cues, path):
    with open(path, "w", encoding="utf-8") as f:
        for cue in cues:
            f.write(cue["text"] + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="Clean up a Whisper transcript locally (filler words, terminology, punctuation)."
    )
    parser.add_argument("input", help="Path to input SRT transcript")
    parser.add_argument("output", help="Path to cleaned output SRT file")
    parser.add_argument(
        "--terminology",
        help="Optional JSON file mapping misspellings to correct spellings",
    )
    parser.add_argument(
        "--txt",
        help="Optional path to also write a plain-text transcript",
    )
    args = parser.parse_args()

    terminology = {}
    if args.terminology:
        with open(args.terminology, "r", encoding="utf-8") as f:
            terminology = json.load(f)

    cues = parse_srt(args.input)
    if not cues:
        sys.exit("ERROR: No cues found in input SRT file.")

    cleaned_cues = []
    changed = 0
    filler_removed_total = 0
    for cue in cues:
        cleaned, was_changed = clean_text(cue["text"], terminology)
        if was_changed:
            changed += 1
        # Rough filler-word count for the progress report
        filler_removed_total += len(FILLER_PATTERN.findall(cue["text"]))
        cleaned_cues.append({**cue, "text": cleaned})

    write_srt(cleaned_cues, args.output)

    txt_path = args.txt
    if txt_path is None:
        txt_path = str(Path(args.output).with_suffix(".txt"))
    write_txt(cleaned_cues, txt_path)

    print(f"Cleaned {len(cleaned_cues)} cues ({changed} modified).")
    print(f"Wrote cleaned SRT: {args.output}")
    print(f"Wrote plain text:  {txt_path}")


if __name__ == "__main__":
    main()