from pathlib import Path
import shutil
import subprocess
import tempfile

from gtts import gTTS
from pydub import AudioSegment

TARGET_FRAME_RATE = 24000
TARGET_CHANNELS = 1


def _require_tool(tool_name):
    """Ensure a required CLI binary is available on PATH."""
    if shutil.which(tool_name) is None:
        raise RuntimeError(
            f"{tool_name} is not installed or not found on PATH. "
            "Install ffmpeg and ensure it is on your PATH."
        )


def get_media_duration(media_path):
    """Return the duration of a media file in seconds using ffprobe."""
    _require_tool("ffprobe")
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(media_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(result.stdout.strip())


def _build_atempo_filter(speed_factor):
    """Build an ffmpeg atempo filter chain keeping each stage in [0.5, 2.0]."""
    factors = []
    remaining = speed_factor
    while remaining > 2.0:
        factors.append(2.0)
        remaining /= 2.0
    while remaining < 0.5:
        factors.append(0.5)
        remaining /= 0.5
    factors.append(remaining)
    return ",".join(f"atempo={factor:.6f}" for factor in factors)


def _speed_up_audio(input_path, output_path, speed_factor):
    """Time-stretch an audio file using ffmpeg's pitch-preserving atempo filter."""
    _require_tool("ffmpeg")
    atempo_filter = _build_atempo_filter(speed_factor)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i", str(input_path),
            "-filter:a", atempo_filter,
            str(output_path),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )


def _normalize_audio(audio):
    """Normalize sample rate and channel count for consistent overlay."""
    return audio.set_frame_rate(TARGET_FRAME_RATE).set_channels(TARGET_CHANNELS)


def _fit_segment_audio(seg_audio, target_ms, tmp_dir, index):
    """Adjust speed or pad trailing silence so seg_audio matches target_ms."""
    seg_audio = _normalize_audio(seg_audio)
    if target_ms <= 0:
        return AudioSegment.empty()

    current_ms = len(seg_audio)
    if current_ms > target_ms:
        speed_factor = current_ms / target_ms
        raw_wav = tmp_dir / f"raw_{index}.wav"
        fast_wav = tmp_dir / f"fast_{index}.wav"
        seg_audio.export(str(raw_wav), format="wav")
        _speed_up_audio(raw_wav, fast_wav, speed_factor)
        seg_audio = _normalize_audio(AudioSegment.from_wav(str(fast_wav)))
        if len(seg_audio) > target_ms:
            seg_audio = seg_audio[:target_ms]

    if len(seg_audio) < target_ms:
        silence = AudioSegment.silent(
            duration=target_ms - len(seg_audio),
            frame_rate=TARGET_FRAME_RATE,
        ).set_channels(TARGET_CHANNELS)
        seg_audio = seg_audio + silence

    return seg_audio


def text_to_speech(segments, output_path, total_duration=None, video_path=None):
    """Synthesize TTS per segment and align onto a track matching video duration."""
    output_path = Path(output_path)
    if total_duration is None and video_path is not None:
        total_duration = get_media_duration(video_path)

    max_end_ms = max(
        (int(round(seg["end"] * 1000)) for seg in segments),
        default=0,
    )
    duration_ms = int(round(total_duration * 1000)) if total_duration is not None else 0
    total_ms = max(max_end_ms, duration_ms)

    aligned = AudioSegment.silent(
        duration=total_ms,
        frame_rate=TARGET_FRAME_RATE,
    ).set_channels(TARGET_CHANNELS)

    with tempfile.TemporaryDirectory() as tmp_dir_str:
        tmp_dir = Path(tmp_dir_str)
        for i, seg in enumerate(segments):
            text = seg.get("text", "").strip()
            if not text:
                continue

            start_ms = max(0, int(round(seg["start"] * 1000)))
            end_ms = max(start_ms, int(round(seg["end"] * 1000)))
            target_ms = end_ms - start_ms
            if target_ms <= 0:
                continue

            mp3_path = tmp_dir / f"seg_{i}.mp3"
            gTTS(text=text, lang="en").save(str(mp3_path))

            seg_audio = AudioSegment.from_mp3(str(mp3_path))
            fitted = _fit_segment_audio(seg_audio, target_ms, tmp_dir, i)
            aligned = aligned.overlay(fitted, position=start_ms)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    export_format = output_path.suffix.lstrip(".").lower() or "wav"
    aligned.export(str(output_path), format=export_format)
    return output_path
