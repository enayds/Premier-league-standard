"""Compute every figure used in the post. Run after build_data.py:
    python src/analysis.py
Writes data/processed/metrics_*.csv and prints a summary.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw"
BIG6 = {"Arsenal", "Chelsea", "Liverpool", "Man City", "Man United", "Tottenham"}
TOP4_LEAGUES = {"ESP": "Spain", "GER": "Germany", "ITA": "Italy", "FRA": "France"}
CURRENT = "2026/27"
CUR_GAMES = 13          # Arsenal's games played at 5 Dec 2026

tm = pd.read_csv(P / "team_matches.csv", parse_dates=["Date"])
tab = pd.read_csv(P / "league_tables.csv")
cur = pd.read_csv(RAW / "current_table_2026-12-05.csv")
seasons = sorted(tab.season.unique())

# 1. Leader's points after 13 games ---------------------------------------
tm["cum_pts"] = tm.groupby(["season", "team"]).pts.cumsum()
at13 = tm[tm.game_no == CUR_GAMES]
leader13 = at13.loc[at13.groupby("season").cum_pts.idxmax(), ["season", "team", "cum_pts"]]
leader13 = pd.concat([leader13, pd.DataFrame(
    [{"season": CURRENT, "team": "Arsenal", "cum_pts": 30}])], ignore_index=True)
leader13.columns = ["season", "leader", "pts_after_13"]
leader13.to_csv(P / "metrics_leader13.csv", index=False)

# 2. Spread of the table (points per game), same stage of season ----------
#    after 14 games for history vs current table (13-14 games played)
at14 = tm[tm.game_no == 14].copy()
at14["ppg"] = at14.cum_pts / 14
spread = at14.groupby("season").ppg.std(ddof=0).rename("sd_ppg_14").to_frame()
full = tab.assign(ppg=tab.pts / tab.p).groupby("season").ppg.std(ddof=0).rename("sd_ppg_full")
spread = spread.join(full)
cur_sd = (cur.pts / cur.played).std(ddof=0)
spread.loc[CURRENT, "sd_ppg_14"] = cur_sd
# gaps (final tables)
piv = tab.pivot_table(index="season", columns="pos", values="pts")
spread["champ_pts"] = piv[1]
spread["gap_1_20"] = piv[1] - piv[20]
spread["gap_1_17"] = piv[1] - piv[17]
spread["pts_17th"] = piv[17]
spread = spread.reset_index()
spread.to_csv(P / "metrics_spread.csv", index=False)

# 3. Big 6 vs the rest -----------------------------------------------------
x = tm[tm.team.isin(BIG6) & ~tm.opp.isin(BIG6)]
b6 = x.groupby("season").agg(ppg_vs_rest=("pts", "mean"),
                             win_pct=("pts", lambda s: (s == 3).mean()),
                             draw_pct=("pts", lambda s: (s == 1).mean()),
                             loss_pct=("pts", lambda s: (s == 0).mean())).reset_index()
b6.to_csv(P / "metrics_big6.csv", index=False)

# 4. Middle (7th-17th) vs promoted clubs -----------------------------------
prev = {}
all_s = ["2009/10"] + seasons
m0910 = pd.read_csv(RAW / "epl" / "season-0910.csv")
teams_by_season = {"2009/10": set(m0910.HomeTeam)}
for s in seasons:
    teams_by_season[s] = set(tab[tab.season == s].team)
rows = []
for i, s in enumerate(seasons):
    t = tab[tab.season == s]
    promoted = teams_by_season[s] - teams_by_season[all_s[i]]
    rows.append(dict(season=s,
                     mid_ppg=(t[(t.pos >= 7) & (t.pos <= 17)].pts / 38).mean(),
                     promoted_pts=t[t.team.isin(promoted)].pts.mean(),
                     promoted_relegated=int(t[t.team.isin(promoted)].pos.ge(18).sum()),
                     promoted=", ".join(sorted(promoted))))
mid = pd.DataFrame(rows)
mid.to_csv(P / "metrics_middle_promoted.csv", index=False)

# 5. Europe: English clubs vs the other top-4 leagues in the Champions League
cl = pd.read_csv(P / "cl_matches.csv")
recs = []
for _, r in cl.iterrows():
    for side, opp in (("h", "a"), ("a", "h")):
        c, oc = r[side + "c"], r[opp + "c"]
        if c == "ENG" and oc in TOP4_LEAGUES:
            gf, ga = (r.hg, r.ag) if side == "h" else (r.ag, r.hg)
            recs.append(dict(season=r.season, opp_league=TOP4_LEAGUES[oc],
                             pts=3 if gf > ga else 1 if gf == ga else 0))
eu = pd.DataFrame(recs)
eu_s = eu.groupby("season").agg(games=("pts", "size"), ppg=("pts", "mean"),
                                wins=("pts", lambda s: (s == 3).sum()),
                                draws=("pts", lambda s: (s == 1).sum()),
                                losses=("pts", lambda s: (s == 0).sum())).reset_index()
# English clubs reaching the quarter-finals / semi-finals
def clubs_in(round_kw):
    z = cl[cl["round"].str.contains(round_kw, case=False, na=False)]
    eng = pd.concat([z[z.hc == "ENG"][["season", "home"]].rename(columns={"home": "club"}),
                     z[z.ac == "ENG"][["season", "away"]].rename(columns={"away": "club"})])
    return eng.drop_duplicates().groupby("season").size()
eu_s["eng_qf"] = eu_s.season.map(clubs_in("Quarter")).fillna(0).astype(int)
eu_s["eng_sf"] = eu_s.season.map(clubs_in("Semi")).fillna(0).astype(int)
eu_s.to_csv(P / "metrics_europe_cl.csv", index=False)
eu.groupby(["opp_league"]).pts.agg(["size", "mean"]).to_csv(P / "metrics_europe_by_league.csv")

# 6. Money: share of Premier League transfer spending by clubs outside the Big 6
tr = pd.concat([pd.read_csv(f) for f in sorted((RAW / "transfers").glob("*.csv"))])
tr = tr[(tr.season >= 2010) & (tr.movement == "in") & (tr.fee > 0)]
norm = {"Arsenal FC": "Arsenal", "Chelsea FC": "Chelsea", "Liverpool FC": "Liverpool",
        "Manchester City": "Man City", "Manchester United": "Man United",
        "Tottenham Hotspur": "Tottenham"}
tr["big6"] = tr.club.map(norm).isin(BIG6)
money = tr.groupby(["season", "big6"]).fee.sum().unstack()
money.columns = ["rest_fee", "big6_fee"]
money["rest_share"] = money.rest_fee / (money.rest_fee + money.big6_fee)
big = tr[tr.fee >= 20_000_000]
money["rest_20m_signings"] = big[~big.big6].groupby("season").size()
money["big6_20m_signings"] = big[big.big6].groupby("season").size()
money = money.fillna(0).reset_index()
money["season"] = money.season.map(lambda y: f"{y}/{(y + 1) % 100:02d}")
money.to_csv(P / "metrics_money.csv", index=False)

if __name__ == "__main__":
    pd.set_option("display.width", 200)
    print("CLUBS FOUND IN TRANSFER DATA (check Big 6 names):", sorted(tr[tr.big6].club.unique()))
    for name, df in [("LEADER AFTER 13", leader13), ("SPREAD", spread), ("BIG 6 v REST", b6),
                     ("MIDDLE v PROMOTED", mid.drop(columns="promoted")), ("EUROPE CL", eu_s),
                     ("MONEY", money)]:
        print(f"\n== {name}\n", df.round(3).to_string(index=False))
    print("\nEurope by opposing league:\n", pd.read_csv(P / "metrics_europe_by_league.csv").round(3))
    print("\ncurrent sd ppg:", round(cur_sd, 3))


# 7. Europa League + Conference League ------------------------------------
NAME = {"Manchester Utd": "Man United", "Manchester United": "Man United",
        "Manchester City": "Man City", "Tottenham Hotspur": "Tottenham",
        "West Ham United": "West Ham", "Leicester City": "Leicester",
        "Swansea City": "Swansea", "Wigan Athletic": "Wigan", "Birmingham City": "Birmingham",
        "Brighton & Hove Albion": "Brighton", "Newcastle United": "Newcastle",
        "Newcastle Utd": "Newcastle", "Stoke City": "Stoke"}


def pl_name(n):
    n = n.replace(" FC", "").strip()
    if n.startswith("Nott"):
        return "Nott'm Forest"
    if n.startswith("Wolverhampton"):
        return "Wolves"
    return NAME.get(n, n)


eue = pd.read_csv(P / "el_uecl_matches.csv")
pos = tab.set_index(["season", "team"]).pos
er = []
for _, r in eue.iterrows():
    for side, opp in (("h", "a"), ("a", "h")):
        if r[side + "c"] != "ENG":
            continue
        club = pl_name(r["home"] if side == "h" else r["away"])
        gf, ga = (r.hg, r.ag) if side == "h" else (r.ag, r.hg)
        p_ = pos.get((r.season, club), np.nan)
        er.append(dict(comp=r.comp, season=r.season, round=r["round"], club=club,
                       pl_pos=p_, opp_league=TOP4_LEAGUES.get(r[opp + "c"], "Other"),
                       pts=3 if gf > ga else 1 if gf == ga else 0))
er = pd.DataFrame(er)
er["group"] = np.where(er.pl_pos <= 6, "Top 6 finish",
                       np.where(er.pl_pos > 6, "7th or lower", "Outside PL"))
er.to_csv(P / "eng_el_uecl_results.csv", index=False)

eu2 = er.groupby("season").agg(games=("pts", "size"), ppg=("pts", "mean")).reset_index()
eu2["ppg_vs_top4"] = eu2.season.map(er[er.opp_league != "Other"].groupby("season").pts.mean())
eu2["ppg_7th_lower"] = eu2.season.map(er[er.group == "7th or lower"].groupby("season").pts.mean())
fin = eue[eue["round"].str.contains("Final", na=False) & ~eue["round"].str.contains(
    "Quarter|Semi|Round", na=False)]
finals = []
for _, r in fin.iterrows():
    for side in ("h", "a"):
        if r[side + "c"] == "ENG":
            club = pl_name(r["home"] if side == "h" else r["away"])
            finals.append(dict(comp=r.comp, season=r.season, club=club,
                               pl_pos=pos.get((r.season, club), np.nan)))
finals = pd.DataFrame(finals)
eu2.to_csv(P / "metrics_europe_el_uecl.csv", index=False)
finals.to_csv(P / "eng_el_uecl_finals.csv", index=False)

if __name__ == "__main__":
    print("\n== EL + UECL by season\n", eu2.round(3).to_string(index=False))
    print("\nUnmatched English clubs (no PL position):", sorted(er[er.pl_pos.isna()].club.unique()))
    er["era"] = np.where(er.season >= "2020/21", "2020/21+", "2011/12-2019/20")
    print(er.groupby(["era", "group"]).pts.agg(["size", "mean"]).round(3))
    print(er[er.opp_league != "Other"].groupby("era").pts.agg(["size", "mean"]).round(3))
    print("\nEnglish clubs in finals:\n", finals.to_string(index=False))
