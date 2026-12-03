from unittest.mock import patch

import pytest

from ai_dubber.main import main, validate_url


def test_validate_url():
    assert validate_url("https://youtu.be/abc") == "https://youtu.be/abc"
    with pytest.raises(ValueError):
        validate_url("invalid-url")


def test_main_success():
    with patch("sys.argv", ["main.py", "--url", "https://www.youtube.com/watch?v=123", "--translator", "whisper"]), \
         patch("ai_dubber.main.process_video", return_value="final.mp4") as mock_process:
        main()
        mock_process.assert_called_once()
