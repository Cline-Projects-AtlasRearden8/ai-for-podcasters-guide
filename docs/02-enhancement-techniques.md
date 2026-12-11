# Recording Enhancement Techniques with Local AI

Your microphone captures sound, but the environment and equipment quality determine what the listener actually hears. This section covers local AI techniques to enhance recordings without sending audio to the cloud.

## Noise Reduction

Background noise — air conditioning, computer fans, traffic — is the #1 complaint from podcast listeners. Professional plugins cost hundreds and often send audio to the cloud. Here's how to do it locally.

### Pyannote-Audio Voice Activity Detection

```bash
pip install pyannote.audio
```

Pyannote provides state-of-the-art VAD that identifies speech vs. noise segments, running completely offline.

### Open-Source Vocal Isolation (HTDemucs)

```bash
pip install demucs
```

HTDemucs separates audio into drums, bass, other, and vocals using a pre-trained convolutional network. The vocal stem can then be re-combined with a denoised version of the non-vocal elements.

```python
from demucs import pretrained
from demucs.apply import apply_model
import torch
import soundfile as sf
import numpy as np

model = pretrained.get_model("htdemucs_ft")
audio, sample_rate = sf.read("./my-recording.wav")
if audio.ndim == 1:
    audio = np.stack([audio, audio])

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = model.to(device)
audio_tensor = torch.from_numpy(audio).float().unsqueeze(0).to(device)
sources = model(audio_tensor).detach()
vocals = sources[0]
```

After separation, apply noise reduction only to the vocal stem, then re-mix for a cleaner full output.

## Loudness Normalization (EBU R128)

Platforms normalize to different targets: Apple Podcasts -16 LUFS, Spotify -11 LUFS, YouTube -14 LUFS.

```bash
pip install pyloudnorm
```

```python
import pyloudnorm as pylm
import soundfile as sf
import numpy as np

audio, sample_rate = sf.read("./my-recording.wav")
meter = pylm.Meter(sample_rate)
integrated_loudness = meter.integrated_loudness(audio)
target_loudness = -16.0  # LUFS
gain_db = target_loudness - integrated_loudness
gain = np.power(10, gain_db / 20)
normalized_audio = audio * gain

sf.write("./normalized-episode.wav", normalized_audio, sample_rate)
```

Always check True Peak levels after normalization. A safe workflow: target -16 LUFS with true peak no higher than -1 dBTP.

## Related Guides

- [Getting Started](./01-getting-started.md) — installation and your first local AI workflow
- [Chapter Markers From Transcript Content](./03-chapter-markers.md) — add navigable chapters to your enhanced episodes