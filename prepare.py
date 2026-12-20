"""Tidy the DfE key stage 4 data into three tables.

Inputs (raw/, downloaded from the DfE explore-education-statistics API, see README):
  ptschools.csv.gz  Performance tables schools data (school level, 2023/24 to 2025/26)
  la_chars.csv.gz   All state-funded pupil characteristics and geography data (national, region, LA)
  gap_index.csv.gz  Disadvantaged gap data (national gap index, 2010/11 onwards)
Outputs (this folder): schools.csv, areas.csv, gap_index.csv
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW, OUT = ROOT / "raw", ROOT
OUT.mkdir(parents=True, exist_ok=True)
NUM = ["pupil_count", "pupil_percent", "attainment8_average", "engmath_95_percent", "engmath_94_percent"]
YEAR = {202324: "2023/24", 202425: "2024/25", 202526: "2025/26"}


def numeric(df, cols):
    for c in cols:
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce")   # DfE codes: c = suppressed, z = not applicable, x = unavailable
    return df


def wide(df, keys):
    """One row per keys: totals plus disadvantaged / not disadvantaged columns."""
    df = df[df.breakdown_topic.isin(["Total", "Disadvantage status"])].copy()
    df["grp"] = df.disadvantage_status.map({"Total": "all", "Disadvantaged": "dis", "Not known to be disadvantaged": "non"})
    w = df.pivot_table(index=keys, columns="grp", values=["pupil_count", "attainment8_average", "engmath_95_percent"], aggfunc="first")
    w.columns = [f"{ {'pupil_count': 'pupils', 'attainment8_average': 'a8', 'engmath_95_percent': 'em5'}[a] }_{b}" for a, b in w.columns]
    w = w.reset_index()
    w["pct_dis"] = 100 * w.pupils_dis / w.pupils_all
    w["gap_a8"] = w.a8_non - w.a8_dis
    w["gap_em5"] = w.em5_non - w.em5_dis
    return w


def schools():
    d = pd.read_csv(RAW / "ptschools.csv.gz", low_memory=False)
    d = numeric(d, NUM)
    excluded = d.establishment_type_group.str.contains("Independent|special|Non-maintained", case=False)
    d = d[~excluded]                                   # state-funded mainstream schools only
    keys = ["time_period", "version", "school_urn", "school_name", "old_la_code", "new_la_code", "la_name", "establishment_type_group"]
    w = wide(d, keys)
    w["year"] = w.time_period.map(YEAR)
    return w


def areas():
    d = pd.read_csv(RAW / "la_chars.csv.gz", low_memory=False)
    d = d[(d.breakdown_topic.isin(["Total", "Disadvantage status"])) & (d.time_period >= 201819)]
    d = numeric(d, NUM)
    keys = ["time_period", "version", "geographic_level", "region_code", "region_name", "new_la_code", "la_name"]
    d[keys] = d[keys].fillna("")
    w = wide(d, keys)
    w["year"] = w.time_period.astype(str).str[:4] + "/" + w.time_period.astype(str).str[4:]
    return w


def main():
    s = schools()
    a = areas()
    g = pd.read_csv(RAW / "gap_index.csv.gz")
    g["year"] = g.time_period.astype(str).str[:4] + "/" + g.time_period.astype(str).str[4:]
    # region for each school, from the LA table
    la_region = a[a.geographic_level == "Local authority"][["new_la_code", "region_name"]].drop_duplicates("new_la_code")
    la_region["region_name"] = la_region.region_name.replace({"Inner London": "London", "Outer London": "London"})
    s = s.merge(la_region, on="new_la_code", how="left")
    s.to_csv(OUT / "schools.csv", index=False)
    a.to_csv(OUT / "areas.csv", index=False)
    g[["year", "version", "disadvantage_gap_index"]].sort_values("year").to_csv(OUT / "gap_index.csv", index=False)
    print("schools", s.shape, s.groupby("year").school_urn.nunique().to_dict(), "no region:", s.region_name.isna().sum())
    print("areas", a.shape, a.geographic_level.value_counts().to_dict())


if __name__ == "__main__":
    main()
