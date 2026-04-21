import re
from rich.text import Text
from .waveform import SPECTRUM


def parse_lrc(lrc: str) -> list[tuple[float, str]]:
    """Parse LRC format → sorted list of (timestamp_seconds, text)."""
    lines = []
    for line in lrc.splitlines():
        m = re.match(r'\[(\d+):(\d+(?:\.\d+)?)\](.*)', line.strip())
        if m:
            mins, secs, txt = m.groups()
            ts = int(mins) * 60 + float(secs)
            txt = re.sub(r'\[.*?\]', '', txt).strip()
            if txt:
                lines.append((ts, txt))
    return sorted(lines)


def current_lyric_idx(lyrics: list, elapsed: float) -> int:
    """Return index of the current lyric line for the given elapsed time.

    Returns -1 when elapsed is before the first lyric's timestamp.
    """
    if not lyrics:
        return -1
    idx = -1
    for i, (ts, _) in enumerate(lyrics):
        if elapsed >= ts:
            idx = i
        else:
            break
    return idx


def render_lyrics_single(
    lyrics: list,
    idx: int,
    width: int,
    anim_t: float,
    reveal_t: float,
) -> Text:
    """One lyric line at a time: left-to-right colour sweep reveal, then slow pulse."""
    text = Text(justify="center")

    if not lyrics or idx < 0:
        text.append("  ✦  ", style="dim bright_magenta")
        return text

    _, line = lyrics[idx]
    line = line[: width - 6]
    age = anim_t - reveal_t
    reveal_dur = 0.35

    text.append("\n  ♪ ", style="bold bright_yellow")

    if age < reveal_dur:
        n = max(len(line) - 1, 1)
        for i, ch in enumerate(line):
            if age >= (i / n) * reveal_dur:
                col = SPECTRUM[int(i / max(len(line), 1) * len(SPECTRUM)) % len(SPECTRUM)]
                text.append(ch, style=f"bold {col}")
            else:
                text.append(ch, style="dim")
    else:
        col = SPECTRUM[int(anim_t * 1.5) % len(SPECTRUM)]
        text.append(line, style=f"bold {col}")

    text.append(" ♪", style="bold bright_yellow")
    text.append("\n")
    return text
