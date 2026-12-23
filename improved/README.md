# The United States point of Figure 1, from public data

Study: Gmyrek, Viollaz and Winkler, "Disruption Without Dividend? How the Digital Divide and Task Differences Split GenAI's Global Impact", ILO Working Paper 166 (2026).

The authors' package cannot run as published, because it needs private household surveys. This folder runs the part that needs none of them. It gives the United States point of Figure 1 and the points of 43 other countries. See [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

## Scripts
- `code/fetch_piaac.py`: fetches eight public PIAAC files from the OECD and checks each against the sha256 recorded by the authors.
- `code/run_us_point.R`: evaluates the authors' own lines, read from their package, without the lines that read private files.
- `code/check_results.py`: compares with the published values and computes the United States point a second time without the authors' lines.
- `code/check_donor.R`: finds the nearest country to the United States without the authors' lines.
- `code/fig1_points.py`: reads the dots of Figure 1 from an image of it. Needs numpy, pillow and scipy, and the image on PDF page 16 of the paper, which the user extracts (890 by 594 pixels):

      python3 code/fig1_points.py inputs/Country_new_exposure_measures.xlsx <image> paper points.csv

## Inputs
- The authors' package RR_WLD_2025_528: https://reproducibility.worldbank.org/catalog/449 (BSD 3-Clause). Unzip it to `pkg/`.
- PIAAC second cycle, public use files: fetched by the script, about 380 MB, no sign-in.
- The author's posted country values, for the comparison only: https://hernanwinkler.com/Country_new_exposure_measures.xlsx, saved in `inputs/`.

## Run
R 4.4.0 with dplyr, tidyr, readxl, haven, stringr, fastDummies, FNN, purrr, ggplot2, ggthemes, ggrepel, scales, countrycode, openxlsx. Python 3.11 with pandas and openpyxl. A Mac or Linux machine with `shasum`.

    python3 code/fetch_piaac.py pkg/data_hash_report.csv inputs/piaac
    Rscript code/run_us_point.R pkg/Reproducibility_package inputs/piaac runs/r1 out
    python3 code/check_results.py out/country_exposure.csv inputs/Country_new_exposure_measures.xlsx pkg/Reproducibility_package/Data/Raw/Other inputs/piaac out/checks.txt
    Rscript code/check_donor.R pkg/Reproducibility_package out/check_donor.txt

Each R script takes one more argument, a folder with extra R packages. The run folder is emptied at the start of each run. The run takes under a minute.

## Outputs
`out/country_exposure.csv` (44 countries), `out/fig1_public_part.jpg` (the authors' plot with those countries only), `out/run.log`, `out/checks.txt`, `out/check_donor.txt`, `out/choices.tsv`.
