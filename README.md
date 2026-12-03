# YouTube AI Dubbing

This project automatically downloads, translates, and dubs YouTube videos into English using AI (Faster-Whisper, Hugging Face Transformers MarianMT, gTTS, and FFmpeg).

## Features

* **Video Download**: Download YouTube videos using `yt-dlp` (`video_downloader.py`)
* **Audio Extraction**: Extract audio tracks using FFmpeg (`audio_extractor.py`)
* **Speech-to-Text & Translation**: Transcribe and translate audio via Faster-Whisper or MarianMT (`speech_to_text.py`, `translator.py`)
* **Text-to-Speech (TTS)**: Synthesize English speech matching segment durations (`text_to_speech.py`)
* **Video Merging**: Combine generated audio with source video (`merge_audio_video.py`)

## Project Structure

```
youtube-ai-dubbing
│
├── ai_dubber
│   ├── app
│   │   ├── __init__.py
│   │   ├── audio_extractor.py
│   │   ├── merge_audio_video.py
│   │   ├── pipeline.py
│   │   ├── speech_to_text.py
│   │   ├── text_to_speech.py
│   │   ├── translator.py
│   │   └── video_downloader.py
│   ├── data
│   │   └── jobs
│   └── main.py
│
├── tests
│   ├── test_dubber.py
│   ├── test_main.py
│   ├── test_pipeline.py
│   ├── test_speech_to_text.py
│   └── test_text_to_speech.py
│
├── .github
│   └── workflows
│       └── ci.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

## Installation

Clone the repository and install dependencies:

```bash
git clone https://github.com/balajigowd147/youtube-ai-dubbing.git
cd youtube-ai-dubbing
pip install -r requirements.txt
```

*(Ensure `ffmpeg` and `ffprobe` are installed and available on your system PATH.)*

## Usage & CLI Flags

Run the pipeline via Python:

```bash
python -m ai_dubber.main --url "https://www.youtube.com/watch?v=..." [--model-size small] [--device auto] [--translator whisper] [--output-dir path/to/dir]
```

### CLI Arguments:
* `--url` (required): YouTube video URL to download and dub.
* `--model-size` (default: `"small"`): Whisper model size (`tiny`, `base`, `small`, `medium`, `large`).
* `--device` (default: `"auto"`): Inference device (`cpu`, `cuda`, `auto`).
* `--translator` (choices: `["whisper", "marian"]`, default: `"whisper"`):
  * `whisper`: Uses Faster-Whisper with `task="translate"`.
  * `marian`: Transcribes in source language (`task="transcribe"`) and translates segments using Hugging Face MarianMT (`translator.py`).
* `--output-dir` (optional): Custom directory to store job artifacts and final video.

## Docker Usage

Build the Docker image:

```bash
docker build -t ai-dubber .
```

Run the container:

```bash
docker run --rm ai-dubber --url "https://www.youtube.com/watch?v=..."
```

## Pipeline Workflow

1. **Download Video**: Fetches the video stream using `yt-dlp`.
2. **Extract Audio**: Extracts WAV audio from the video source.
3. **Speech-to-Text / Translation**: Transcribes and translates audio into timestamped English segments (`whisper` or `marian` mode).
4. **Text-to-Speech**: Synthesizes English voiceover segments using `gTTS` and fits them to segment timestamps with FFmpeg speed adjustment.
5. **Merge Audio & Video**: Combines the dubbed English audio track with the original video.

## Testing & CI

Run tests using pytest:

```bash
pytest
```

Continuous integration is configured via GitHub Actions (`.github/workflows/ci.yml`), running lint checks (Ruff) and tests across pushes and pull requests.

---

Made with Python and AI.
