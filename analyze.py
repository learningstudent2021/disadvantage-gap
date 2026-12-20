"""Headline findings for the disadvantage gap at national, regional and school level. Writes findings.json."""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parent
P = ROOT
LATEST_FINAL = "2024/25"
REGIONS = ["North East", "North West", "Yorkshire and The Humber", "East Midlands", "West Midlands",
           "East of England", "London", "South East", "South West"]
NOT_11_16 = ["University technical college", "Studio schools", "Further education 14-16 colleges"]
MIN_PUPILS = 20     # disadvantaged AND other pupils in the year group, to keep school figures meaningful


def comparable_schools(s):
    s = s[~s.establishment_type_group.isin(NOT_11_16)]
    return s[(s.pupils_dis >= MIN_PUPILS) & (s.pupils_non >= MIN_PUPILS)].copy()


def main():
    s = pd.read_csv(P / "schools.csv")
    a = pd.read_csv(P / "areas.csv")
    g = pd.read_csv(P / "gap_index.csv")
    out = {}

    nat = a[a.geographic_level == "National"].set_index("year")
    out["national"] = nat[["version", "a8_dis", "a8_non", "gap_a8", "em5_dis", "em5_non", "gap_em5", "pct_dis"]].round(1).to_dict("index")
    out["gap_index"] = dict(zip(g.year, g.disadvantage_gap_index))

    reg = a[(a.geographic_level == "Regional") & (a.year == LATEST_FINAL) & a.region_name.isin(REGIONS)]
    out["regions"] = reg.set_index("region_name")[["a8_dis", "a8_non", "gap_a8", "em5_dis", "em5_non", "pct_dis"]].round(1).to_dict("index")

    m = comparable_schools(s)
    y = m[m.year == LATEST_FINAL].copy()
    bar = nat.loc[LATEST_FINAL, "a8_non"]
    closers = y[y.a8_dis >= bar]
    out["schools"] = {
        "comparable_schools": int(len(y)), "min_pupils_each_group": MIN_PUPILS,
        "dis_vs_other_correlation": round(y[["a8_dis", "a8_non"]].corr().iloc[0, 1], 2),
        "closers_bar_a8": bar, "closers": int(len(closers)), "closers_share": round(len(closers) / len(y), 3),
        "closers_by_region": closers.region_name.value_counts().to_dict(),
        "schools_by_region": y.region_name.value_counts().to_dict(),
    }
    y["band"] = pd.cut(y.pct_dis, [0, 15, 25, 35, 50, 100], labels=["Under 15%", "15–25%", "25–35%", "35–50%", "Over 50%"])
    out["by_share_disadvantaged"] = (y.groupby("band", observed=True)
                                     .agg(schools=("school_urn", "size"), a8_dis=("a8_dis", "mean"), a8_non=("a8_non", "mean"), gap_a8=("gap_a8", "mean"))
                                     .round(1).to_dict("index"))

    # is a school's result consistent from one year to the next?
    cons = {}
    for metric in ["a8_dis", "gap_a8"]:
        p = m.pivot_table(index="school_urn", columns="year", values=metric).dropna()
        rho = p.corr(method="spearman")
        # "best" = highest disadvantaged score, or smallest gap
        best = [(p[c] >= p[c].quantile(0.8)) if metric == "a8_dis" else (p[c] <= p[c].quantile(0.2)) for c in p]
        cons[metric] = {"schools": int(len(p)), "rank_corr_next_year": round((rho.iloc[0, 1] + rho.iloc[1, 2]) / 2, 2),
                        "best_fifth_still_best_next_year": round((best[0] & best[1]).sum() / best[0].sum(), 2),
                        "best_fifth_all_three_years": round((best[0] & best[1] & best[2]).sum() / best[0].sum(), 2)}
    out["consistency"] = cons
    (ROOT / "findings.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({k: out[k] for k in ["schools", "consistency", "by_share_disadvantaged"]}, indent=1, default=float))


if __name__ == "__main__":
    main()
