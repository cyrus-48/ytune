import os
import json
import shutil
import socket
import subprocess
from typing import Optional


def find_player() -> Optional[str]:
    for p in ("mpv", "vlc", "ffplay", "mplayer"):
        if shutil.which(p):
            return p
    return None


def start_playback(url: str, player: str) -> tuple[subprocess.Popen, Optional[str]]:
    """Start audio playback. Returns (process, ipc_socket_path_or_None).

    When player is mpv the IPC socket path is returned so the caller can
    query the exact playback position for tight lyrics sync.
    """
    ipc_path: Optional[str] = None
    if player == "mpv":
        ipc_path = f"/tmp/ytunes-{os.getpid()}.sock"
        cmd = ["mpv", "--no-video", "--really-quiet",
               f"--input-ipc-server={ipc_path}", url]
    elif player == "vlc":
        cmd = ["vlc", "--intf", "dummy", "--no-video", "--play-and-exit", url]
    elif player == "ffplay":
        cmd = ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", url]
    else:
        cmd = [player, url]
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return proc, ipc_path


def get_mpv_position(sock_path: str) -> Optional[float]:
    """Query mpv's IPC socket for the current playback position in seconds.

    Returns None if the socket is not yet ready or an error occurs.
    """
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
            s.settimeout(0.05)
            s.connect(sock_path)
            s.sendall(b'{"command": ["get_property", "time-pos"]}\n')
            data = b""
            try:
                while True:
                    chunk = s.recv(4096)
                    if not chunk:
                        break
                    data += chunk
                    if b"\n" in data:
                        break
            except socket.timeout:
                pass
            for line in data.decode(errors="ignore").splitlines():
                try:
                    resp = json.loads(line)
                    if resp.get("error") == "success" and resp.get("data") is not None:
                        return float(resp["data"])
                except (json.JSONDecodeError, TypeError, ValueError):
                    pass
    except OSError:
        pass
    return None


def extract_audio_url(info: dict) -> Optional[str]:
    """Return the best audio-only stream URL from a yt-dlp info dict."""
    best_abr = -1
    best_url = None
    for fmt in info.get("formats", []):
        if fmt.get("acodec") != "none" and fmt.get("vcodec") in ("none", None):
            abr = fmt.get("abr") or fmt.get("tbr") or 0
            if abr > best_abr:
                best_abr = abr
                best_url = fmt.get("url")
    return best_url or info.get("url") or info.get("webpage_url")


def fetch_track_info(query: str) -> Optional[dict]:
    """
    Resolve a search query or YouTube URL to a yt-dlp info dict.
    query can be a YouTube URL or a plain search string.
    """
    import yt_dlp

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "format": "bestaudio/best",
        "default_search": "ytsearch1",
    }
    is_url = query.startswith("http://") or query.startswith("https://")
    search_term = query if is_url else f"ytsearch1:{query}"

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(search_term, download=False)
        if info and "entries" in info:
            info = info["entries"][0]
    return info
