"""Tests for the enhance-audio.py script - lightweight checks without ML dependencies."""

import subprocess
import os
import py_compile


def test_enhance_audio_script_exists():
    """Test that the enhance-audio.py script exists and is valid Python."""
    path = "/workspace/agent-labs/cline-lab/ai-for-podcasters-guide/enhance-audio.py"
    assert os.path.exists(path), f"File not found: {path}"
    try:
        py_compile.compile(path, doraise=True)
    except py_compile.PyCompileError as e:
        raise AssertionError(f"enhance-audio.py has syntax errors: {e}")
    print("✓ enhance-audio.py syntax is valid")


def test_enhance_audio_has_core_logic():
    """Test that enhance-audio.py contains core enhancement logic."""
    with open("/workspace/agent-labs/cline-lab/ai-for-podcasters-guide/enhance-audio.py") as f:
        content = f.read()
    assert "demucs" in content or "vocal" in content.lower()
    assert "input" in content and "output" in content
    print("✓ enhance-audio.py contains core enhancement logic")


def test_makefile_exists():
    """Test that Makefile exists and has expected targets."""
    with open("/workspace/agent-labs/cline-lab/ai-for-podcasters-guide/Makefile") as f:
        content = f.read()
    assert "build" in content
    assert "clean" in content
    print("✓ Makefile exists with expected targets")


def test_readme_has_usage():
    """Test that README.md has a Usage section with copy-paste commands."""
    with open("/workspace/agent-labs/cline-lab/ai-for-podcasters-guide/README.md") as f:
        content = f.read()
    assert "Quick Start" in content or "Quick start" in content
    assert "git clone" in content
    assert "pip install" in content
    print("✓ README.md has Usage section with copy-paste commands")


def test_license_copyright():
    """Test that LICENSE has the exact copyright line."""
    with open("/workspace/agent-labs/cline-lab/ai-for-podcasters-guide/LICENSE") as f:
        content = f.read()
    assert "Copyright (c) 2026 Asdale Dynamics, LLC" in content
    print("✓ LICENSE has correct copyright line")


def test_idea_verdict_build():
    """Test that idea.md has VERDICT: BUILD."""
    with open("/workspace/agent-labs/cline-lab/ai-for-podcasters-guide/idea.md") as f:
        content = f.read()
    assert "VERDICT: BUILD" in content
    print("✓ idea.md has VERDICT: BUILD")


def test_toc_summary_word_count():
    """Test that the guide has substantial content (3000+ words across docs)."""
    import pathlib
    docs_dir = pathlib.Path("/workspace/agent-labs/cline-lab/ai-for-podcasters-guide/docs")
    total_words = 0
    for md_file in docs_dir.glob("*.md"):
        total_words += len(md_file.read_text().split())
    assert total_words >= 3000, f"Only {total_words} words in docs, need 3000+"
    print(f"✓ Documentation has {total_words} words (>= 3000 required)")