#!/usr/bin/env python3
"""Enhance podcast audio using local AI vocal isolation (HTDemucs)."""

import sys
import os
import argparse

try:
    import numpy as np
    import soundfile as sf
    import torch
    from demucs import pretrained
    from demucs.apply import apply_model
except (ImportError, OSError) as exc:
    sys.exit(
        f"ERROR: Missing dependency: {exc}\n"
        "Install the project dependencies first:\n"
        "    pip install -r requirements.txt\n"
        "You also need ffmpeg on your PATH (macOS: brew install ffmpeg; Ubuntu: sudo apt install ffmpeg)."
    )


def main():
    parser = argparse.ArgumentParser(
        description="Enhance podcast audio using local AI vocal isolation"
    )
    parser.add_argument("input", help="Path to input audio file")
    parser.add_argument("output", help="Path to output enhanced audio file")
    args = parser.parse_args()

    # Load input audio
    audio, sample_rate = sf.read(args.input)
    if audio.ndim == 1:
        audio = np.stack([audio, audio])  # mono -> stereo

    # Load HTDemucs model (downloads once, runs locally thereafter)
    model = pretrained.get_model("htdemucs_ft")

    # Move to device if GPU available, otherwise CPU
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)

    # Prepare audio tensor
    audio_tensor = torch.from_numpy(audio.astype(np.float32)).float().unsqueeze(0).to(device)

    # Apply the model to separate sources
    with torch.no_grad():
        sources = model(audio_tensor).detach()

    # sources shape: (1, n_stems, n_channels, n_samples)
    # Typical order: drums, bass, other, vocals
    # We'll take the vocal stem (index 3) and keep the rest as-mixed
    vocals = sources[0, 3]  # vocal stem
    rest = sources[0, :3]   # drums, bass, other - mix these back

    # Mix vocals back with the original non-vocal elements
    # First, mix the rest channels
    rest_mixed = torch.sum(rest, dim=0)  # sum the 3 non-vocal stems
    
    # Combine vocal stem with mixed non-vocal elements
    # Ensure same number of channels
    if vocals.shape[0] == 1:
        vocals = vocals.repeat(2, 1)  # stereo
    if rest_mixed.shape[0] == 1:
        rest_mixed = rest_mixed.repeat(2, 1)  # stereo

    # Mix at appropriate levels (vocals at full, rest at -6dB equivalent)
    enhanced = vocals + rest_mixed * 0.5  # 0.5 amplitude = -6dB approx

    # Clip to valid range
    enhanced = torch.clamp(enhanced, -1.0, 1.0)

    # Convert back to numpy
    enhanced_audio = enhanced.cpu().numpy()

    # Write output (same sample rate as input)
    sf.write(args.output, enhanced_audio, sample_rate)
    print(f"Enhanced audio written to: {args.output}")


if __name__ == "__main__":
    main()