# More Resources for Local AI Podcast Production

This file contains additional reference material, shortcuts, and advanced configurations for power users.

## Command-Line Reference Whisper

```bash
# Basic transcription
whisper episode.mp3 --model small --language en --output_format srt --output_dir ./transcripts

# GPU acceleration (if available)
whisper episode.mp3 --model small --language en --device cuda --output_format srt --output_dir ./transcripts

# Language specification (faster than detecting)
whisper episode.mp3 --model small --language en

# Aggressive noise handling
whisper episode.mp3 --model small --language en --no speech_threshold 0.0

# Only specific channels (stereo recordings)
whisper episode.mp3 --model small --channels 1  # Use only channel 1
```

## HTDemucs Command-Line Shortcuts

```bash
# Install with all model options
pip install demucs[all]

# List available models
demucs --list-models

# Run with a specific model
python -c "from demucs import pretrained; model = pretrained.get_model('htdemucs_ft')"

# Process audio file
python -c "
from demucs.apply import apply_model
from demucs.pretrained import load_model
import torch
import soundfile as sf

model = load_model('htdemucs_ft')
audio, sr = sf.read('audio.wav')
# ... separation code
"
```

## Python Virtual Environment Management

```bash
# Create named venv for different projects
python -m venv .venv-podcast-guest
python -m venv .venv-podcast-production

# Activate
source .venv-podcast-guest/bin/activate

# List installed packages
pip list

# Export requirements
pip freeze > requirements.txt

# Update all packages
pip install --upgrade pip setuptools wheel
pip list --outdated | cut -d' ' -f1 | xargs -n1 pip install --upgrade

# Remove when done
deactivate
rm -rf .venv-podcast-guest
```

## Ollama Prompt Engineering Tips

```python
# Effective prompt structure for Llama3/local LLMs

prompt_template = '''You are a helpful assistant for podcasters. 
Task: {task}

Guidelines:
- Keep responses concise and practical
- Use markdown formatting for readability
- Output only the requested format, no prose outside it
- If uncertain, say "I'm not sure" rather than guessing

Episode context: {context}

Output format: {format_spec}'''

# Example usage
prompt = prompt_template.format(
    task="Generate show notes summary",
    context="Episode about podcast recording techniques",
    format_spec="JSON with keys: summary, topics, timestamps"
)
```

## Debugging Whisper Accuracy

```bash
# Test with different models to compare accuracy
whisper episode.mp3 --model tiny --language en --output_format txt --output_dir /tmp/tiny
whisper episode.mp3 --model small --language en --output_format txt --output_dir /tmp/small
whisper episode.mp3 --model medium --language en --output_format txt --output_dir /tmp/medium

# Compare outputs
diff /tmp/tiny/episode.txt /tmp/small/episode.txt
diff /tmp/small/episode.txt /tmp/medium/episode.txt
```

## Batch Processing Multiple Episodes

```bash
#!/bin/bash
# Process multiple episodes in a loop
for f in *.mp3; do
    echo "Processing: $f"
    whisper "$f" --model small --language en --output_format srt --output_dir ./transcripts
    python ./enhance-audio.py "$f" "enhanced-$f"
    python ./generate-shownotes.py "./transcripts/${f%.mp3}.srt" "./shownotes-${f%.mp3}.md"
done
```

## Memory Optimization for CPU-Only Users

```python
# If you encounter memory issues running Whisper + HTDemucs simultaneously:

# Option 1: Process sequentially, not in parallel
#   1. Transcribe first with Whisper
#   2. Then enhance audio with HTDemucs
#   3. Then generate show notes

# Option 2: Reduce Whisper model size
#   tiny -> small -> medium -> large

# Option 3: Limit PyTorch memory usage
import os
os.environ['PYTORCH_HIGH_WATERMARK_RATIO'] = '0.5'

# Option 4: Use xformers memory-efficient attention
pip install xformers
# Then your existing code benefits from memory optimization
```

## Related Guides

- [Getting Started](./01-getting-started.md) — installation and your first local AI workflow
- [Recording Enhancement Techniques](./02-enhancement-techniques.md) — noise reduction and vocal isolation
- [Chapter Markers From Transcript Content](./03-chapter-markers.md) — WebVTT chapter markers
- [Audience Growth Ideas Using Local AI](./04-audience-growth.md) — SEO and outreach
- [Workflow Tips for Local AI Podcast Production](./07-workflow-tips.md) — weekly production schedule

## License and Attribution

All scripts in this guide are MIT License. The Whisper model is by OpenAI. HTDemucs is by Facebook Research. Ollama is by the Ollama team. Llama3 is by Meta.

Please respect the individual licenses and give appropriate credit.

## Quick Reference Cheat Sheet

```bash
# Full episode workflow (one command sequence):
python3 -c "
import subprocess
import os

# Step 1: Transcribe
result = subprocess.run(['whisper', 'episode.mp3', '--model', 'small', '--language', 'en', '--output_format', 'srt', '--output_dir', 'transcripts'], capture_output=True, text=True)

# Step 2: Enhance audio
result = subprocess.run(['python3', 'enhance-audio.py', 'episode.mp3', 'enhanced-episode.mp3'], capture_output=True, text=True)

# Step 3: Generate show notes
result = subprocess.run(['python3', 'generate-shownotes.py', 'transcripts/episode.srt', 'shownotes.md'], capture_output=True, text=True)

# Step 4: Build site
result = subprocess.run(['make', 'build'], capture_output=True, text=True)

print('Workflow complete!')
"
```