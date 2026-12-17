from pathlib import Path
import whisper


def transcribe_and_translate(video_path: Path, model_name: str = "base"):
    """
    Whisper task='translate' transcribes speech and translates it to English.
    Returned segment start/end timestamps are in seconds.
    """
    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")

    print(f"Loading Whisper '{model_name}' model (first run downloads model files)...")
    model = whisper.load_model(model_name)
    result = model.transcribe(
        str(video_path),
        task="translate",
        fp16=False,       # Safe default for CPU/Windows.
        verbose=False,
    )

    cleaned = []
    for item in result.get("segments", []):
        text = (item.get("text") or "").strip()
        start = max(0.0, float(item.get("start", 0.0)))
        end = max(start, float(item.get("end", start)))
        if text and end > start:
            cleaned.append({"start": start, "end": end, "text": text})

    return cleaned, result.get("language")
