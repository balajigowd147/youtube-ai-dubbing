import pytest
from unittest.mock import patch, MagicMock
from ai_dubber.app.pipeline import process_video


def test_process_video_whisper_mode():
    with patch("ai_dubber.app.pipeline.download_youtube_video") as mock_download, \
         patch("ai_dubber.app.pipeline.extract_audio") as mock_extract, \
         patch("ai_dubber.app.pipeline.audio_to_text") as mock_audio_to_text, \
         patch("ai_dubber.app.pipeline.text_to_speech") as mock_tts, \
         patch("ai_dubber.app.pipeline.merge_audio_video") as mock_merge:
        
        mock_download.return_value = "source.mp4"
        mock_audio_to_text.return_value = [{"start": 0.0, "end": 1.0, "text": "Hello"}]
        mock_merge.return_value = "final.mp4"

        result = process_video("https://www.youtube.com/watch?v=123", translator_mode="whisper")
        assert result == "final.mp4"
        mock_audio_to_text.assert_called_once()


def test_process_video_marian_mode():
    with patch("ai_dubber.app.pipeline.download_youtube_video") as mock_download, \
         patch("ai_dubber.app.pipeline.extract_audio") as mock_extract, \
         patch("ai_dubber.app.pipeline.audio_to_text") as mock_audio_to_text, \
         patch("ai_dubber.app.pipeline.translate_text") as mock_translate, \
         patch("ai_dubber.app.pipeline.text_to_speech") as mock_tts, \
         patch("ai_dubber.app.pipeline.merge_audio_video") as mock_merge:
        
        mock_download.return_value = "source.mp4"
        mock_audio_to_text.return_value = [{"start": 0.0, "end": 1.0, "text": "नमस्ते"}]
        mock_translate.return_value = "Hello"
        mock_merge.return_value = "final.mp4"

        result = process_video("https://www.youtube.com/watch?v=123", translator_mode="marian")
        assert result == "final.mp4"
        mock_translate.assert_called_once_with("नमस्ते", model_name="Helsinki-NLP/opus-mt-hi-en")
