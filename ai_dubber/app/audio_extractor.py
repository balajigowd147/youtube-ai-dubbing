import shutil
import subprocess
from pathlib import Path


def _check_ffmpeg():
    """Verify that ffmpeg is available on PATH."""
    if shutil.which("ffmpeg") is None:
        raise RuntimeError(
            "ffmpeg is not installed or not found on PATH. "
            "Install ffmpeg and ensure it is on your PATH:\n"
            "  - Windows: winget install Gyan.FFmpeg (or download from https://ffmpeg.org/download.html)\n"
            "  - macOS:   brew install ffmpeg\n"
            "  - Linux:   sudo apt install ffmpeg"
        )


def extract_audio(video_path, audio_path):
    """Extract 16 kHz mono PCM WAV audio from video_path to audio_path."""
    _check_ffmpeg()

    video_path = Path(video_path)
    audio_path = Path(audio_path)
    audio_path.parent.mkdir(parents=True, exist_ok=True)

    command = [
        "ffmpeg",
        "-y",
        "-i", str(video_path),
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-acodec", "pcm_s16le",
        str(audio_path),
    ]

    subprocess.run(command, check=True)
    return audio_path
