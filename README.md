# 🎵 YTunes

![YTunes screenshot](image.png)

Terminal YouTube music player with a live waveform visualizer, synced lyrics, and a colorful TUI.

```
╔══════════════════════════════════════════════════════╗
║                  🎵  YTunes  🎵                      ║
╚══════════════ powered by yt-dlp + mpv ═══════════════╝

  1  🔍  Search & play
  q  ✕   Quit
```

## Features

- **Search & stream** any song directly from YouTube
- **Live waveform** — compact single-row bar visualizer
- **Synced lyrics** — one line at a time with a color-sweep reveal animation, locked to mpv's actual playback position via IPC
- **Progress bar** with elapsed / total time
- **Zero config** — no accounts, no API keys

## Requirements

Python 3.11+ and one audio player:

| Player                | Install                   |
| --------------------- | ------------------------- |
| **mpv** (recommended) | `sudo apt install mpv`    |
| **vlc**               | `sudo apt install vlc`    |
| **ffplay**            | `sudo apt install ffmpeg` |

## Installation

### Option 1 — uv tool (recommended)

Installs `ytunes` as a self-contained tool in its own virtualenv, available everywhere:

```bash
git clone https://github.com/yourname/ytunes
cd ytunes
uv tool install .
```

Upgrade later with:

```bash
uv tool upgrade ytunes
```

Uninstall with:

```bash
uv tool uninstall ytunes
```

### Option 2 — pip

```bash
git clone https://github.com/yourname/ytunes
cd ytunes
pip install --user .
```

### Option 3 — run without installing (uv script)

No install needed. Dependencies are resolved automatically from the inline metadata in `main.py`:

```bash
uv run main.py
```

## Usage

Once installed, the `ytunes` command is available from any directory:

```bash
ytunes                                    # interactive menu
ytunes "tame impala - let it happen"      # search and play directly
ytunes "https://youtube.com/watch?v=..."  # play a YouTube URL
```

If running without installing:

```bash
uv run main.py
uv run main.py "tame impala - let it happen"
uv run main.py "https://youtube.com/watch?v=..."
```

### Playback controls

| Key           | Action                    |
| ------------- | ------------------------- |
| `Ctrl+C`      | Stop & quit               |
| `Space` / `p` | Pause / resume (mpv only) |

## Project structure

```
main.py             ← uv inline-script entry point (calls ytunes.cli:main)
pyproject.toml      ← package metadata & ytunes console-script entry point
ytunes/
  __init__.py
  cli.py            ← argument parsing, menus, search — the main CLI logic
  player.py         ← yt-dlp info extraction, audio playback, mpv IPC socket
  ui.py             ← TUI playback loop (Rich Live, progress bar, lyrics)
  waveform.py       ← compact single-row bar waveform renderer
  lyrics.py         ← LRC parser, lyric index tracking, reveal animation
```
