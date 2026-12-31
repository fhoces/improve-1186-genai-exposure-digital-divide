# Improvement report: Disruption Without Dividend?

| | |
|---|---|
| Study | Disruption Without Dividend? How the Digital Divide and Task Differences Split GenAI's Global Impact |
| Authors | Paweł Gmyrek, Mariana Viollaz and Hernan Winkler, 2026 |
| Version used | ILO Working Paper 166, March 2026, https://www.ilo.org/sites/default/files/2026-03/wp166_web.pdf. Page numbers below are those of the PDF file |
| Census score before | 3 of 6: the survey microdata behind Figure 1 are not in the package and are not public |
| Census score after | 5 of 6 since 31 December 2026: the exposure scores come finished from another study and enter as an input, which counts as processed data; level 6 needs raw data. Before that date: 6 of 6: the authors' own lines run from public files and give the United States point of Figure 1; marks "our code" and "United States only" |
| Date | 23 December 2026 |
| Done by | Claude Opus 5.6 (code and checks) and a second agent, also Claude Opus 5.6 (second check), under the census project's improvement protocol |
| Cost | 3.39 dollars at API list prices: 1.70 for the searches, the code and its checks and 1.69 for the second check and this repository |

## 1. Summary
The authors' scripts stop because Figure 1 needs household surveys that are private. The United States point does not need them: it rests on French survey data that anyone can download, and the authors' own lines now compute it from public files. The result is 34.63 percent of employment exposed to generative AI, against 34.6 read from the published figure.

## 2. What the authors published
- The World Bank package RR_WLD_2025_528: R and Stata code, the exposure index, ILO employment tables, World Bank indicators, a readme, and a list of the sha256 of every data file used. No survey file is in it.
- On the third author's site, a workbook with country values for 135 countries. None of the authors' scripts reads it. Here it is used only for comparison.
- Searched on 18 December 2026: GitHub, OSF, Harvard Dataverse, Zenodo, RePEc, the World Bank's catalogs, and the authors' pages. Nothing else was found. openICPSR did not answer. The World Bank document page and the OECD's data page refused the script.
- On 23 December 2026 the OECD's file server, https://webfs.oecd.org/piaac/, gave the PIAAC survey files without a sign-in.

## 3. What was improved
Everything is in `improved/`.
- Data (`code/fetch_piaac.py`): fetches the second-cycle PIAAC files of France, six other countries and the United States. All eight have the same sha256 as the authors' own copies.
- Run (`code/run_us_point.R`): reads the authors' lines from their package, which the user downloads, and evaluates them without a change. The lines that read private surveys are left out. The runner stops if a script differs from the version used here.
- Checks (`code/check_results.py`, `code/check_donor.R`, `code/fig1_points.py`): the comparisons below, a second computation in Python, a second choice of the donor country, and the reading of the figure.

## 4. How it was checked
First agent:
- Main output, the United States point of Figure 1 (page 16): 34.63 computed, 34.64 read from the dot by script. Passed (the rule is 4 percent).
- Against the author's workbook: the United States value is equal to ten decimals.
- All 44 countries that can be computed equal the workbook within 0.01 points: seven from their own public survey, 37 that borrow from one of those seven.
- Second computation of the United States point, without the authors' lines: 34.63.
- The United States PIAAC file has no usable occupation code (0 of 3,765 people), so the authors' script does borrow from another country.

Second agent:
- No result of the authors for this figure enters the calculation. The run was repeated with the workbook, all the authors' outputs, and every data file these lines do not need deleted. The table came out identical, byte for byte.
- Donor country, computed again without the authors' lines: France, at 12.764 against 12.871 for Belgium. France is the nearest whichever region dummy is dropped.
- With the Belgian file in the place of the French one, the runner gives 33.86, the same as the second computation with Belgium. The result does come from the survey file.
- The United States employment figures in the package equal those that ILOSTAT serves on 23 December 2026, in all 40 occupation groups.
- A second reading of the dot gives 34.60. One pixel of the paper's image is 0.1 points, so 34.6 is as much as the figure can say.
- One fix: the runner did not check the version of the authors' first script. It does now. The result did not move.

Not checked: the World Bank indicators against their source, because the World Bank's service did not answer. They enter only the choice of the donor and the income axis.

## 5. What it does not do
- It does not give the whole of Figure 1. It has 44 of the 135 countries in the workbook: 35 high income, 9 upper middle income, none poorer. The paper's finding across rich and poor countries is not tested.
- It does not cover the results on internet access or on tasks.
- It is not a direct measure for the United States. The value joins United States employment by broad occupation with the exposure of French workers inside each broad occupation. That is the authors' method.
- It does not rebuild the exposure index. The index is a result of an earlier paper (Gmyrek and others, 2025). It is an input here, taken as the authors published it.

## 6. Choices the paper does not state
The parts left out, the empty table in place of one step, and the way the survey files are turned into the format the script reads. Details are in `improved/out/choices.tsv`. The donor country is not a choice made here, but it matters a little: with Belgium the value would be 33.86.

## 7. How to get the data
- PIAAC public use files: the OECD, no sign-in, fetched by the script.
- The authors' package: the World Bank's reproducibility catalog, entry 449.
- For the other countries: GLD is for World Bank staff, LABLAC is restricted, WAEMU is given on request. None was obtained.
- The repository holds no data.

## 8. How to run it
R 4.4.0 with the packages listed in `improved/README.md` (the authors used R 4.5.1). Python 3.11 with pandas and openpyxl. A Mac or Linux machine with `shasum`. Unzip the authors' package to `improved/pkg/` and save the workbook in `improved/inputs/`. From the folder `improved/`:

    python3 code/fetch_piaac.py pkg/data_hash_report.csv inputs/piaac
    Rscript code/run_us_point.R pkg/Reproducibility_package inputs/piaac runs/r1 out
    python3 code/check_results.py out/country_exposure.csv inputs/Country_new_exposure_measures.xlsx pkg/Reproducibility_package/Data/Raw/Other inputs/piaac out/checks.txt
    Rscript code/check_donor.R pkg/Reproducibility_package out/check_donor.txt

The run takes under a minute after the download of about 380 MB.

## 9. Files
- `README.md`: what this is and where the original materials are.
- `improved/code/`: five scripts.
- `improved/out/`: the table of 44 countries, the figure with those countries, the run log, the checks and the choices.
- `improved/inputs/SOURCES.tsv`: addresses and sha256 of the files fetched. No data file is included.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 6 of 6, does not change.

## Note of 31 December 2026: the level of the study

Some levels of the census changed on this date, after a second assessment of its studies. Nothing in the code or the results of this repository changed. The level with this improvement went from 6 to 5: the exposure scores come finished from another study and enter only as an input, which counts as processed data, and level 6 needs raw data. The survey and employment files are public. The exposure index is a finished result of an earlier paper (Gmyrek and others, 2025), as section 5 says, and enters only as an input.

31 December 2026: as published 3 of 6, unchanged; with this improvement 6 to 5 of 6.
