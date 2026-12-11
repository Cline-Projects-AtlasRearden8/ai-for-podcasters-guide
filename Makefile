.PHONY: all build serve clean

all: build

# Build the static site for publishing. The site/ directory is checked in
# and contains index.html plus style.css; this target verifies and assembles it.
build:
	@echo "=== Building static site ==="
	@mkdir -p site
	@test -f site/index.html || { echo "ERROR: site/index.html is missing"; exit 1; }
	@test -f site/style.css || { echo "ERROR: site/style.css is missing"; exit 1; }
	@echo "=== Static site built successfully in site/ ==="
	@ls -la site/

# Example workflow targets (require ffmpeg, Whisper models, and an audio file;
# run these manually with your own episode):
#
#   transcripts:
#       whisper ./my-episode.mp3 --model small --language en --output_format srt --output_dir ./transcripts
#
#   python ./enhance-audio.py ./my-episode.mp3 ./enhanced-episode.mp3
#
#   python ./generate-shownotes.py ./transcripts/episode.srt ./shownotes.md

serve: build
	@echo "=== Starting development server ==="
	python -m http.server 8000

clean:
	@echo "=== Cleaning up ==="
	rm -rf transcripts enhanced-episode.mp3 shownotes.md