from pathlib import Path
import asyncio
import re
import edge_tts


def safe_segment_name(index: int) -> str:
    return f"segment_{index:04d}.mp3"


async def _save_tts(text: str, voice: str, output_file: Path):
    communicate = edge_tts.Communicate(text=text, voice=voice)
    await communicate.save(str(output_file))


def generate_dubbed_segments(segments, output_dir: Path, voice: str = "en-US-AriaNeural"):
    """
    Generate one TTS file per translated segment. Files are kept separate so
    the editor can position each line using Whisper's original timestamps.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    generated = []

    for index, segment in enumerate(segments, start=1):
        text = re.sub(r"\s+", " ", segment["text"]).strip()
        output_file = output_dir / safe_segment_name(index)
        print(f"  Voice {index}/{len(segments)}: {text[:72]}{'...' if len(text) > 72 else ''}")
        try:
            asyncio.run(_save_tts(text, voice, output_file))
        except RuntimeError:
            # Supports callers running inside an existing asyncio event loop.
            loop = asyncio.new_event_loop()
            try:
                loop.run_until_complete(_save_tts(text, voice, output_file))
            finally:
                loop.close()

        generated.append({
            "start": float(segment["start"]),
            "end": float(segment["end"]),
            "text": text,
            "audio_path": output_file,
        })

    return generated
