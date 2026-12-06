"""Build tidy tables from raw sources. Run from the project root:
    python src/build_data.py
Outputs go to data/processed/.
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

SEASONS = [f"{y % 100:02d}{(y + 1) % 100:02d}" for y in range(2010, 2026)]
BIG6 = {"Arsenal", "Chelsea", "Liverpool", "Man City", "Man United", "Tottenham"}


def season_label(code):
    return f"20{code[:2]}/{code[2:]}"


# ------------------------------------------------------------ league matches
def load_matches():
    frames = []
    for s in SEASONS:
        df = pd.read_csv(RAW / "epl" / f"season-{s}.csv")
        df["season"] = season_label(s)
        frames.append(df[["season", "Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "FTR"]])
    m = pd.concat(frames, ignore_index=True)
    m["Date"] = pd.to_datetime(m["Date"], dayfirst=True, format="mixed")
    return m


def long_format(m):
    """One row per team per match, with points."""
    h = m.rename(columns={"HomeTeam": "team", "AwayTeam": "opp", "FTHG": "gf", "FTAG": "ga"})
    a = m.rename(columns={"AwayTeam": "team", "HomeTeam": "opp", "FTAG": "gf", "FTHG": "ga"})
    h["venue"], a["venue"] = "H", "A"
    t = pd.concat([h, a], ignore_index=True)[["season", "Date", "team", "opp", "gf", "ga", "venue"]]
    t["pts"] = (t.gf > t.ga) * 3 + (t.gf == t.ga) * 1
    t = t.sort_values(["season", "team", "Date"])
    t["game_no"] = t.groupby(["season", "team"]).cumcount() + 1
    return t


def tables(t):
    g = t.groupby(["season", "team"]).agg(pts=("pts", "sum"), gf=("gf", "sum"),
                                          ga=("ga", "sum"), p=("pts", "size")).reset_index()
    g["gd"] = g.gf - g.ga
    g = g.sort_values(["season", "pts", "gd", "gf"], ascending=[True, False, False, False])
    g["pos"] = g.groupby("season").cumcount() + 1
    return g


# ------------------------------------------------------- Champions League
LINE = re.compile(
    r"^\s*(?:\d{1,2}[.:]\d{2}\s+)?(?P<home>.+?)\s+\((?P<hc>[A-Z]{3})\)\s+v\s+"
    r"(?P<away>.+?)\s+\((?P<ac>[A-Z]{3})\)\s+(?P<score>\d+-\d+)(?P<rest>.*)$")
AET = re.compile(r"(\d+-\d+)\s*a\.?e\.?t")


def parse_cl(path, season):
    rows, rnd = [], None
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("▪") or s.startswith("»"):
            rnd = s.lstrip("▪» ").strip()
            continue
        mt = LINE.match(line)
        if not mt:
            continue
        score, rest = mt["score"], mt["rest"]
        # if there is an extra-time score, use it (penalties count as a draw)
        aet = AET.search(score + " " + rest)
        if aet:
            score = aet.group(1)
        hg, ag = map(int, score.split("-"))
        rows.append(dict(season=season, round=rnd, home=mt["home"].strip(), hc=mt["hc"],
                         away=mt["away"].strip(), ac=mt["ac"], hg=hg, ag=ag))
    return rows


def load_cl():
    rows = []
    for d in sorted((ROOT / "data" / "raw" / "ucl").glob("20*")):
        f = d / "cl.txt"
        if f.exists():
            y = d.name  # e.g. 2016-17
            rows += parse_cl(f, f"{y[:4]}/{y[5:]}")
    return pd.DataFrame(rows)


if __name__ == "__main__":
    m = load_matches()
    t = long_format(m)
    tab = tables(t)
    t.to_csv(OUT / "team_matches.csv", index=False)
    tab.to_csv(OUT / "league_tables.csv", index=False)
    cl = load_cl()
    cl.to_csv(OUT / "cl_matches.csv", index=False)
    print(m.groupby("season").size().to_string())
    print(cl.groupby("season").size().to_string())


# --------------------------------------- Europa League + Conference League
# FBref exports (data/raw/fbref_eu, downloaded by hand) + openfootball (2020/21-2024/25)
import io  # noqa: E402

FB_CC = {"eng": "ENG", "es": "ESP", "de": "GER", "it": "ITA", "fr": "FRA"}
SCORE = re.compile(r"(\d+)\s*[–-]\s*(\d+)")


def _fb_team(s, side):
    s = str(s).strip()
    if side == "home":            # "Fulham eng"
        name, _, cc = s.rpartition(" ")
    else:                         # "eng Fulham"
        cc, _, name = s.partition(" ")
    return name.strip(), FB_CC.get(cc, cc.upper())


def load_fbref_eu():
    rows = []
    for f in sorted((RAW / "fbref_eu").glob("*.xls")):
        comp, yrs = f.stem.split("_")
        season = f"{yrs[:4]}/{yrs[5:]}"
        d = pd.read_html(io.StringIO(f.read_text(encoding="utf-8")))[0]
        d = d[d.Score.notna()]
        for _, r in d.iterrows():
            # "(4) 1–1 (3)" -> the 1-1 is the score after 90/120 minutes
            core = re.sub(r"\(\d+\)", "", str(r.Score))
            m = SCORE.search(core)
            if not m:
                continue
            h, hc = _fb_team(r.Home, "home")
            a, ac = _fb_team(r.Away, "away")
            rows.append(dict(comp=comp.upper(), season=season, round=r["Round"], home=h, hc=hc,
                             away=a, ac=ac, hg=int(m[1]), ag=int(m[2])))
    return rows


def load_openfootball_eu():
    rows = []
    for d in sorted((RAW / "ucl").glob("20*")):
        for fname, comp in (("el.txt", "EL"), ("conf.txt", "UECL")):
            f = d / fname
            if f.exists() and not (RAW / "fbref_eu" / f"{comp.lower()}_{d.name}.xls").exists():
                for r in parse_cl(f, f"{d.name[:4]}/{d.name[5:]}"):
                    r["comp"] = comp
                    rows.append(r)
    return rows


if __name__ == "__main__":
    eu = pd.DataFrame(load_fbref_eu() + load_openfootball_eu())
    eu.to_csv(OUT / "el_uecl_matches.csv", index=False)
    print(eu.groupby(["comp", "season"]).size().to_string())
