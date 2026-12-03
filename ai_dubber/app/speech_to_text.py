import torch
from faster_whisper import WhisperModel

_models = {}


def _get_model(device="auto", model_size="small"):
    """Return a cached WhisperModel for the resolved device, compute type, and model size."""
    if device == "auto":
        resolved_device = "cuda" if torch.cuda.is_available() else "cpu"
    else:
        resolved_device = device

    compute_type = "float16" if resolved_device == "cuda" else "int8"
    key = (resolved_device, compute_type, model_size)

    if key not in _models:
        _models[key] = WhisperModel(
            model_size,
            device=resolved_device,
            compute_type=compute_type,
        )

    return _models[key]


def audio_to_text(audio_path, device="auto", task="translate", model_size="small"):
    """Transcribe audio into timestamped segments (task='translate' or 'task='transcribe')."""
    model = _get_model(device=device, model_size=model_size)

    segments, info = model.transcribe(audio_path, task=task, beam_size=5)

    print("Detected language:", info.language)

    return [
        {
            "start": float(segment.start),
            "end": float(segment.end),
            "text": segment.text.strip(),
        }
        for segment in segments
        if segment.text.strip()
    ]
