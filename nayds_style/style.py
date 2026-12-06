"""Nayds house chart style. See __init__.py for the rules."""
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager

# ---------------------------------------------------------------- settings
CREDIT = "Nayds"                 # change once here; appears on every chart
HANDLE = ""                      # e.g. "@yourhandle" - shown after the credit

SURFACE = "#191919"
TEXT = "#efefef"
TEXT_2 = "#9c9c9c"
GRID = "#2e2e2e"

# Story colours, fixed order (validated: dark mode, all pairs, CVD-safe)
C = {
    "blue": "#338ced",
    "orange": "#e76624",
    "aqua": "#00a888",
    "grey": "#5c5c5c",        # context series
    "grey_light": "#8a8a8a",
}
ORDER = ["blue", "orange", "aqua"]

# Output sizes in inches at DPI=150
DPI = 150
SIZES = {
    "carousel": (7.2, 9.0),   # 1080 x 1350, LinkedIn carousel (4:5)
    "x": (10.667, 6.0),       # 1600 x 900, X / Twitter (16:9)
    "square": (7.2, 7.2),     # 1080 x 1080
}

_FONT_DIR = Path(__file__).parent / "fonts"


def _font_family():
    for f in _FONT_DIR.glob("*.otf"):
        font_manager.fontManager.addfont(str(f))
    for f in _FONT_DIR.glob("*.ttf"):
        font_manager.fontManager.addfont(str(f))
    names = {f.name for f in font_manager.fontManager.ttflist}
    return "Inter" if "Inter" in names else "DejaVu Sans"


def apply():
    """Set matplotlib defaults for the series. Call once per script."""
    fam = _font_family()
    mpl.rcParams.update({
        "font.family": fam,
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "text.color": TEXT,
        "axes.labelcolor": TEXT_2,
        "axes.edgecolor": GRID,
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "grid.linestyle": "-",
        "xtick.color": TEXT_2,
        "ytick.color": TEXT_2,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "axes.labelsize": 10,
        "lines.linewidth": 2.2,
        "lines.solid_capstyle": "round",
        "legend.frameon": False,
        "legend.fontsize": 10,
        "axes.prop_cycle": mpl.cycler(color=[C[k] for k in ORDER]),
    })


def figure(fmt="carousel", nrows=1, ncols=1, **kw):
    """New figure with room for header and footer."""
    w, h = SIZES[fmt]
    fig, ax = plt.subplots(nrows, ncols, figsize=(w, h), dpi=DPI, **kw)
    top = 0.73 if fmt == "carousel" else 0.64
    fig.subplots_adjust(left=0.10, right=0.95, top=top, bottom=0.13)
    fig._nayds_fmt = fmt
    return fig, ax


SERIF = "Instrument Serif"        # headline face (OFL, shipped in fonts/)


def header(fig, title, subtitle="", accent="", page=None, kicker=""):
    """Editorial header.
    title   = first line of the finding (serif, off-white)
    accent  = second line, the payoff (serif italic, blue)
    subtitle= one short line on what is plotted (sans, grey)
    page    = (n, total) shows "03 / 11" top right on carousel slides
    """
    fmt = getattr(fig, "_nayds_fmt", "carousel")
    big = fmt == "carousel"
    serif = SERIF if SERIF in {f.name for f in font_manager.fontManager.ttflist} else "DejaVu Serif"
    y0 = 0.955 if big else 0.945
    if kicker:
        fig.text(0.06, y0, kicker.upper(), fontsize=9.5, color=C["blue"],
                 fontweight="bold", va="top")
    if page:
        fig.text(0.95, y0, f"{page[0]:02d} / {page[1]:02d}", fontsize=9.5,
                 color=TEXT_2, ha="right", va="top")
    size = 32 if big else 28
    ty = y0 - (0.035 if big else 0.05)
    fig.text(0.06, ty, title, ha="left", va="top", fontsize=size, color=TEXT,
             family=serif)
    step = 0.048 if big else 0.075
    if accent:
        fig.text(0.06, ty - step, accent, ha="left", va="top", fontsize=size,
                 color=C["blue"], family=serif, style="italic")
    if subtitle:
        sy = ty - step * (2 if accent else 1) - 0.012
        fig.text(0.06, sy, subtitle, ha="left", va="top", fontsize=10.5,
                 color=TEXT_2, linespacing=1.4)


def footer(fig, source):
    """Source line bottom-left, credit bottom-right."""
    import textwrap
    fmt = getattr(fig, "_nayds_fmt", "carousel")
    width = 95 if fmt in ("carousel", "square") else 140
    fig.text(0.06, 0.03, textwrap.fill(source, width), ha="left", va="bottom",
             fontsize=8.5, color=TEXT_2, linespacing=1.4)
    credit = CREDIT + (f"  {HANDLE}" if HANDLE else "")
    fig.text(0.95, 0.03, credit, ha="right", va="bottom", fontsize=10,
             fontweight="bold", color=TEXT)


def label_end(ax, x, y, text, color=TEXT, dx=0.15, **kw):
    """Direct label at the end of a line (text stays in text ink)."""
    ax.annotate(text, (x, y), xytext=(dx * 30, 0), textcoords="offset points",
                va="center", ha="left", fontsize=10, color=color,
                fontweight="semibold", **kw)


def pitch(**kw):
    """mplsoccer pitch in house colours (for player/positional charts)."""
    from mplsoccer import Pitch
    opts = dict(pitch_type="opta", pitch_color=SURFACE, line_color="#4a4a4a",
                linewidth=1.2, goal_type="box")
    opts.update(kw)
    return Pitch(**opts)


def save(fig, path, pdf=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path.with_suffix(".png"), dpi=DPI)
    if pdf:
        fig.savefig(path.with_suffix(".pdf"))
    plt.close(fig)
    return path.with_suffix(".png")
