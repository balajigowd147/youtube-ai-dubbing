from datetime import datetime
from pathlib import Path
import re
from urllib.parse import parse_qs, urlparse

from .audio_extractor import extract_audio
from .merge_audio_video import merge_audio_video
from .speech_to_text import audio_to_text
from .translator import translate_text
from .text_to_speech import text_to_speech
from .video_downloader import download_youtube_video

DEFAULT_JOBS_DIR = Path(__file__).resolve().parent.parent / "data" / "jobs"


def _extract_video_id(url):
    """Extract a filesystem-safe video ID from a YouTube URL, or return None."""
    parsed = urlparse(url)
    candidate = parse_qs(parsed.query).get("v", [None])[0]
    if not candidate:
        parts = [part for part in parsed.path.split("/") if part]
        if parsed.netloc.endswith("youtu.be") and parts:
            candidate = parts[0]
        elif len(parts) >= 2 and parts[0] in {"shorts", "embed", "live", "v"}:
            candidate = parts[1]

    if not candidate:
        return None

    sanitized = re.sub(r"[^A-Za-z0-9_-]", "", candidate)
    return sanitized or None


def _create_job_dir(url, jobs_dir=DEFAULT_JOBS_DIR):
    """Create a unique per-run job directory under ai_dubber/data/jobs/."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    video_id = _extract_video_id(url)
    folder_name = f"{video_id}_{timestamp}" if video_id else timestamp

    job_dir = Path(jobs_dir) / folder_name
    job_dir.mkdir(parents=True, exist_ok=True)
    return job_dir


def process_video(
    url,
    jobs_dir=DEFAULT_JOBS_DIR,
    output_video_path=None,
    device="auto",
    translator_mode="whisper",
    translator_model="Helsinki-NLP/opus-mt-hi-en",
    model_size="small",
):
    """Download a video, dub it into English, and store all artifacts in a job dir."""
    job_dir = _create_job_dir(url, jobs_dir=jobs_dir)

    source_video_path = job_dir / "source_video.mp4"
    audio_path = job_dir / "extracted.wav"
    output_audio_path = job_dir / "english_audio.wav"
    final_video_path = Path(output_video_path) if output_video_path else job_dir / "final_video.mp4"

    downloaded_video = download_youtube_video(url, source_video_path)

    extract_audio(downloaded_video, audio_path)

    if translator_mode == "whisper":
        segments = audio_to_text(str(audio_path), device=device, task="translate", model_size=model_size)
    elif translator_mode == "marian":
        raw_segments = audio_to_text(str(audio_path), device=device, task="transcribe", model_size=model_size)
        segments = []
        for seg in raw_segments:
            translated_text = translate_text(seg["text"], model_name=translator_model)
            segments.append({
                "start": seg["start"],
                "end": seg["end"],
                "text": translated_text,
            })
    else:
        raise ValueError(
            f"Invalid translator_mode: {translator_mode}. Expected 'whisper' or 'marian'."
        )

    print("\n--- TRANSCRIPTION SAMPLE ---")
    for seg in segments[:5]:
        print(f"[{seg['start']:.2f}s -> {seg['end']:.2f}s] {seg['text']}")
    print("-----------------------------")

    text_to_speech(segments, output_audio_path, video_path=downloaded_video)

    return merge_audio_video(
        video_path=downloaded_video,
        audio_path=output_audio_path,
        output_path=final_video_path,
    )
