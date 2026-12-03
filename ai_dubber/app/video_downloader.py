from pathlib import Path

import yt_dlp


def download_youtube_video(url, output_path):
    """Download a YouTube video to the specified output_path and return its Path."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    target_format = output_path.suffix.lstrip(".").lower() or "mp4"
    ydl_opts = {
        "format": "bestvideo+bestaudio/best",
        "outtmpl": f"{output_path.with_suffix('')}.%(ext)s",
        "merge_output_format": target_format,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        requested = info.get("requested_downloads") if isinstance(info, dict) else None
        if requested and requested[0].get("filepath"):
            downloaded_path = Path(requested[0]["filepath"])
        else:
            downloaded_path = Path(ydl.prepare_filename(info))

    expected_merged = output_path.with_suffix(f".{target_format}")
    final_path = expected_merged if expected_merged.exists() else downloaded_path

    print("Video downloaded at:", final_path)
    return final_path
