from pathlib import Path
import subprocess
import shutil
import tempfile
from pydub import AudioSegment


def _run(command):
    completed = subprocess.run(
        command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    if completed.returncode != 0:
        detail = completed.stderr[-2500:] if completed.stderr else "No FFmpeg details."
        raise RuntimeError(f"FFmpeg command failed:\n{detail}")
    return completed


def _atempo_filter(speed: float) -> str:
    """Build an FFmpeg atempo chain; each filter factor must be between 0.5 and 2."""
    if speed <= 0:
        raise ValueError("Speed factor must be positive.")
    factors = []
    remaining = speed
    while remaining > 2.0:
        factors.append(2.0)
        remaining /= 2.0
    while remaining < 0.5:
        factors.append(0.5)
        remaining /= 0.5
    factors.append(remaining)
    return ",".join(f"atempo={factor:.6f}" for factor in factors)


def _get_duration_seconds(audio_path: Path) -> float:
    audio = AudioSegment.from_file(audio_path)
    return len(audio) / 1000.0


def create_dubbed_video(video_path: Path, generated_segments, output_path: Path) -> Path:
    if shutil.which("ffmpeg") is None:
        raise EnvironmentError("FFmpeg was not found in PATH. Install FFmpeg and restart your terminal.")
    if not video_path.exists():
        raise FileNotFoundError(video_path)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Read video duration so the final audio track spans the complete video.
    probe = _run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(video_path)
    ])
    video_duration = float(probe.stdout.strip())

    mixed = AudioSegment.silent(duration=int(video_duration * 1000), frame_rate=24000)
    mixed = mixed.set_channels(1).set_frame_rate(24000)

    with tempfile.TemporaryDirectory(prefix="dubbing_") as temp_name:
        temp_dir = Path(temp_name)

        for index, item in enumerate(generated_segments, start=1):
            source_audio = Path(item["audio_path"])
            start = max(0.0, float(item["start"]))
            end = min(video_duration, float(item["end"]))
            target_duration = end - start
            if target_duration <= 0 or not source_audio.exists():
                continue

            actual_duration = _get_duration_seconds(source_audio)
            # Speed factor >1 means speak faster. Clamp extreme changes to
            # avoid unintelligible speech; the final trim/pad keeps timestamps.
            speed = actual_duration / target_duration
            speed = min(max(speed, 0.5), 2.0)
            adjusted = temp_dir / f"adjusted_{index:04d}.wav"

            _run([
                "ffmpeg", "-y", "-i", str(source_audio),
                "-filter:a", f"{_atempo_filter(speed)},apad,atrim=duration={target_duration:.3f}",
                "-ar", "24000", "-ac", "1", str(adjusted)
            ])

            clip = AudioSegment.from_file(adjusted).set_frame_rate(24000).set_channels(1)
            mixed = mixed.overlay(clip, position=int(start * 1000))

        mixed_wav = temp_dir / "english_dub.wav"
        mixed.export(mixed_wav, format="wav")

        # Copy the original video stream without re-encoding its visuals.
        _run([
            "ffmpeg", "-y", "-i", str(video_path), "-i", str(mixed_wav),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-shortest", "-movflags", "+faststart", str(output_path)
        ])

    return output_path
