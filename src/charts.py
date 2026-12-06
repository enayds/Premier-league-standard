"""Draw every chart for the post in both formats.
    python src/charts.py
Carousel slides -> charts/carousel/ (1080x1350) plus one combined PDF
X images        -> charts/x/        (1600x900)
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from nayds_style import style as ns  # noqa: E402

P = ROOT / "data" / "processed"
ns.apply()
C = ns.C
CUR = [None]   # (page, total) of the slide being drawn; None for X images
SRC_FD = "Source: Football-Data.co.uk (2010/11–2025/26), Sky Sports table at 5 Dec 2026"


def short(s):
    return s[2:4] + "/" + s[-2:]


def xticks(ax, labels, every=3):
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels([l if (len(labels) - 1 - i) % every == 0 else ""
                        for i, l in enumerate(labels)])


# ------------------------------------------------------------- chart funcs
def ch_leader(fmt):
    d = pd.read_csv(P / "metrics_leader13.csv")
    hist = d[d.season != "2026/27"]
    avg = hist.pts_after_13.mean()
    fig, ax = ns.figure(fmt)
    cols = [C["blue"] if s == "2026/27" else C["grey"] for s in d.season]
    ax.bar(range(len(d)), d.pts_after_13, color=cols, width=0.7)
    for i, r in d.iterrows():
        ax.text(i, 20.6, r.leader, rotation=90, ha="center", va="bottom", fontsize=9.5,
                color=ns.TEXT, fontweight="semibold")
    ax.axhline(avg, color=ns.TEXT_2, lw=1)
    ax.text(len(d) - 0.4, avg + 0.5, f"16-season average: {avg:.1f}", color=ns.TEXT_2,
            fontsize=9.5, ha="right", bbox=dict(fc=ns.SURFACE, ec="none", pad=1.5))
    for i, r in d.iterrows():
        if r.season in ("2026/27",) or r.pts_after_13 in (d.pts_after_13.max(), d.pts_after_13.min()):
            ax.text(i, r.pts_after_13 + 0.5, f"{r.pts_after_13}", ha="center",
                    fontsize=9.5, color=ns.TEXT, fontweight="semibold")
    ax.set_ylim(20, 40)
    xticks(ax, [short(s) for s in d.season], every=2)
    ns.header(fig, "Arsenal's pace is ordinary,", accent="not alarming.", page=CUR[0],
              kicker="The claim",
              subtitle="Leader's points after 13 games. Arsenal's 30 sits just below the\n"
                       "16-season average; six of the last 16 leaders had fewer.")
    ns.footer(fig, SRC_FD)
    return fig


def ch_europe(fmt):
    d = pd.read_csv(P / "metrics_europe_cl.csv")
    fig, ax = ns.figure(fmt)
    early = d[d.season < "2020/21"].ppg.mean()
    late = d[d.season >= "2020/21"].ppg.mean()
    cols = [C["blue"] if s >= "2020/21" else C["grey"] for s in d.season]
    ax.bar(range(len(d)), d.ppg, color=cols, width=0.62)
    n_early = (d.season < "2020/21").sum()
    ax.hlines(early, -0.4, n_early - 0.6, color=ns.TEXT_2, lw=1.2)
    ax.hlines(late, n_early - 0.4, len(d) - 0.6, color=ns.TEXT, lw=1.2)
    ax.text(-0.3, early + 0.06, f"2011/12–2019/20: {early:.2f}", color=ns.TEXT_2, fontsize=9.5)
    ax.text(len(d) - 0.4, 2.42, f"Since 2020/21: {late:.2f}", color=ns.TEXT,
            fontsize=9.5, fontweight="semibold", ha="right")
    ax.set_ylim(0, 2.6)
    ax.set_ylabel("Points per game")
    xticks(ax, [short(s) for s in d.season], every=2)
    ns.header(fig, "Against Europe's elite,", accent="England is winning more.", page=CUR[0],
              kicker="Test 1 · Europe",
              subtitle="Champions League points per game, English clubs vs clubs from\n"
                       "Spain, Germany, Italy and France.")
    ns.footer(fig, "Source: openfootball Champions League results, 2011/12–2025/26")
    return fig


def ch_europe_mid(fmt):
    d = pd.read_csv(P / "metrics_europe_el_uecl.csv")
    fig, ax = ns.figure(fmt)
    x = np.arange(len(d))
    v = d.ppg_7th_lower.fillna(0)
    cols = [C["blue"] if s >= "2020/21" else C["grey"] for s in d.season]
    ax.bar(x, v, color=cols, width=0.62)
    i18 = d.index[d.season == "2018/19"][0]
    ax.text(i18, 0.06, "none\nentered", ha="center", fontsize=8, color=ns.TEXT_2)
    er = pd.read_csv(P / "eng_el_uecl_results.csv")
    mid = er[er.group == "7th or lower"]
    early = mid[mid.season < "2020/21"].pts.mean()
    late = mid[mid.season >= "2020/21"].pts.mean()
    n_early = (d.season < "2020/21").sum()
    ax.hlines(early, -0.4, n_early - 0.6, color=ns.TEXT_2, lw=1.2)
    ax.hlines(late, n_early - 0.4, len(d) - 0.6, color=ns.TEXT, lw=1.2)
    ax.text(-0.3, early + 0.07, f"2011/12–2019/20: {early:.2f}", color=ns.TEXT_2, fontsize=9.5)
    ax.text(len(d) - 0.4, 3.45, f"Since 2020/21: {late:.2f}", color=ns.TEXT, fontsize=9.5,
            fontweight="semibold", ha="right")
    trophies = {"2022/23": "West Ham\n14th", "2024/25": "Spurs\n17th", "2025/26": "Palace\n15th"}
    for sea, lab in trophies.items():
        i = d.index[d.season == sea][0]
        ax.text(i, v[i] + 0.08, lab, ha="center", va="bottom", fontsize=8.5,
                color=ns.TEXT, fontweight="semibold", linespacing=1.1,
                bbox=dict(fc=ns.SURFACE, ec="none", pad=1.2), zorder=6)
    ax.set_ylim(0, 3.6)
    ax.set_ylabel("Points per game")
    xticks(ax, [short(s) for s in d.season], every=2)
    ns.header(fig, "The depth travels:", accent="mid-table clubs win in Europe.", page=CUR[0],
              kicker="Test 1 · Europe",
              subtitle="Europa + Conference League points per game, English clubs that finished\n"
                       "7th or lower at home. Labels mark trophy winners.")
    ns.footer(fig, "Sources: FBref (Europa League 2011/12–2019/20, 2025/26; Conference League 2025/26), "
                   "openfootball (2020/21–2024/25). Main stages only. Clubs finishing in the top six "
                   f"averaged {er[(er.group == 'Top 6 finish') & (er.season >= '2020/21')].pts.mean():.2f} "
                   "since 2020/21.")
    return fig


def ch_champions(fmt):
    t = pd.read_csv(P / "league_tables.csv")
    d = t[t.pos == 1][["season", "team", "pts"]].reset_index(drop=True)
    fig, ax = ns.figure(fmt)
    cols = [C["blue"] if r.season == "2025/26" else C["grey"] for r in d.itertuples()]
    ax.bar(range(len(d)), d.pts, color=cols, width=0.7)
    for i, r in d.iterrows():
        ax.text(i, 71, r.team, rotation=90, ha="center", va="bottom", fontsize=9.5,
                color=ns.TEXT, fontweight="semibold")
        if r.season == "2025/26" or r.pts in (d.pts.max(), d.pts.min()):
            ax.text(i, r.pts + 0.6, f"{r.pts}", ha="center", fontsize=9.5, color=ns.TEXT,
                    fontweight="semibold")
    avg = d.pts.mean()
    ax.axhline(avg, color=ns.TEXT_2, lw=1)
    ax.text(0.5, avg + 0.5, f"16-season average: {avg:.1f}", color=ns.TEXT_2, fontsize=9.5,
            ha="left", bbox=dict(fc=ns.SURFACE, ec="none", pad=1.5))
    ax.set_ylim(70, 104)
    xticks(ax, [short(s) for s in d.season], every=2)
    ns.header(fig, "A tighter league makes the title", accent="harder, not cheaper.", page=CUR[0],
              kicker="And Arsenal?",
              subtitle="Champions' points by season. Arsenal won 2025/26 in the second-tightest\n"
                       "league of the 16, then reached the Champions League final.")
    ns.footer(fig, "Source: Football-Data.co.uk; openfootball. 'Tightest' = spread of points per game "
                   "among the other 19 clubs. Arsenal lost the 2026 Champions League final to PSG "
                   "on penalties.")
    return fig


def ch_spread(fmt):
    d = pd.read_csv(P / "metrics_spread.csv")
    fig, ax = ns.figure(fmt)
    x = np.arange(len(d))
    ax.plot(x[:-1], d.sd_ppg_14[:-1], color=C["grey_light"], marker="o", ms=5)
    ax.plot(x[-2:], d.sd_ppg_14[-2:], color=C["grey_light"], ls=(0, (2, 2)), lw=1.6)
    ax.scatter(x[-1], d.sd_ppg_14.iloc[-1], s=90, color=C["blue"], zorder=5,
               edgecolor=ns.SURFACE, linewidth=2)
    ax.annotate("2026/27 so far\n(5 Dec)", (x[-1], d.sd_ppg_14.iloc[-1]), xytext=(-8, -34),
                textcoords="offset points", ha="right", fontsize=9.5, color=ns.TEXT,
                fontweight="semibold")
    ax.set_ylim(0.35, 0.72)
    ax.set_ylabel("Spread of points per game (std. dev.)")
    xticks(ax, [short(s) for s in d.season], every=2)
    ns.header(fig, "The tightest table at this stage", accent="since 2010/11.", page=CUR[0],
              kicker="Test 2 · The gap",
              subtitle="Spread of points per game after 14 games (standard deviation).\n"
                       "Lower means the 20 clubs are closer together.")
    ns.footer(fig, SRC_FD)
    return fig


def ch_big6(fmt):
    d = pd.read_csv(P / "metrics_big6.csv")
    fig, ax = ns.figure(fmt)
    x = np.arange(len(d))
    w = 0.7
    win, draw, loss = d.win_pct * 100, d.draw_pct * 100, d.loss_pct * 100
    gap = 0.6
    ax.bar(x, win - gap, width=w, color=C["grey"])
    ax.bar(x, draw - gap, bottom=win, width=w, color=C["blue"])
    ax.bar(x, loss - gap, bottom=win + draw, width=w, color=C["orange"])
    ax.set_ylim(0, 100)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    i = len(d) - 2
    for val, bot, lab in ((win[i], 0, "Won"), (draw[i], win[i], "Drew"),
                          (loss[i], win[i] + draw[i], "Lost")):
        ax.text(i, bot + val / 2, f"{val:.0f}%", ha="center", va="center", fontsize=9,
                color=ns.TEXT, fontweight="semibold")
    j = d.index[d.season == "2016/17"][0]
    ax.text(j, win[j] + draw[j] + loss[j] / 2, f"{loss[j]:.0f}%", ha="center", va="center",
            fontsize=8.5, color=ns.TEXT, fontweight="semibold")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=C["grey"], label="Won"), Patch(color=C["blue"], label="Drew"),
                       Patch(color=C["orange"], label="Lost")], ncol=3, loc="lower left",
              bbox_to_anchor=(0, 1.0), handlelength=1, columnspacing=1.2)
    ax.grid(False)
    fig.subplots_adjust(top=0.69 if fmt == "carousel" else 0.58)
    xticks(ax, [short(s) for s in d.season], every=2)
    ns.header(fig, "The Big 6 now drop points in", accent="almost half their games.", page=CUR[0],
              kicker="Test 2 · The gap",
              subtitle="Results of Arsenal, Chelsea, Liverpool, Man City, Man United and Spurs\n"
                       "against the other 14 clubs, each season.")
    ns.footer(fig, "Source: Football-Data.co.uk. Using each season's actual top four instead, the "
                   "trend is the same but smaller (2025/26 was their weakest since 2015/16).")
    return fig


def ch_middle(fmt):
    d = pd.read_csv(P / "metrics_middle_promoted.csv")
    w, h = ns.SIZES[fmt]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(w, h), dpi=ns.DPI, sharex=True)
    fig._nayds_fmt = fmt
    fig.subplots_adjust(left=0.11, right=0.95, top=0.71 if fmt == "carousel" else 0.62,
                        bottom=0.12, hspace=0.35)
    x = np.arange(len(d))
    a1.plot(x, d.mid_ppg, color=C["blue"], marker="o", ms=4.5)
    a1.set_title("Clubs finishing 7th–17th: points per game", loc="left", fontsize=10.5,
                 color=ns.TEXT, fontweight="semibold")
    a1.set_ylim(1.1, 1.38)
    a2.bar(x, d.promoted_pts, color=[C["orange"] if v < 25 else C["grey"] for v in d.promoted_pts],
           width=0.62)
    a2.set_title("Promoted clubs: average points", loc="left", fontsize=10.5, color=ns.TEXT,
                 fontweight="semibold")
    for i in (13, 14):
        a2.text(i, d.promoted_pts[i] + 1.2, f"{d.promoted_pts[i]:.0f}", ha="center",
                fontsize=9, color=ns.TEXT)
    a2.text(13.5, 30, "all 3 relegated\nboth seasons", ha="center", fontsize=8.5,
            color=ns.TEXT_2)
    a2.set_ylim(0, 50)
    xticks(a2, [short(s) for s in d.season], every=2)
    ns.header(fig, "A stronger middle,", accent="a recovering bottom.", page=CUR[0],
              kicker="Test 2 · The gap",
              subtitle="Mid-table hit a 16-season high in 2024/25. Promoted clubs\n"
                       "collapsed for two seasons, then recovered.")
    ns.footer(fig, "Source: Football-Data.co.uk. Points from results (deductions not applied). "
                   "This season: Hull 9th, Coventry 14th, Ipswich 17th.")
    return fig


def ch_money(fmt):
    d = pd.read_csv(P / "metrics_money.csv")
    w, h = ns.SIZES[fmt]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(w, h), dpi=ns.DPI, sharex=True)
    fig._nayds_fmt = fmt
    fig.subplots_adjust(left=0.11, right=0.95, top=0.71 if fmt == "carousel" else 0.62,
                        bottom=0.12, hspace=0.35)
    x = np.arange(len(d))
    a1.plot(x, d.rest_share * 100, color=C["blue"], marker="o", ms=4.5)
    a1.axhline(50, color=ns.TEXT_2, lw=0.8)
    a1.set_title("Share of league transfer spending by the other 14 (%)", loc="left",
                 fontsize=10.5, color=ns.TEXT, fontweight="semibold")
    a1.set_ylim(25, 70)
    a1.text(0, d.rest_share[0] * 100 - 6, f"{d.rest_share[0]*100:.0f}%", fontsize=9, color=ns.TEXT)
    a1.text(len(d) - 1, d.rest_share.iloc[-1] * 100 + 3, f"{d.rest_share.iloc[-1]*100:.0f}%",
            fontsize=9, color=ns.TEXT, ha="center")
    a2.bar(x, d.rest_20m_signings, color=C["blue"], width=0.62)
    a2.set_title("Signings of €20m or more by clubs outside the Big 6", loc="left",
                 fontsize=10.5, color=ns.TEXT, fontweight="semibold")
    for i in (0, len(d) - 1):
        a2.text(i, d.rest_20m_signings[i] + 1, f"{d.rest_20m_signings[i]:.0f}", ha="center",
                fontsize=9, color=ns.TEXT)
    a2.set_ylim(0, 48)
    xticks(a2, [short(s) for s in d.season], every=2)
    ns.header(fig, "The reason:", accent="the money has spread out.", page=CUR[0],
              kicker="Why",
              subtitle="Transfer fees paid by Premier League clubs, by season.")
    ns.footer(fig, "Source: Transfermarkt via eordo/transfermarkt-data. Fees in euros, "
                   "not adjusted for inflation.")
    return fig


COVER_IMG = ROOT / "assets" / "cover.jpg"   # drop your own photo here (rights cleared)
COVER_NOTE = "Image: AI-generated"           # credit / label shown on the cover; "" for none


def cover_slide(title, accent, body, kicker):
    if not COVER_IMG.exists():
        return text_slide(title, accent, body, kicker)
    import matplotlib.image as mpimg
    from matplotlib.colors import LinearSegmentedColormap
    fig = plt.figure(figsize=ns.SIZES["carousel"], dpi=ns.DPI)
    fig._nayds_fmt = "carousel"
    img = mpimg.imread(COVER_IMG)
    ax = fig.add_axes([0, 0.42, 1, 0.58])
    h, w = img.shape[:2]
    target = ns.SIZES["carousel"][0] / (ns.SIZES["carousel"][1] * 0.58)
    if w / h > target:
        nw = int(h * target); x0 = (w - nw) // 2; img = img[:, x0:x0 + nw]
    else:
        nh = int(w / target); img = img[:nh]
    H, W = img.shape[:2]
    ax.imshow(img, aspect="auto")
    grad = np.linspace(0, 1, 256).reshape(-1, 1)
    cmap = LinearSegmentedColormap.from_list("fade", [(0.098, 0.098, 0.098, 0),
                                                      (0.098, 0.098, 0.098, 1)])
    ax.imshow(grad, aspect="auto", cmap=cmap, extent=(0, W, H, H * 0.55))
    ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
    serif = ns.SERIF
    fig.text(0.06, 0.445, kicker.upper(), fontsize=10, color=C["blue"], fontweight="bold")
    fig.text(0.06, 0.425, title, fontsize=38, va="top", color=ns.TEXT, family=serif)
    fig.text(0.06, 0.37, accent, fontsize=38, va="top", color=C["blue"], family=serif,
             style="italic")
    fig.text(0.06, 0.285, body, fontsize=12.5, va="top", color=ns.TEXT_2, linespacing=1.55)
    fig.text(0.06, 0.075, "Swipe  →", fontsize=12, color=ns.TEXT, fontweight="semibold")
    if CUR[0]:
        fig.text(0.95, 0.955, f"{CUR[0][0]:02d} / {CUR[0][1]:02d}", fontsize=9.5,
                 color=ns.TEXT_2, ha="right", va="top")
    ns.footer(fig, COVER_NOTE)
    return fig


def text_slide(title, accent, body, kicker=""):
    fig = plt.figure(figsize=ns.SIZES["carousel"], dpi=ns.DPI)
    fig._nayds_fmt = "carousel"
    ns.header(fig, title, accent=accent, page=CUR[0], kicker=kicker)
    fig.text(0.06, 0.77, body, fontsize=13, va="top", color=ns.TEXT_2, linespacing=1.6)
    ns.footer(fig, "")
    return fig


COVER = ("Has the Premier League", "got worse?",
         "Brentford held Arsenal and Manchester City\nin the same week. The verdict online was swift:\n"
         "the standard has dropped.\n\nSixteen seasons of data say otherwise.", "Data vs narrative")
OTHER = ("What the data", "can't yet rule out.",
         "Fixture load. The expanded Champions League\nmeans more games for the top clubs.\n\n"
         "Set pieces. Dead-ball goals reward organised,\ndefensive teams.\n\n"
         "One-club slumps. Manchester United and\nTottenham weigh on the Big 6 figures.\n\n"
         "Each is worth its own test.", "Caveats")
VERDICT = ("The standard hasn't dropped.", "The gap has closed.",
           "England's clubs win more against Europe's elite,\nand its mid-table clubs now lift European trophies.\n\n"
           "At home, the table is the tightest at this stage\nsince 2010/11, and the Big 6 drop points in\n"
           "almost half their games against the rest.\n\n"
           "The money explains it: half of all transfer\nspending now comes from outside the Big 6.\n\n"
           "Method, data and code: link in the comments.", "Verdict")

CHARTS = [("02_leader", ch_leader), ("03_europe", ch_europe), ("04_europe_mid", ch_europe_mid),
          ("05_spread", ch_spread), ("06_big6", ch_big6), ("07_middle", ch_middle),
          ("08_money", ch_money), ("09_champions", ch_champions)]

if __name__ == "__main__":
    out_c, out_x = ROOT / "charts" / "carousel", ROOT / "charts" / "x"
    slides = [("01_cover", lambda: cover_slide(*COVER))]
    slides += [(n, (lambda f=f: f("carousel"))) for n, f in CHARTS]
    slides += [("10_other", lambda: text_slide(*OTHER)), ("11_verdict", lambda: text_slide(*VERDICT))]
    with PdfPages(ROOT / "charts" / "linkedin_carousel.pdf") as pdf:
        for k, (name, make) in enumerate(slides, 1):
            CUR[0] = (k, len(slides))
            fig = make()
            fig.savefig(out_c / f"{name}.png", dpi=ns.DPI)
            pdf.savefig(fig)
            plt.close(fig)
    CUR[0] = None
    for name, f in CHARTS:
        ns.save(f("x"), out_x / name)
    print("done")
