"""Build the explorer's data file and page.

Writes gap-explorer-data.json and disadvantage-gap-explorer.html (the page loads the JSON from the same folder).
"""
from pathlib import Path
import json
import math
import sys
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from analyze import NOT_11_16, REGIONS

ROOT = Path(__file__).resolve().parent
P = ROOT
YEARS = ["2023/24", "2024/25", "2025/26"]
FIELDS = ["a8_dis", "a8_non", "em5_dis", "em5_non", "pupils_dis", "pupils_non"]


def num(v, nd=1):
    return None if v is None or (isinstance(v, float) and math.isnan(v)) else round(float(v), nd)


def rows(df):
    return {y: [num(r[f], 0 if f.startswith("pupils") else 1) for f in FIELDS] for y, r in df.set_index("year").iterrows()}


s = pd.read_csv(P / "schools.csv")
s = s[~s.establishment_type_group.isin(NOT_11_16)]
a = pd.read_csv(P / "areas.csv")
a = a[a.year.isin(YEARS)]

schools = []
for urn, g in s.groupby("school_urn"):
    last = g.sort_values("year").iloc[-1]
    schools.append({"u": int(urn), "n": last.school_name, "la": last.new_la_code, "t": last.establishment_type_group, "y": rows(g)})
las = {}
for code, g in a[a.geographic_level == "Local authority"].groupby("new_la_code"):
    las[code] = {"n": g.la_name.iloc[0], "r": g.region_name.iloc[0].replace("Inner London", "London").replace("Outer London", "London"), "y": rows(g)}
regions = {r: rows(g) for r, g in a[(a.geographic_level == "Regional") & a.region_name.isin(REGIONS)].groupby("region_name")}
national = rows(a[a.geographic_level == "National"])
versions = dict(a[a.geographic_level == "National"][["year", "version"]].values)

data = {"fields": FIELDS, "years": YEARS, "versions": versions, "national": national, "regions": regions, "las": las, "schools": schools}
(ROOT / "gap-explorer-data.json").write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False))
html = (ROOT / "template.html").read_text()
(ROOT / "disadvantage-gap-explorer.html").write_text(html)
print(len(schools), "schools,", len(las), "LAs,", round((ROOT / "gap-explorer-data.json").stat().st_size / 1024), "KB")
