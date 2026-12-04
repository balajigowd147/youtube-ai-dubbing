import argparse
import sys
from urllib.parse import urlparse
import subprocess 
from yt_dlp.utils import DownloadError

from ai_dubber.app.pipeline import process_video


def validate_url(url):
    """Validate that the provided URL has a scheme and netloc."""
    parsed = urlparse(url)
    if not parsed.scheme or not parsed.netloc:
        raise ValueError(
            f"Invalid URL provided: '{url}'. "
            "Please provide a valid HTTP/HTTPS URL (e.g., https://www.youtube.com/watch?v=...)."
        )
    return url


def main():
    parser = argparse.ArgumentParser(description="YouTube AI Dubbing Pipeline")
    parser.add_argument("--url", required=True, help="YouTube video URL to dub")
    parser.add_argument("--model-size", default="small", help="Whisper model size (default: small)")
    parser.add_argument("--device", default="auto", help="Device to run inference on (default: auto)")
    parser.add_argument(
        "--translator",
        choices=["whisper", "marian"],
        default="whisper",
        help="Translator mode: 'whisper' or 'marian' (default: whisper)"
    )
    parser.add_argument("--output-dir", default=None, help="Optional output directory for job artifacts")

    args = parser.parse_args()

    try:
        validated_url = validate_url(args.url)
        print(f"Starting video processing for: {validated_url}")
        print(f"Configuration: model_size={args.model_size}, device={args.device}, translator={args.translator}")

        kwargs = {
            "device": args.device,
            "translator_mode": args.translator,
            "model_size": args.model_size,
        }
        if args.output_dir:
            kwargs["jobs_dir"] = args.output_dir

        result = process_video(validated_url, **kwargs)

        print("Process completed successfully!")
        print("Output saved at:", result)
    except (ValueError, RuntimeError, OSError, subprocess.SubprocessError, DownloadError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
