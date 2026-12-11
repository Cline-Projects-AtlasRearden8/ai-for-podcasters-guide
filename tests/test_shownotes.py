"""Tests for the generate-shownotes.py script."""

import subprocess
import os
import py_compile


def test_shownotes_script_exists():
    """Test that the generate-shownotes.py script exists and is valid Python."""
    path = "/workspace/agent-labs/cline-lab/ai-for-podcasters-guide/generate-shownotes.py"
    assert os.path.exists(path), f"File not found: {path}"
    try:
        py_compile.compile(path, doraise=True)
    except py_compile.PyCompileError as e:
        raise AssertionError(f"generate-shownotes.py has syntax errors: {e}")
    print("✓ generate-shownotes.py syntax is valid")


def test_readme_references_shownotes():
    """Test that README.md references show notes functionality."""
    with open("/workspace/agent-labs/cline-lab/ai-for-podcasters-guide/README.md") as f:
        content = f.read()
    assert "shownotes" in content.lower() or "show notes" in content.lower()
    print("✓ README.md references show notes functionality")


def test_idea_md_has_problem():
    """Test that idea.md has a concrete Problem statement."""
    with open("/workspace/agent-labs/cline-lab/ai-for-podcasters-guide/idea.md") as f:
        content = f.read()
    lines = content.split("\n")
    problem_line = [l for l in lines if l.startswith("Problem:")]
    assert len(problem_line) == 1
    assert len(problem_line[0]) > 50  # Must be a real problem, not filler
    print(f"✓ idea.md has concrete Problem: {problem_line[0][:60]}...")