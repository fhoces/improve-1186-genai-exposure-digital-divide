# Improvement of "Disruption Without Dividend? How the Digital Divide and Task Differences Split GenAI's Global Impact" (Gmyrek, Viollaz and Winkler)

ILO Working Paper 166, March 2026 (also World Bank Policy Research Working Paper 11328).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

**Level since 31 December 2026.** The study as published: 3 of 6. With this improvement: 5 of 6. The level with this improvement went from 6 to 5: the exposure scores come finished from another study and enter only as an input, which counts as processed data, and level 6 needs raw data. See the note of that date at the end of the report.

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: a runner that computes the United
States point of Figure 1 from public files, with the authors' own lines read from their package, and the checks of the result. Everything is in
`improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://www.ilo.org/sites/default/files/2026-03/wp166_web.pdf.
- **The authors' package** RR_WLD_2025_528 (code, exposure index, ILO and World Bank tables): https://reproducibility.worldbank.org/catalog/449.
- **The author's country values**, used only for comparison: https://hernanwinkler.com/Country_new_exposure_measures.xlsx.
- **PIAAC survey, second cycle** (public, no sign-in): https://webfs.oecd.org/piaac/cy2-puf-data/CSV/. A script fetches the eight files.
- **GLD, LABLAC and WAEMU surveys**, needed for most other countries: not public. Section 7 of the report says who holds them.

## Running

R 4.4.0 and Python 3.11. From `improved/`, with the authors' package unzipped to `pkg/` and the workbook in `inputs/`:

    python3 code/fetch_piaac.py pkg/data_hash_report.csv inputs/piaac
    Rscript code/run_us_point.R pkg/Reproducibility_package inputs/piaac runs/r1 out
    python3 code/check_results.py out/country_exposure.csv inputs/Country_new_exposure_measures.xlsx pkg/Reproducibility_package/Data/Raw/Other inputs/piaac out/checks.txt
    Rscript code/check_donor.R pkg/Reproducibility_package out/check_donor.txt

The R packages are listed in `improved/README.md`.
