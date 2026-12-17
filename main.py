from __future__ import annotations

import argparse
import sys
from pathlib import Path

from downloader import download_video
from transcriber import transcribe_and_translate
from voice_generator import generate_dubbed_segments
from video_editor import create_dubbed_video


def parse_args():
    parser = argparse.ArgumentParser(
        description="Download a permitted YouTube video and create an English-dubbed MP4."
    )
    parser.add_argument("url", nargs="?", help="YouTube video URL")
    parser.add_argument("--model", default="base",
                        choices=["tiny", "base", "small", "medium", "large"],
                        help="Whisper model size (default: base)")
    parser.add_argument("--voice", default="en-US-AriaNeural",
                        help="Edge TTS English voice (default: en-US-AriaNeural)")
    parser.add_argument("--output", default="output/dubbed_video.mp4",
                        help="Output MP4 path")
    parser.add_argument("--keep-files", action="store_true",
                        help="Keep downloaded/intermediate files")
    return parser.parse_args()


def main():
    args = parse_args()
    url = args.url or input("Paste YouTube URL: ").strip()

    try:
        print("\n[1/4] Downloading video...")
        video_path = download_video(url, Path("downloads"))

        print("\n[2/4] Transcribing and translating speech to English...")
        segments, detected_language = transcribe_and_translate(video_path, args.model)

        if not segments:
            raise RuntimeError(
                "No speech segments were detected. Try another video with clear speech."
            )

        print(f"Detected source language: {detected_language or 'unknown'}")
        print(f"Translated {len(segments)} speech segments.")

        print("\n[3/4] Generating English speech...")
        generated = generate_dubbed_segments(
            segments=segments,
            output_dir=Path("downloads") / "tts_segments",
            voice=args.voice,
        )

        print("\n[4/4] Mixing dubbed audio and creating final video...")
        output_path = create_dubbed_video(
            video_path=video_path,
            generated_segments=generated,
            output_path=Path(args.output),
        )

        print("\nSUCCESS!")
        print(f"Dubbed video saved to: {output_path.resolve()}")
        print("Note: This starter version uses one English voice for all speakers.")

    except KeyboardInterrupt:
        print("\nProcess cancelled by user.")
        sys.exit(130)
    except Exception as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        print("\nTroubleshooting:")
        print("- Confirm Python 3.10 or 3.11 is installed.")
        print("- Confirm FFmpeg is installed and available in PATH.")
        print("- Check your internet connection and that the video is accessible.")
        print("- Try --model tiny for a faster, lower-memory test.")
        sys.exit(1)


if __name__ == "__main__":
    main()
