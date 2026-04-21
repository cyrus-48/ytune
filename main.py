#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "yt-dlp>=2024.1.0",
#   "rich>=13.0.0",
#   "syncedlyrics>=0.4.0",
# ]
# ///




"""
╔══════════════════════════════════════════════════════╗
║   🎵  YTunes — Terminal YouTube Music Player          ║
╚══════════════════════════════════════════════════════╝

Usage:
  uv run main.py "artist - song name"
  uv run main.py "https://youtube.com/watch?v=..."
  uv run main.py                 ← interactive menu

Requirements (one of these must be installed):
  • mpv      https://mpv.io/installation/
  • vlc      https://videolan.org
  • ffplay   (part of ffmpeg)
"""

from ytunes.cli import main

if __name__ == "__main__":
    main()


