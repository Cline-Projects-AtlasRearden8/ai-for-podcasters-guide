"""Tests for cleanup-transcript.py - stdlib-only checks that run without ML dependencies."""

import os
import py_compile
import tempfile
import subprocess
import sys

SCRIPT = "/workspace/agent-labs/cline-lab/ai-for-podcasters-guide/cleanup-transcript.py"


def test_cleanup_script_exists():
    """Test that cleanup-transcript.py exists and is valid Python."""
    assert os.path.exists(SCRIPT), f"File not found: {SCRIPT}"
    try:
        py_compile.compile(SCRIPT, doraise=True)
    except py_compile.PyCompileError as e:
        raise AssertionError(f"cleanup-transcript.py has syntax errors: {e}")
    print("✓ cleanup-transcript.py syntax is valid")


def test_cleanup_removes_filler_words():
    """Test that the cleaner removes filler words from an SRT transcript."""
    with tempfile.TemporaryDirectory() as tmp:
        srt = os.path.join(tmp, "episode.srt")
        with open(srt, "w", encoding="utf-8") as f:
            f.write("1\n00:00:00,000 --> 00:00:05,000\nUm, like, this is a test, you know.\n\n")
        out = os.path.join(tmp, "episode.clean.srt")
        subprocess.run([sys.executable, SCRIPT, srt, out], check=True, capture_output=True)
        with open(out, encoding="utf-8") as f:
            cleaned = f.read()
        assert "this is a test" in cleaned.lower()
        assert "um" not in cleaned.lower() and "like" not in cleaned.lower() and "you know" not in cleaned.lower()
        print("✓ cleanup-transcript.py removes filler words")


def test_cleanup_writes_plain_text():
    """Test that the cleaner also writes a plain-text transcript."""
    with tempfile.TemporaryDirectory() as tmp:
        srt = os.path.join(tmp, "episode.srt")
        with open(srt, "w", encoding="utf-8") as f:
            f.write("1\n00:00:00,000 --> 00:00:05,000\nHello world.\n\n")
        out = os.path.join(tmp, "out.srt")
        subprocess.run([sys.executable, SCRIPT, srt, out], check=True, capture_output=True)
        assert os.path.exists(os.path.join(tmp, "out.txt")), "Plain-text transcript was not written"
        print("✓ cleanup-transcript.py writes plain-text transcript")


def test_cleanup_preserves_timing():
    """Test that cleaned SRT preserves cue numbers and timestamps."""
    with tempfile.TemporaryDirectory() as tmp:
        srt = os.path.join(tmp, "episode.srt")
        with open(srt, "w", encoding="utf-8") as f:
            f.write("5\n00:01:02,030 --> 00:01:07,040\nSome text here.\n\n")
        out = os.path.join(tmp, "out.srt")
        subprocess.run([sys.executable, SCRIPT, srt, out], check=True, capture_output=True)
        with open(out, encoding="utf-8") as f:
            cleaned = f.read()
        assert "00:01:02,030 --> 00:01:07,040" in cleaned
        print("✓ cleanup-transcript.py preserves SRT timing")