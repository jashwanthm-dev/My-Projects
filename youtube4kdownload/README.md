# YouTube Downloader with Trim Option

Downloads a YouTube video at the highest available resolution, and optionally
lets you trim it to a specific start/end time using ffmpeg.

## Requirements

- Python 3.8+
- ffmpeg (installed and accessible — either on PATH or hardcoded in the script)

## Setup

1. **Create and activate a virtual environment** (optional but recommended)

   ```
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # Mac/Linux
   ```

2. **Install Python dependencies**

   ```
   pip install -r requirements.txt
   ```

3. **Install ffmpeg**

   - **Windows (recommended):**
     ```
     winget install ffmpeg
     ```
     After installing, **fully close and reopen your terminal / VS Code** so
     the updated PATH takes effect.

     If `ffmpeg -version` still isn't recognized after restarting, find the
     installed exe with:
     ```
     Get-ChildItem -Path "$env:LOCALAPPDATA\Microsoft\WinGet\Packages" -Recurse -Filter "ffmpeg.exe"
     ```
     and paste that path into the `FFMPEG_DIR` variable near the top of
     `yt.py`. The script already has a fallback for this — it will use the
     hardcoded path if ffmpeg isn't found on PATH.

   - **Mac:**
     ```
     brew install ffmpeg
     ```

   - **Linux:**
     ```
     sudo apt install ffmpeg
     ```

4. **Verify ffmpeg is working**

   ```
   ffmpeg -version
   ```

   You should see version info, not an error.

## Usage

Run the script:

```
python yt.py
```

You'll be prompted to:

1. Paste the YouTube video URL.
2. Wait while it downloads the best available video + audio (merged into
   `.mp4`) into a `downloads/` folder.
3. Choose whether to trim the video:
   - If yes, enter a start time and end time (format: `HH:MM:SS` or seconds,
     e.g. `00:00:10` to `00:01:30`).
   - A trimmed copy is saved alongside the original, with `_trimmed` added
     to the filename.

## Notes

- The script tries a fast trim first (stream copy, no re-encoding). If that
  fails or produces an inaccurate cut, it automatically retries with a
  re-encode (slower, but frame-accurate).
- Only download videos you have the right to download — your own content,
  public domain material, or content where the creator explicitly permits
  downloading. Downloading copyrighted videos without permission may violate
  YouTube's Terms of Service and copyright law.

## Troubleshooting

| Problem | Fix |
|---|---|
| `yt-dlp not found` | Run `pip install -r requirements.txt` |
| `ERROR: ffmpeg not found` | Install ffmpeg (see Setup step 3) and restart your terminal |
| ffmpeg installed but still not found | Hardcode the path in `FFMPEG_DIR` at the top of `yt.py` |
| Trim looks slightly off at start | This can happen with stream-copy trimming; the script auto-retries with re-encoding for accuracy |
