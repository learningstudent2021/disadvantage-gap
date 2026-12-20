# The Disadvantage Gap in England's Secondary Schools

How far behind do disadvantaged pupils fall at GCSE, where is the gap smallest, and which schools close it?

Built on official Department for Education (DfE) key stage 4 data:
- school-level performance tables for every state secondary school in England (2023/24 to 2025/26);
- national, regional and local authority results by disadvantage (2018/19 onwards);
- the national disadvantage gap index.

**Live explorer:** [disadvantage-gap-explorer.html](https://learningstudent2021.github.io/MY-PORTFOLIO-26/disadvantage-gap-explorer.html) · **Case study:** [disadvantage-gap.html](https://learningstudent2021.github.io/MY-PORTFOLIO-26/disadvantage-gap.html)

![Gap explorer](p4_app_screenshot.png)

## Key findings (2024/25, the latest final results)

- **Disadvantaged pupils score 15.5 Attainment 8 points below other pupils:** 34.9 against 50.4, about one and a half grades in every subject. Only 26% get a grade 5 or above in English and maths, against 53% of other pupils.
- **The gap is wider than before the pandemic.** It was 13.6 points in 2018/19 and 15.5 in 2024/25. The 2025/26 provisional figure is 15.1.
- **Where a disadvantaged pupil lives matters.**
  - In London, disadvantaged pupils average 41.9, against 32.0 in the South East.
  - The South East also has the widest gap, 19.3 points.
- **Only 133 of 2,890 schools (4.6%) got their disadvantaged pupils to the national average for other pupils.**
  - 70 of them are in London: 15% of London's schools.
  - The South West has 1 such school out of 261.
- **A smaller gap is not always good news.**
  - In schools where over half of year 11 is disadvantaged, the gap averages 9.2 points, against 15.3 where fewer than 15% are. Disadvantaged pupils score about the same in both kinds of school (37.0 and 39.8).
  - Most of the difference is because the *other* pupils score less (46.2 against 55.1).
- **Judge schools on their disadvantaged pupils' results, not on the gap.** Ranked by disadvantaged pupils' Attainment 8, 71% of the best fifth of schools in 2023/24 were still in the best fifth the next year. Ranked by the size of the gap, only 48% were.

## Approach

1. **Data straight from the DfE.** The three data sets were downloaded from the explore-education-statistics API. Suppressed values (`c`, `z`, `x`) are treated as missing, never as zero.
2. **State-funded mainstream schools only.** Independent schools, special schools, and colleges that start at 14 (university technical colleges, studio schools, 14 to 16 colleges) are left out of the school-level comparisons.
3. **School comparisons need enough pupils.** Comparisons use schools with at least 20 disadvantaged *and* 20 other pupils in year 11 (2,890 schools in 2024/25). Smaller groups are still shown in the explorer, but flagged.
4. **Attainment 8, not Progress 8.** Progress 8 is not published for 2024/25 or 2025/26, because those pupils sat no key stage 2 tests during the pandemic. Attainment 8 does not adjust for pupils' starting points, which is why the analysis compares schools with similar intakes and leans on results over several years.
5. **Consistency check.** A school's rank in one year was compared with its rank the next (Spearman correlation and best-fifth persistence, 2,621 schools with figures in all three years).

## Repository

All files sit at the top level:

```
prepare.py     tidy the three DfE files (in raw/) into schools.csv, areas.csv and gap_index.csv
analyze.py     national, regional and school-level findings -> findings.json
figures.py     charts (p4_*.png)
build_app.py   builds the explorer (disadvantage-gap-explorer.html from template.html, plus gap-explorer-data.json)
```

## Reproduce

```
pip install -r requirements.txt
mkdir raw && cd raw
curl -L -o ptschools.csv.gz https://api.education.gov.uk/statistics/v1/data-sets/19e39901-a96c-be76-b9c2-6af54ae076d2/csv
curl -L -o la_chars.csv.gz  https://api.education.gov.uk/statistics/v1/data-sets/b3e19901-5d2b-b676-bb4c-e60937d74725/csv
curl -L -o gap_index.csv.gz https://api.education.gov.uk/statistics/v1/data-sets/18e39901-f753-4d74-be23-064fce842619/csv
cd ..
python prepare.py && python analyze.py && python figures.py && python build_app.py
```

The raw files (about 90 MB) are not committed. The tidy tables are.

## Charts

![Trend](p4_national_trend.png)
![Regions](p4_regions.png)
![Gap-closing schools](p4_closers.png)
![By share of disadvantaged pupils](p4_by_share.png)
![Consistency](p4_consistency.png)
![Schools](p4_schools_scatter.png)

## Data and licence

Department for Education, *Key stage 4 performance*, explore-education-statistics.service.gov.uk. Contains public sector information licensed under the Open Government Licence v3.0. "Disadvantaged" means pupils eligible for free school meals at any point in the last six years, or looked after by a local authority. 2025/26 figures are provisional.
