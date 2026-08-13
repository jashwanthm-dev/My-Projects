"""
YouTube Downloader with Trim Option
------------------------------------
Requirements:
    pip install yt-dlp
    ffmpeg must be installed and available on PATH
        - Windows: https://ffmpeg.org/download.html (add to PATH)
        - Mac: brew install ffmpeg
        - Linux: sudo apt install ffmpeg

Usage:
    python yt_download_trim.py
"""

import os
import subprocess
import sys

try:
    import yt_dlp
except ImportError:
    print("yt-dlp not found. Install it with: pip install yt-dlp")
    sys.exit(1)

# --- Hardcoded ffmpeg location (Windows fix) ---
# If ffmpeg isn't on PATH, point directly to the exe installed by winget.
FFMPEG_DIR = r"C:\Users\User\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0-full_build\bin"
FFMPEG_EXE = os.path.join(FFMPEG_DIR, "ffmpeg.exe")

if os.path.exists(FFMPEG_EXE):
    # Add ffmpeg's folder to PATH for this process, and tell yt-dlp where it is
    os.environ["PATH"] = FFMPEG_DIR + os.pathsep + os.environ.get("PATH", "")
else:
    FFMPEG_EXE = "ffmpeg"  # fall back to relying on PATH


def check_ffmpeg():
    try:
        subprocess.run(
            [FFMPEG_EXE, "-version"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def download_video(url, output_dir="downloads"):
    os.makedirs(output_dir, exist_ok=True)

    ydl_opts = {
        # best video + best audio, merged, highest resolution available
        "format": "bestvideo+bestaudio/best",
        "merge_output_format": "mp4",
        "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
        "noplaylist": True,
        "ffmpeg_location": FFMPEG_DIR if os.path.exists(FFMPEG_EXE) else None,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filepath = ydl.prepare_filename(info)
        # after merge, extension becomes mp4
        base, _ = os.path.splitext(filepath)
        final_path = base + ".mp4"
        if not os.path.exists(final_path):
            final_path = filepath  # fallback if already correct
        return final_path, info.get("title", "video")


def trim_video(input_path, start_time, end_time, output_path):
    """
    start_time / end_time format: HH:MM:SS or SS (seconds)
    Uses stream copy for speed (no re-encoding) when possible.
    """
    cmd = [
        FFMPEG_EXE,
        "-y",
        "-i", input_path,
        "-ss", start_time,
        "-to", end_time,
        "-c", "copy",
        output_path,
    ]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    if result.returncode != 0:
        print("Stream copy trim failed, retrying with re-encode (slower but more accurate)...")
        cmd = [
            FFMPEG_EXE,
            "-y",
            "-i", input_path,
            "-ss", start_time,
            "-to", end_time,
            "-c:v", "libx264",
            "-c:a", "aac",
            output_path,
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    return result.returncode == 0


def main():
    print("=== YouTube Downloader with Trim Option ===\n")

    if not check_ffmpeg():
        print("ERROR: ffmpeg not found. Please install it and ensure it's on your PATH.")
        sys.exit(1)

    url = input("Enter YouTube video URL: ").strip()
    if not url:
        print("No URL provided. Exiting.")
        sys.exit(1)

    print("\nDownloading highest available resolution... this may take a while.")
    try:
        filepath, title = download_video(url)
    except Exception as e:
        print(f"Download failed: {e}")
        sys.exit(1)

    print(f"\nDownloaded: {filepath}")

    trim_choice = input("\nDo you want to trim the video? (y/n): ").strip().lower()
    if trim_choice == "y":
        start_time = input("Enter start time (HH:MM:SS or seconds, e.g. 00:00:10): ").strip()
        end_time = input("Enter end time (HH:MM:SS or seconds, e.g. 00:01:30): ").strip()

        base, ext = os.path.splitext(filepath)
        trimmed_path = f"{base}_trimmed{ext}"

        print("\nTrimming video...")
        success = trim_video(filepath, start_time, end_time, trimmed_path)

        if success:
            print(f"Trimmed video saved to: {trimmed_path}")
        else:
            print("Trimming failed. Check your ffmpeg installation and time format.")
    else:
        print("Skipping trim. Full video is ready at the path above.")

    print("\nDone.")


if __name__ == "__main__":
    main()