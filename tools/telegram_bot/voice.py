"""Audio helper for the Telegram bot.
  python voice.py folder                        prints the folder for audio files
  python voice.py hear <voice message file>     prints the words that were spoken
  python voice.py save <file holding the link>  downloads ElevenLabs audio, prints the mp3 path
"""
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path.home() / "TelegramBotAudio"  # outside the repository
FFMPEG = shutil.which("ffmpeg") or "C:/ffmpeg/bin/ffmpeg.exe"
HOST = "elevenlabsusercontent.com"


def hear(path):
    import numpy as np
    from faster_whisper import WhisperModel
    # ffmpeg reads the file, so a mismatched PyAV version cannot break this.
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", str(Path(path).resolve()), "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    sound = np.frombuffer(raw, dtype=np.float32)
    model = WhisperModel("Systran/faster-whisper-small",
                         device="cpu", compute_type="int8")  # downloaded once, on first use
    parts, info = model.transcribe(sound, vad_filter=True)
    text = " ".join(p.text.strip() for p in parts)
    print(f"[{info.language}] {text or '(no speech heard)'}")


def save(link_file):
    url = Path(link_file).read_text(encoding="utf-8").strip()
    u = urllib.parse.urlparse(url)
    if u.scheme != "https" or u.hostname != HOST:
        sys.exit("Refused: not an ElevenLabs audio link")
    OUT.mkdir(exist_ok=True)
    target = OUT / f"reply-{time.strftime('%Y%m%d-%H%M%S')}.mp3"
    with urllib.request.urlopen(url, timeout=60) as r:
        target.write_bytes(r.read())
    print(target)


def folder():
    OUT.mkdir(exist_ok=True)
    print(OUT)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    if args == ["folder"]:
        folder()
    elif len(args) == 2 and args[0] in ("hear", "save"):
        {"hear": hear, "save": save}[args[0]](args[1])
    else:
        sys.exit(__doc__)
