"""
Nayds house chart style
=======================

One file that sets the look of every chart in the series, so any post can be
recognised as ours and rebuilt exactly.

    from nayds_style import style as ns
    ns.apply()                                   # once per script
    fig, ax = ns.figure("carousel")              # or "x", "square"
    ax.plot(x, y, color=ns.C["blue"])
    ns.header(fig, "The finding, as a sentence", "What is plotted, units, seasons")
    ns.footer(fig, "Source: Football-Data.co.uk")
    ns.save(fig, "charts/carousel/01_hook")      # writes .png (and .pdf)

Rules baked in here (change them here, never in a single chart):
  * Library: matplotlib for all charts; mplsoccer for anything on a pitch
    (use ns.pitch()). No seaborn: it adds nothing we need and changes defaults.
  * Surface: near-black. Text: off-white and grey. Grid: hairline, solid.
  * Colours: three story colours, in this fixed order, checked for
    colour-blind separation on the dark surface:
        blue   = the subject of the chart / "our" series
        orange = the comparison series
        aqua   = a third series, only if the chart truly needs one
    grey is for context (everything that is not the story).
    Never add a fourth hue - fold extra series into grey or split the chart.
  * Fonts: Inter. If Inter is not installed, falls back to DejaVu Sans.
  * Every chart: a title that states the finding, a subtitle saying what is
    plotted, a source line, and the credit.
"""
from . import style  # noqa: F401
