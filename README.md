# Has the Premier League got worse?

**No. The standard hasn't dropped. The gap has closed.**

A data check of the claim "the Premier League standard has dropped", tested against
16 seasons (2010/11–2025/26) plus the 2026/27 table at 5 December 2026.

![Big 6 results against the rest](charts/carousel/06_big6.png)

## Key findings
- English clubs win more against Spanish, German, Italian and French clubs in the Champions
  League since 2020/21 (1.81 points per game, up from 1.28).
- English clubs that finished 7th or lower now average 2.03 points per game in the Europa and
  Conference League (up from 1.53). West Ham (14th), Spurs (17th) and Palace (15th) won trophies.
- The table after 14 games is the tightest since 2010/11.
- The Big 6 now drop points in almost half their games against the other 14 clubs.
- Clubs outside the Big 6 now account for about half of all transfer spending.

All charts: [`charts/`](charts/) · LinkedIn carousel: [`charts/linkedin_carousel.pdf`](charts/linkedin_carousel.pdf)

---

Tests the claim "the Premier League standard has dropped" against the
alternative "smaller teams have got stronger", using 2010/11–2025/26 plus the
2026/27 table at 5 December 2026.

## Run it

```bash
pip install -r requirements.txt
python src/build_data.py     # raw files -> tidy tables in data/processed/
python src/analysis.py       # every figure in the post -> metrics_*.csv
python src/charts.py         # charts/carousel/*.png, charts/linkedin_carousel.pdf, charts/x/*.png
```

Before running, download the two data sets listed in `data/raw/README.md` that can't be republished here.

Fonts: headlines use Instrument Serif (included, OFL licence). Body text uses **Inter**
(free, Google Fonts): install it or drop its .otf files into `nayds_style/fonts/`.
Without it the charts fall back to DejaVu Sans.

## House style (reuse for every post)

`nayds_style/` holds the look of the whole series: colours, fonts, sizes,
header/footer, credit line. Start every new chart script with:

```python
from nayds_style import style as ns
ns.apply()
fig, ax = ns.figure("carousel")   # "x" (1600x900) or "square" (1080x1080)
ns.header(fig, "Title that states the finding", "What is plotted")
ns.footer(fig, "Source: ...")
ns.save(fig, "charts/x/my_chart")
```

* matplotlib for charts, mplsoccer (`ns.pitch()`) for anything on a pitch.
* Blue = the subject, orange = the comparison, aqua = a third series only if
  needed, grey = context. The three colours are checked for colour-blind
  separation on the dark background. Never add a fourth.
* Change the credit once in `style.py` (`CREDIT`, `HANDLE`).

## Data sources

| Data | Source | Notes |
|---|---|---|
| Premier League results 2009/10–2025/26 | Football-Data.co.uk, via github.com/datasets/football-datasets | Points from results; deductions (e.g. Everton, Forest 2023/24) not applied |
| 2026/27 table at 5 Dec 2026 | Sky Sports | Saved in `data/raw/current_table_2026-12-05.csv`, checked for consistency |
| Champions League results 2011/12–2025/26 | github.com/openfootball/champions-league | Extra-time scores used; penalty shoot-outs count as draws |
| Europa League 2011/12–2019/20, 2025/26; Conference League 2025/26 | FBref "Scores & Fixtures", exported by hand (Share & Export → Get table as CSV) into `data/raw/fbref_eu/` | Named `el_YYYY-YY.xls` / `uecl_YYYY-YY.xls`; main stages only |
| Europa League 2020/21–2024/25; Conference League 2021/22–2024/25 | github.com/openfootball/champions-league | |
| Transfer fees 2010/11–2025/26 | Transfermarkt, via github.com/eordo/transfermarkt-data | Fees in euros, not inflation-adjusted; loans with fees included |

## Definitions

* **Big 6**: Arsenal, Chelsea, Liverpool, Man City, Man United, Tottenham (fixed for all seasons).
* **Spread**: standard deviation of points per game across the 20 clubs after 14 games.
  Compared at the same stage because early-season tables are naturally more spread out.
* **Europe**: English clubs' points per game against clubs from Spain, Germany,
  Italy and France in the Champions League only (Europa League and Conference
  League results are not complete in the free source for earlier seasons).
* **Mid-table in Europe**: Europa League + Conference League points per game for English clubs that
  finished 7th or lower in the Premier League the same season (Birmingham 2011/12 and Wigan 2013/14,
  who were not in the Premier League, are excluded from that group).
* **Cover photo**: put a photo you have the rights to at `assets/cover.jpg`; the cover slide uses it
  automatically, otherwise it falls back to a text-only cover. (Not included in the repo.)
* **Robustness check**: each season's actual top four vs the rest gives the same
  direction but a smaller drop (2025/26 lowest since 2015/16).
