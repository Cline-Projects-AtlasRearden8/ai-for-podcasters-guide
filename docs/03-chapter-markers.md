# Chapter Markers From Transcript Content

Listening apps support chapter markers that let listeners jump between sections. Creating these manually is tedious — local AI can automate it.

## Extracting Topical Boundaries

The approach: read your Whisper transcript, identify topic shifts using keyword density and sentence embedding similarity, generate chapter titles, and output chapter marker data in the format your podcast player expects.

### Parse SRT Transcript

```python
def parse_srt(path):
    """Parse an SRT file into a list of (index, start_time, end_time, text) tuples."""
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    blocks = content.strip().split('\n\n')
    entries = []
    for block in blocks:
        lines = block.split('\n')
        timecode_line = lines[1]
        text = ' '.join(lines[2:])
        
        parts = timecode_line.split(' --> ')
        start_str, end_str = parts[0], parts[1]
        
        def parse_timecode(tc):
            h, m, s = tc.split(':')
            s, ms = s.split(',')
            return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000
        
        entry = {
            'index': int(lines[0]),
            'start': parse_timecode(start_str),
            'end': parse_timecode(end_str),
            'text': text
        }
        entries.append(entry)
    
    return entries
```

### TF-IDF Key Topics

```python
def extract_key_topics(entries, top_n=10):
    """Extract the most important topics using TF-IDF."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    import numpy as np
    
    texts = [e['text'] for e in entries]
    vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(texts)
    
    scores = np.array(tfidf_matrix.sum(axis=0)).flatten()
    feature_names = vectorizer.get_feature_names_out()
    
    top_indices = np.argsort(-scores)[:top_n]
    topics = [(feature_names[i], float(scores[i])) for i in top_indices]
    return sorted(topics, key=lambda x: x[1], reverse=True)
```

### Chapter Boundary Detection

```python
def find_chapter_boundaries(entries, threshold=0.4):
    """Find natural chapter boundaries based on topic similarity."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    import numpy as np
    
    texts = [e['text'] for e in entries]
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf = vectorizer.fit_transform(texts)
    
    # Similarity between adjacent segments
    similarities = []
    for i in range(len(tfidf) - 1):
        sim = cosine_similarity(tfidf[i:i+1], tfidf[i+1:i+2])[0, 0]
        similarities.append(sim)
    
    # Boundaries occur where similarity drops below threshold
    boundaries = []
    for i, sim in enumerate(similarities):
        if sim < threshold:
            boundaries.append({
                'start_time': entries[i]['end'],
                'end_time': entries[i + 1]['start'],
                'similarity': float(sim)
            })
    
    return boundaries
```

### Output in WebVTT Format

```python
def output_webvt(entries, boundaries, output_path):
    """Output chapter markers in WebVTT format."""
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("WEBVTT\n\n")
        
        # Create entries for each boundary
        for i, b in enumerate(boundaries):
            start_min = b['start_time'] // 60
            start_sec = b['start_time'] % 60
            end_min = b['end_time'] // 60
            end_sec = b['end_time'] % 60
            
            # Find the best topic title for this chapter
            chapter_text = entries[i]['text' if i < len(entries) else '']
            
            f.write(f"{start_min:02d}:{start_sec:06.3f} --> {end_min:02d}:{end_sec:06.3f}\n")
            f.write(f"Chapter {i+1}: {chapter_text[:40]}\n\n")
```

### Usage Example

```python
entries = parse_srt('./transcripts/episode.srt')
boundaries = find_chapter_boundaries(entries, threshold=0.35)
output_webvt(entries, boundaries, './chapters.vtt')
```

## Customizing Chapter Quality

The `threshold` parameter controls how aggressively the script splits your episode:
- **Higher threshold** (0.5+): Fewer, larger chapters — good for short episodes
- **Lower threshold** (0.3): More, smaller chapters — good for long episodes (90+ minutes)

You can also manually adjust by adding or removing boundaries after the automated run, using the SRT timing as reference.

## Related Guides

- [Getting Started](./01-getting-started.md) — installation and your first local AI workflow
- [Audience Growth Ideas Using Local AI](./04-audience-growth.md) — use chapters and transcripts to grow your audience