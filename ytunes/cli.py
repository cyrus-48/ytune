"""
YTunes CLI entry point — used both by `uv run main.py` and the installed
`ytunes` command (via the [project.scripts] entry point).
"""

import sys
import argparse

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich import box

from .player import find_player, fetch_track_info
from .ui import play_track, fmt_time

console = Console()


# ════════════════════════════════════════════════════════════════════════════
#  HELPERS
# ════════════════════════════════════════════════════════════════════════════

def _show_splash(player: str) -> None:
    splash = Text(justify="center")
    splash.append("🎵  ", style="bright_yellow")
    splash.append("Y", style="bold #ff00cc")
    splash.append("T", style="bold #aa00ff")
    splash.append("u", style="bold #0099ff")
    splash.append("n", style="bold #00ffaa")
    splash.append("e", style="bold #ffee00")
    splash.append("s", style="bold #ff4400")
    splash.append("  🎵", style="bright_yellow")
    console.print()
    console.print(Panel(splash, border_style="bright_magenta", box=box.DOUBLE, width=56,
                        subtitle=f"[dim]powered by yt-dlp + {player}[/dim]"))
    console.print()


def _play_search(query: str, player: str) -> None:
    with console.status("[dim]  Tuning into YouTube...[/]", spinner="aesthetic"):
        try:
            info = fetch_track_info(query)
        except Exception as exc:
            console.print(f"\n[red]  ✗ Error:[/] {exc}\n")
            return
    if not info:
        console.print("\n[red]  ✗ No results found.[/]\n")
        return
    play_track(info, player, console)


# ════════════════════════════════════════════════════════════════════════════
#  INTERACTIVE MAIN MENU
# ════════════════════════════════════════════════════════════════════════════

def _main_menu(player: str) -> None:
    while True:
        _show_splash(player)
        console.print("  [bright_cyan]1[/]  🔍  Search & play")
        console.print("  [bright_cyan]q[/]  ✕   Quit")
        console.print()

        choice = console.input("[bright_cyan]  Choose:[/] ").strip().lower()

        if choice in ("1", "s", "search"):
            query = console.input("\n[bright_cyan]  ♫  Search:[/] ").strip()
            if query:
                _play_search(query, player)

        elif choice in ("q", "quit", "exit", ""):
            break


# ════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ════════════════════════════════════════════════════════════════════════════

def main() -> None:
    parser = argparse.ArgumentParser(
        prog="ytunes",
        description="🎵 YTunes — Terminal YouTube Music Player",
    )
    parser.add_argument("query", nargs="?", help="Search query or YouTube URL")
    args = parser.parse_args()

    player = find_player()
    if not player:
        console.print("\n[bold red]✗  No audio player found.[/]")
        console.print("   Install [bold cyan]mpv[/] → https://mpv.io/installation/")
        console.print("   (or vlc / ffmpeg)\n")
        sys.exit(1)

    if args.query:
        _show_splash(player)
        _play_search(args.query, player)
        console.print()
        return

    _main_menu(player)
    console.print()
