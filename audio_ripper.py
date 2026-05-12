import shutil
import sys
import yt_dlp
from pathlib import Path

DOWNLOAD_DIR = Path.home() / "Downloads"
COOKIES_FILE = Path(__file__).parent / "cookies.txt"


def check_ffmpeg():
    if shutil.which("ffmpeg") is None:
        print("Error: ffmpeg not found. Install it with:")
        print("  sudo apt install ffmpeg")
        sys.exit(1)


def main():
    check_ffmpeg()

    url = input("Paste YouTube URL: ").strip()
    if not url:
        print("No URL provided.")
        return

    cookie_opt = {"cookiefile": str(COOKIES_FILE)} if COOKIES_FILE.exists() else {}

    with yt_dlp.YoutubeDL({"quiet": True, **cookie_opt}) as ydl:
        info = ydl.extract_info(url, download=False)

    is_playlist = "entries" in info

    if is_playlist:
        playlist_title = info.get("title", "Playlist")
        parent_dir = DOWNLOAD_DIR / playlist_title
        parent_dir.mkdir(parents=True, exist_ok=True)
        outtmpl = {"default": str(parent_dir / "%(playlist_index)02d - %(title)s.%(ext)s")}
    else:
        parent_dir = DOWNLOAD_DIR
        parent_dir.mkdir(parents=True, exist_ok=True)
        outtmpl = {"default": str(parent_dir / "%(title)s.%(ext)s")}

    ydl_opts = {
        "format": "bestaudio[ext=m4a]/bestaudio/best",
        "outtmpl": outtmpl,
        "ignoreerrors": True,
        "quiet": False,
        **cookie_opt,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        print(f"\nAudio saved to: {parent_dir}")
    except Exception as e:
        print(f"\nError: {e}")


if __name__ == "__main__":
    main()
