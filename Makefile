.PHONY: all build serve clean

all: build

build: transcripts enhanced-shownotes
	@echo "=== Building static site ==="
	mkdir -p site
	# Copy index.html and style.css (already there)
	# In a real build, you might process templates
	@echo "=== Site built successfully ==="
	@ls -la site/

transcripts: *.mp3
	@echo "=== Generating transcript ==="
	whisper $< --model small --language en --output_format srt --output_dir ./transcripts

enhanced-shownotes: transcripts
	@echo "=== Enhancing audio ==="
	python ./enhance-audio.py $< ./enhanced-episode.mp3
	@echo "=== Generating show notes ==="
	python ./generate-shownotes.py transcripts/episode.srt ./shownotes.md

serve: build
	@echo "=== Starting development server ==="
	python -m http.server 8000

clean:
	@echo "=== Cleaning up ==="
	rm -rf transcripts enhanced-episode.mp3 shownotes.md site/