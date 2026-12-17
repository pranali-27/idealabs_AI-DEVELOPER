# Automated Video Dubbing System

A Python command-line project that downloads a YouTube video, translates its speech into English with Whisper, generates English speech with Edge TTS, and replaces the original audio while preserving the original video stream.

> Use this project only for videos you own or are authorized to download and process. Follow YouTube's Terms of Service, copyright rules, and the terms of any third-party service used.

## 1. Features

- Accepts a YouTube URL as a command-line argument or interactive prompt.
- Downloads one video using `yt-dlp`.
- Uses OpenAI Whisper's multilingual speech recognition and `task="translate"` to produce English text with segment timestamps.
- Generates natural-sounding English speech for each translated segment using Edge TTS.
- Places each English line at the corresponding original timestamp.
- Uses FFmpeg `atempo` to adjust segment duration where possible.
- Muxes the new audio with the original video without re-encoding the video stream.
- Prints progress and helpful error messages.

## 2. Architecture

```text
YouTube URL
    |
    v
main.py
    |
    +--> downloader.py       yt-dlp downloads the video
    |
    +--> transcriber.py      Whisper translates speech to English + timestamps
    |
    +--> voice_generator.py  Edge TTS creates one audio clip per segment
    |
    +--> video_editor.py     FFmpeg adjusts timing, mixes audio, and exports MP4
    |
    v
output/dubbed_video.mp4
```

### Design decisions

1. **Timestamp-based segments:** Whisper returns start/end times. Each translated sentence is synthesized separately and positioned at its original start time.
2. **Separate modules:** Downloading, transcription, TTS, and editing are separate files. This makes each stage easier to test and replace.
3. **CPU-friendly default:** Whisper uses `fp16=False`, which is suitable for a CPU-based Windows setup. The `base` model is a practical starting point.
4. **Preserve video quality:** FFmpeg uses `-c:v copy`, so the original video stream is not re-encoded.
5. **Timing compromise:** Each TTS clip is fitted to its original segment duration. Very large speed changes are clamped to keep speech understandable; the final audio is padded or trimmed to the segment window.

## 3. Requirements

- Windows 10 or Windows 11, 64-bit.
- Python 3.10 or 3.11 recommended.
- FFmpeg and FFprobe installed and available in `PATH`.
- Internet connection for downloading the video, Whisper model (first run), and Edge TTS.
- Enough disk space for the source video, temporary audio, and final MP4.
- A CPU can run the `tiny` or `base` Whisper model. Larger models need more time and memory.

## 4. Install on Windows

### Step 1: Install Python

Install Python 3.10 or 3.11 from https://www.python.org/downloads/windows/

During installation, enable **Add Python to PATH**.

Verify:

```powershell
py --version
```

### Step 2: Install FFmpeg

Install FFmpeg for Windows from https://ffmpeg.org/download.html (choose a trusted Windows build), extract it, and add its `bin` folder to the Windows PATH.

Open a **new** PowerShell window and verify:

```powershell
ffmpeg -version
ffprobe -version
```

Both commands must work.

### Step 3: Open the project folder

Extract the ZIP, then open PowerShell in the `idealabs_video_dubbing` folder.

### Step 4: Create a virtual environment

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation for this session, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Step 5: Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Whisper also requires PyTorch. If installation reports a PyTorch issue, follow the current Windows instructions at https://pytorch.org/get-started/locally/ and then run `pip install -r requirements.txt` again.

## 5. Run the project

### Interactive mode

```powershell
python main.py
```

Paste a YouTube URL when prompted.

### Pass URL directly

```powershell
python main.py "https://www.youtube.com/watch?v=YOUR_VIDEO_ID"
```

### Faster first test with the tiny model

```powershell
python main.py "https://www.youtube.com/watch?v=YOUR_VIDEO_ID" --model tiny
```

### Choose a different English voice

```powershell
python main.py "https://www.youtube.com/watch?v=YOUR_VIDEO_ID" --voice en-US-GuyNeural
```

### Choose output path

```powershell
python main.py "https://www.youtube.com/watch?v=YOUR_VIDEO_ID" --output "output/my_english_dub.mp4"
```

Available options:

```text
--model   tiny | base | small | medium | large
--voice   Edge TTS voice name (default: en-US-AriaNeural)
--output  Output MP4 path
```

## 6. Output and intermediate files

```text
downloads/
    VIDEO_ID.mp4
    tts_segments/
        segment_0001.mp3
        segment_0002.mp3
        ...
output/
    dubbed_video.mp4
```

The final file is `output/dubbed_video.mp4`.

## 7. Run tests

From the project root with the virtual environment activated:

```powershell
python -m unittest discover -s tests -v
```

The tests cover URL validation and FFmpeg audio-speed filter construction. They do not download a real video or call AI services.

## 8. Known limitations and future improvements

- **One voice:** The core version uses one English voice for all speakers. Speaker diarization and different voices can be added as a stretch goal.
- **Translation quality:** Whisper's translate task is useful for many languages, but a human review may be needed for names, technical terms, idioms, and Indian-language nuance.
- **Lip sync:** This version aligns each spoken segment to its source time but does not generate phoneme-level lip synchronization.
- **Timing:** If translated English is much longer than the source line, the voice may be sped up or trimmed to fit. A production system could use translation-aware rewriting and smarter duration allocation.
- **Background audio:** The original audio is replaced. Music and sound effects from the original are not retained in this core implementation.
- **Network services:** Edge TTS requires internet access and is a third-party service. Its availability and terms can change.
- **YouTube access:** Some videos may be unavailable due to privacy, age, region, login, or platform restrictions. Do not attempt to bypass access controls.

## 9. Troubleshooting

| Problem | What to do |
|---|---|
| `ffmpeg not found` | Add FFmpeg's `bin` folder to PATH and reopen PowerShell. |
| Whisper model download fails | Check internet access and rerun the command. |
| Out of memory / very slow | Use `--model tiny` or `--model base`. |
| `No speech segments` | Try a video with clearer speech and audible dialogue. |
| yt-dlp extraction fails | Update it with `pip install -U yt-dlp`; confirm the video is accessible and you have permission to process it. |
| Edge TTS fails | Check internet access and try again later. |
| Output has no video | Confirm the downloaded source contains a video stream and FFmpeg/FFprobe work. |

## 10. Suggested walkthrough video

In a 3–5 minute walkthrough:

1. Explain the problem and show the input YouTube URL.
2. Explain the four modules and their responsibilities.
3. Run the script and show terminal progress.
4. Play a short part of the original and dubbed output.
5. Explain timestamp alignment, `atempo`, and why the video stream is copied.
6. Mention current limitations and possible multi-speaker improvements.

## 11. Submission checklist

- [ ] Run the project successfully on Windows.
- [ ] Test with a short video you own or are authorized to process.
- [ ] Listen to the output and check translation, voice quality, and timing.
- [ ] Include source code and this README.
- [ ] Upload original and dubbed sample videos to Google Drive with appropriate sharing permissions.
- [ ] Record a walkthrough explaining the architecture and decisions.
- [ ] Email the source/project link, video links, and walkthrough link to careers@idealabsdigital.com.

---

Built as a modular Python command-line assignment starter for the IdeaLabs Digital Automated Video Dubbing System.
