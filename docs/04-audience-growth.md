# Audience Growth Ideas Using Local AI

Beyond production, AI can help you grow your audience. These techniques all run locally, preserving your privacy and avoiding API costs.

## AI-Assisted Episode Research

Before each episode, use a local LLM to research topics, find interesting angles, and identify potential guests.

```bash
# Research a topic for your next episode using Ollama
ollama run llama3 "Research 5 interesting sub-topics about true crime podcasts with unclear resolution"
```

## Transcript-Driven Show Notes SEO

Generate SEO-optimized show notes that help episodes rank in both podcast platforms and Google search. Local AI means your research data stays private.

```python
def generate_seo_shownotes(transcript_path, episode_title):
    '''Generate SEO show notes from a transcript using local AI.'''
    import subprocess
    
    with open(transcript_path, 'r', encoding='utf-8') as f:
        transcript = f.read()
    
    prompt = f'''Given this podcast transcript, generate SEO-optimized show notes.
    
    Episode title: {episode_title}
    
    Generate:
    1. A 30-word episode summary (for meta description)
    2. 5-7 key topics covered (comma-separated, for tags/categories)
    3. 3 resource/people mentions with brief descriptions
    4. 3 natural-sounding timestamps for chapter markers
    5. 3 suggestions for related future episode topics
    
    Format as JSON with keys: summary, topics, resources, timestamps, future_episodes
    
    Transcript:
    {transcript[:8000]}
    '''
    
    result = subprocess.run(['ollama', 'run', 'llama3'], 
        input=prompt, capture_output=True, text=True)
    
    import json
    notes = json.loads(result.stdout)
    return notes
```

## Email Outreach Templates from Episode Content

After recording, use local AI to extract interesting quotes and draft outreach emails for mentioned guests, related community forums, newsletter subscribers, and social media teaser copy.

```python
def draft_outreach_from_transcript(transcript_path, your_name='Podcaster'):
    with open(transcript_path, 'r', encoding='utf-8') as f:
        transcript = f.read()
    
    prompt = f'''Given this podcast transcript, extract 3 memorable quotes that would be good for social media promotion.
    For each quote, also suggest:
    - A 1-sentence email introduction to the quoted person
    - A tweet/post format (under 280 characters)
    - An Instagram caption format
    
    Keep it professional and warm. The podcaster's name is {your_name}.
    
    Transcript (first 5000 chars):
    {transcript[:5000]}
    '''
    
    result = subprocess.run(['ollama', 'run', 'llama3'], 
        input=prompt, capture_output=True, text=True)
    print(result.stdout)
```

## Related Guides

- [Getting Started](./01-getting-started.md) — installation and your first local AI workflow
- [Chapter Markers From Transcript Content](./03-chapter-markers.md) — chapter markers that help listeners navigate your episodes