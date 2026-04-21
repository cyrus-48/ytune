import math
from rich.text import Text

# Rainbow gradient: magenta → purple → blue → cyan → green → yellow → red
SPECTRUM = [
    "#ff00cc", "#dd00ff", "#aa00ff", "#7700ff",
    "#3300ff", "#0055ff", "#0099ff", "#00ccff",
    "#00ffee", "#00ffaa", "#00ff66", "#00ff22",
    "#66ff00", "#aaff00", "#ffee00", "#ffcc00",
    "#ff8800", "#ff4400", "#ff0000", "#ff0066",
]

PARTIAL = " ▁▂▃▄▅▆▇█"


def wave_sample(x: int, width: int, t: float) -> float:
    """Sine wave with hourglass envelope — small at center, full at edges."""
    nx = x / max(width - 1, 1)
    envelope = abs(2.0 * nx - 1.0) ** 0.6
    v = (
        0.50 * math.sin(nx * 14 + t * 2.5) +
        0.30 * math.sin(nx * 8  + t * 1.5 + 1.1) +
        0.20 * math.sin(nx * 26 + t * 3.5 + 2.3)
    )
    v = (v + 1) / 2
    return 0.5 + (v - 0.5) * envelope


def waveform_color(x: int, width: int, t: float) -> str:
    """Sliding rainbow that flows left-to-right over time."""
    shift = int(t * 4) % len(SPECTRUM)
    idx = (int(x / max(width - 1, 1) * (len(SPECTRUM) - 1)) + shift) % len(SPECTRUM)
    return SPECTRUM[idx]


def render_compact_wave(width: int, t: float) -> Text:
    """Compact single-row bar waveform, centred, max 48 columns wide."""
    cols = min(width, 48)
    text = Text(justify="center")
    padding = " " * ((width - cols) // 2)
    text.append(padding)
    for x in range(cols):
        h = wave_sample(x, cols, t)
        col = waveform_color(x, cols, t)
        ch = PARTIAL[max(1, min(int(h * 8), 8))]
        text.append(ch, style=col)
    return text
