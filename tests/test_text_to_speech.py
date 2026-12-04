from unittest.mock import MagicMock, patch

from ai_dubber.app.text_to_speech import get_media_duration, text_to_speech


def test_get_media_duration():
    with (
        patch("shutil.which", return_value="/usr/bin/ffprobe"),
        patch("subprocess.run") as mock_run,
    ):
        mock_run.return_value.stdout = "10.5\n"
        duration = get_media_duration("dummy.mp4")
        assert duration == 10.5


def test_text_to_speech_basic():
    segments = [{"start": 0.0, "end": 1.0, "text": "Test"}]
    with patch("ai_dubber.app.text_to_speech.get_media_duration", return_value=1.0), \
         patch("ai_dubber.app.text_to_speech.gTTS") as mock_gtts, \
         patch("ai_dubber.app.text_to_speech.AudioSegment") as mock_audio_segment:
        
        mock_tts_instance = MagicMock()
        mock_gtts.return_value = mock_tts_instance
        
        mock_segment_instance = MagicMock()
        mock_audio_segment.from_mp3.return_value = mock_segment_instance
        mock_audio_segment.silent.return_value = mock_segment_instance
        mock_audio_segment.empty.return_value = mock_segment_instance

        output_path = text_to_speech(segments, "output.wav")
        assert output_path.name == "output.wav"
        mock_gtts.assert_called_once_with(text="Test", lang="en")
