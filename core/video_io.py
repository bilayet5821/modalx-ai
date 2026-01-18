from pathlib import Path
import subprocess


def ensure_dirs():
    Path("outputs/temp").mkdir(parents=True, exist_ok=True)


def _abs(p: str) -> str:
    # Absolute path with forward slashes (ffmpeg-friendly on Windows)
    return str(Path(p).resolve()).replace("\\", "/")


def download_youtube(url: str, out_mp4: str) -> str:
    """
    Reliable YouTube download (no API).
    Prefers mp4 + m4a to avoid HLS 403 issues.
    """
    ensure_dirs()
    out_mp4 = _abs(out_mp4)

    cmd = [
        "yt-dlp",
        "--no-check-certificate",
        "--force-ipv4",
        "--retries", "10",
        "--fragment-retries", "10",
        "--retry-sleep", "1",
        "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/best",
        "--merge-output-format", "mp4",
        "-o", out_mp4,
        url
    ]
    subprocess.run(cmd, check=True)
    return out_mp4


def trim_first_seconds(video_path: str, out_path: str, seconds: int = 300) -> str:
    ensure_dirs()
    video_path = _abs(video_path)
    out_path = _abs(out_path)

    cmd = [
        "ffmpeg", "-y", "-i", video_path,
        "-t", str(seconds),
        "-c:v", "libx264", "-preset", "veryfast",
        "-c:a", "aac",
        out_path
    ]
    subprocess.run(cmd, check=True)
    return out_path


def extract_audio_wav(video_path: str, out_wav: str) -> str:
    """
    Extracts audio as mono 16k WAV + basic noise reduction filters.
    This improves Whisper transcript quality a LOT.
    """
    ensure_dirs()
    video_path = _abs(video_path)
    out_wav = _abs(out_wav)

    cmd = [
        "ffmpeg", "-y", "-i", video_path,
        "-vn",
        "-ac", "1", "-ar", "16000",
        # Filters: remove rumble, cut hiss, denoise
        "-af", "highpass=f=80,lowpass=f=8000,afftdn",
        out_wav
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        msg = result.stderr.lower()
        if "does not contain any stream" in msg or "audio" in msg:
            raise RuntimeError("No audio stream found in the video. Please use a video with speech/audio.")
        raise RuntimeError(result.stderr)

    return out_wav
