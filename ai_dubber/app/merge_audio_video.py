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


def merge_audio_video(video_path, audio_path, output_path):
    """Mux the aligned dubbed audio track with the original video stream."""
    _check_ffmpeg()

    video_path = Path(video_path)
    audio_path = Path(audio_path)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    command = [
        "ffmpeg",
        "-y",
        "-i", str(video_path),
        "-i", str(audio_path),
        "-c:v", "copy",
        "-c:a", "aac",
        "-map", "0:v:0",
        "-map", "1:a:0",
        str(output_path),
    ]

    subprocess.run(command, check=True)

    print("Video with new audio saved at:", output_path)
    return output_path
