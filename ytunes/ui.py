import math
import time
import threading
import subprocess
from typing import Optional

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.live import Live
from rich.align import Align
from rich import box

from .waveform import SPECTRUM, render_compact_wave
from .lyrics import parse_lrc, current_lyric_idx, render_lyrics_single
from .player import start_playback, extract_audio_url, get_mpv_position


def fmt_time(s: float) -> str:
    s = max(0, int(s))
    return f"{s // 60:02d}:{s % 60:02d}"


def render_progress(elapsed: float, duration: float, width: int) -> Text:
    text = Text()
    progress = min(1.0, elapsed / duration) if duration > 0 else 0
    bar_w = max(10, width)
    filled = int(progress * bar_w)

    text.append(fmt_time(elapsed), style="bold bright_cyan")
    text.append("  ")
    for i in range(bar_w):
        if i < filled:
            t = i / bar_w
            if   t < 0.25: c = "#ff00cc"
            elif t < 0.50: c = "#0099ff"
            elif t < 0.75: c = "#00ffaa"
            else:          c = "#ffee00"
            text.append("━", style=c)
        elif i == filled:
            text.append("◉", style="bold bright_white")
        else:
            text.append("─", style="dim")
    text.append("  ")
    text.append(fmt_time(duration), style="dim")
    return text


def render_visualizer_dots(width: int, t: float) -> Text:
    text = Text(justify="center")
    count = min(width, 60)
    chars = ["·", "•", "◦", "○", "◎", "●", "◎", "○", "◦", "•"]
    for i in range(count):
        phase = math.sin(i * 0.4 + t * 3.0)
        c_idx = (int(i / count * len(SPECTRUM)) + int(t * 6)) % len(SPECTRUM)
        ch_idx = int((phase + 1) / 2 * (len(chars) - 1))
        if phase > 0.4:
            text.append(chars[ch_idx], style=SPECTRUM[c_idx])
        else:
            text.append("·", style="dim")
    return text


def play_track(info: dict, player: str, console: Console) -> None:
    """Full TUI playback loop for a yt-dlp info dict."""
    title    = info.get("title", "Unknown Title")
    artist   = info.get("uploader") or info.get("channel") or "Unknown Artist"
    duration = float(info.get("duration") or 0)
    audio_url = extract_audio_url(info)

    if not audio_url:
        console.print("\n[red]  ✗ Could not extract audio stream URL.[/]\n")
        return

    console.print(f"  [bright_magenta]♫[/]  [bold bright_white]{title}[/]")
    console.print(f"     [bright_cyan]{artist}[/]  [dim]({fmt_time(duration)})[/]")
    console.print()

    # Fetch lyrics in background thread
    lyrics: list[tuple[float, str]] = []
    lyrics_lock = threading.Lock()
    lyrics_status = {"done": False}

    def _fetch_lyrics():
        try:
            import syncedlyrics
            lrc = syncedlyrics.search(f"{title} {artist}")
            if lrc:
                parsed = parse_lrc(lrc)
                if parsed:
                    with lyrics_lock:
                        lyrics.extend(parsed)
        except Exception:
            pass
        finally:
            lyrics_status["done"] = True

    threading.Thread(target=_fetch_lyrics, daemon=True).start()

    proc, ipc_path = start_playback(audio_url, player)
    start_time = time.time()

    console.print(f"  [dim]Playing via[/] [green]{player}[/] [dim]— Ctrl+C to stop[/]")

    prev_lyric_idx = -1
    lyric_reveal_t = 0.0

    try:
        with Live(console=console, refresh_per_second=10, screen=True) as live:
            while True:
                if proc.poll() is not None:
                    break

                elapsed = time.time() - start_time
                if ipc_path:
                    mpv_pos = get_mpv_position(ipc_path)
                    if mpv_pos is not None:
                        elapsed = mpv_pos
                anim_t  = elapsed * 1.3

                w       = console.width or 80
                inner_w = max(20, w - 6)
                bar_w   = max(10, inner_w - 16)

                with lyrics_lock:
                    cur_lyrics = list(lyrics)
                lyric_idx = current_lyric_idx(cur_lyrics, elapsed)

                if lyric_idx != prev_lyric_idx:
                    prev_lyric_idx = lyric_idx
                    lyric_reveal_t = anim_t

                content = Text()

                # Title & artist
                content.append("\n  ")
                content.append("♫  ", style="bold bright_yellow")
                content.append(title[:inner_w - 6], style="bold bright_white")
                content.append("\n     ")
                content.append(artist[:inner_w - 6], style="italic bright_cyan")
                content.append("\n\n  ")

                # Progress bar
                content.append_text(render_progress(elapsed, duration, bar_w))
                content.append("\n\n")

                # Compact waveform
                content.append_text(render_compact_wave(inner_w, anim_t))
                content.append("\n")

                # Dot visualizer
                content.append("  ")
                content.append_text(render_visualizer_dots(inner_w, anim_t))
                content.append("\n\n")

                # Lyrics
                if not lyrics_status["done"]:
                    pl = Text(justify="center")
                    pl.append("  ◌  Fetching lyrics...", style="dim italic")
                    content.append_text(pl)
                else:
                    content.append_text(
                        render_lyrics_single(cur_lyrics, lyric_idx, inner_w, anim_t, lyric_reveal_t)
                    )

                content.append("\n")

                # Controls hint
                hint = Text(justify="center")
                hint.append("Ctrl+C", style="bold bright_magenta")
                hint.append(" to stop", style="dim")
                content.append_text(hint)
                content.append("\n")

                panel = Panel(
                    content,
                    title="[bold bright_magenta]🎵 YTunes[/bold bright_magenta]",
                    subtitle=f"[dim]{player}  ·  {fmt_time(elapsed)} / {fmt_time(duration)}[/dim]",
                    border_style="bright_magenta",
                    box=box.ROUNDED,
                    padding=(0, 1),
                )
                live.update(Align.center(panel))
                time.sleep(1 / 10)

    except KeyboardInterrupt:
        pass
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                proc.kill()
        if ipc_path:
            import os as _os
            try:
                _os.unlink(ipc_path)
            except OSError:
                pass
