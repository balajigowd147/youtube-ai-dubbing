from unittest.mock import patch

import pytest

from ai_dubber.app.pipeline import process_video
from ai_dubber.app.translator import translate_text
from ai_dubber.main import main, validate_url


def test_translate_text_empty():
    assert translate_text("") == ""
    assert translate_text("   ") == "   "


def test_validate_url_valid():
    assert validate_url("https://www.youtube.com/watch?v=12345") == "https://www.youtube.com/watch?v=12345"


def test_validate_url_invalid():
    with pytest.raises(ValueError, match="Invalid URL provided"):
        validate_url("not_a_url")


def test_process_video_invalid_translator_mode():
    with patch("ai_dubber.app.pipeline.download_youtube_video") as mock_download, \
         patch("ai_dubber.app.pipeline.extract_audio"):
        
        mock_download.return_value = "dummy_video.mp4"
        
        with pytest.raises(ValueError, match="Invalid translator_mode"):
            process_video("https://www.youtube.com/watch?v=dQw4w9WgXcQ", translator_mode="invalid")


def test_main_argparse_error():
    with patch("sys.argv", ["main.py"]), pytest.raises(SystemExit):
        main()
