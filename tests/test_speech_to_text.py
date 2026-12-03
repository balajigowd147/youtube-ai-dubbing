import pytest
from unittest.mock import patch, MagicMock
from ai_dubber.app.speech_to_text import audio_to_text


def test_audio_to_text_whisper():
    mock_model = MagicMock()
    mock_segment = MagicMock()
    mock_segment.start = 0.0
    mock_segment.end = 2.5
    mock_segment.text = "Hello world"
    
    mock_info = MagicMock()
    mock_info.language = "en"
    
    mock_model.transcribe.return_value = ([mock_segment], mock_info)

    with patch("ai_dubber.app.speech_to_text._get_model", return_value=mock_model):
        segments = audio_to_text("dummy.wav", device="cpu", task="translate", model_size="tiny")
        assert len(segments) == 1
        assert segments[0]["start"] == 0.0
        assert segments[0]["end"] == 2.5
        assert segments[0]["text"] == "Hello world"
        mock_model.transcribe.assert_called_once_with("dummy.wav", task="translate", beam_size=5)
