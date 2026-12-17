from pathlib import Path
from urllib.parse import urlparse
import yt_dlp


def validate_youtube_url(url: str) -> None:
    """Basic allow-list validation; yt-dlp performs the actual extraction."""
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    allowed = {"youtube.com", "www.youtube.com", "m.youtube.com",
               "youtu.be", "www.youtu.be"}
    if parsed.scheme not in {"http", "https"} or host not in allowed:
        raise ValueError("Please provide a valid YouTube URL (youtube.com or youtu.be).")


def download_video(url: str, download_dir: Path) -> Path:
    validate_youtube_url(url)
    download_dir.mkdir(parents=True, exist_ok=True)
    output_template = str(download_dir / "%(id)s.%(ext)s")
    options = {
        "format": "bv*+ba/b",
        "outtmpl": output_template,
        "merge_output_format": "mp4",
        "noplaylist": True,
        "quiet": False,
        "no_warnings": False,
        "progress": True,
        "retries": 3,
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)
        video_id = info.get("id")
        if not video_id:
            raise RuntimeError("yt-dlp did not return a video ID.")
        # yt-dlp may leave the original extension in the info dictionary.
        candidates = list(download_dir.glob(f"{video_id}.*"))
        candidates = [p for p in candidates if p.suffix.lower() in
                      {".mp4", ".mkv", ".webm", ".mov"}]
        if not candidates:
            raise FileNotFoundError("Downloaded video file was not found.")
        # Prefer MP4 when the merger created one.
        candidates.sort(key=lambda p: (p.suffix.lower() != ".mp4", p.stat().st_mtime))
        return candidates[0]
