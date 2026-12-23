"""Checks of the computed table against the authors' published values, and a second computation of the United States
point that uses none of the authors' lines.
Usage: check_results.py <country_exposure.csv> <authors' workbook> <Data/Raw/Other of the package> <PIAAC csv folder> <checks.txt>"""
import sys, pandas as pd, numpy as np
res, wbk, other, piaac, out = sys.argv[1:6]
r = pd.read_csv(res, keep_default_na=False, na_values=[""]); w = pd.read_excel(wbk, keep_default_na=False, na_values=[""])
L = []; say = lambda s: (L.append(s), print(s))
DONORS = ["BEL", "CHL", "CZE", "ESP", "FRA", "POL", "SVK"]
us = float(r.loc[r.countrycode == "USA", "Exposed"].iloc[0]); target = 34.64   # dot read from the paper's Figure 1
say(f"1. Main output, United States, percent of employment exposed: computed {us:.4f}; dot of the paper's Figure 1 {target}; "
    f"gap {100*(us/target-1):+.2f} percent; {'PASSED' if abs(us/target-1) <= .04 else 'FAILED'} (rule: 4 percent)")
m = r.merge(w, on="countrycode", suffixes=("", "_w"))
u = m[m.countrycode == "USA"].iloc[0]
say(f"2. United States against the author's workbook: {us:.10f} and {u.Exposed_w:.10f}, difference {us-u.Exposed_w:.1e}")
for c in ["Gradient_1", "Gradient_2", "Gradient_3", "Gradient_4", "Low_exposure", "Not_exposed", "log_GDP_pc"]:
    say(f"   {c}: {u[c]:.4f} and {u[c+'_w']:.4f}")
m["d"] = m.Exposed - m.Exposed_w
own = m[m.countrycode.isin(DONORS)]; imp = m[~m.countrycode.isin(DONORS)]
say(f"3. Countries computed: {len(r)}; in the workbook too: {len(m)}; workbook countries in all: {len(w)}")
say("   the seven with public microdata: " + "; ".join(f"{a} {b:.2f} and {c:.2f}" for a, b, c in zip(own.countrycode, own.Exposed, own.Exposed_w)))
say(f"   imputed from one of the seven: {len(imp)}, of which within 0.01 points: {(imp.d.abs() < .01).sum()}, within 4 percent: {((imp.Exposed/imp.Exposed_w-1).abs() <= .04).sum()}")
for _, x in imp[imp.d.abs() >= .01].iterrows(): say(f"     not equal: {x.countrycode} (donor {x.closest_match}) {x.Exposed:.2f} and {x.Exposed_w:.2f}")
say("   computed, not in the workbook: " + (", ".join(sorted(set(r.countrycode) - set(w.countrycode))) or "none"))
# second computation of the United States point
g = pd.read_excel(f"{other}/Final_Scores_ISCO08_Gmyrek_et_al_2025.xlsx", dtype={"ISCO_08": str})[["ISCO_08", "potential25"]].drop_duplicates()
g = g[g.ISCO_08.str.len() == 4]; exp = dict(zip(g.ISCO_08.astype(int), g.potential25.str.contains("Gradient").astype(float)))
def two_digit(c):
    f = pd.read_csv(f"{piaac}/prg{c.lower()}p2.csv", sep=";", encoding="latin-1", dtype=str, usecols=["ISCO08_C", "SPFWT0"])
    f["code"] = pd.to_numeric(f.ISCO08_C, errors="coerce"); f["w"] = f.SPFWT0.astype(float); f["e"] = f.code.map(exp)
    f = f.dropna(subset=["e"]); f["d2"] = f.code // 100
    return f.assign(we=f.w*f.e).groupby("d2")[["we", "w"]].sum().eval("we/w"), len(f)
s = pd.read_excel(f"{other}/Country_emp_by_ISCO2D_ILO.xlsx"); s = s[(s["ref_area.label"] == "United States of America") & s.obs_value.notna()]
s = s.assign(d2=s["classif1.label"].str.extract(r"2 digit level: (\d{2})")[0]).dropna(subset=["d2"])
s = s[~s.d2.str.startswith("0")].assign(d2=lambda x: x.d2.astype(int))
for c in ["FRA", "BEL"]:
    e, n = two_digit(c); q = s.assign(e=s.d2.map(e)).dropna(subset=["e"])
    v = 100*(q.e*q.obs_value).sum()/q.obs_value.sum()
    say(f"4. Second computation, no line of the authors, donor {c}: {v:.4f} ({n} workers with a scored 4-digit code, {len(q)} of {len(s)} two-digit groups; ILO year {sorted(s.time.unique())})" + ("" if c == "FRA" else " (the second nearest donor, to show what the choice is worth)"))
e = pd.read_csv(f"{piaac}/prgusap2.csv", sep=";", encoding="latin-1", dtype=str, usecols=["ISCO08_C"]).ISCO08_C
say(f"5. United States PIAAC file: workers whose occupation code is in the exposure index: {pd.to_numeric(e, errors='coerce').isin(exp).sum()} of {len(e)}; values present: {dict(e.value_counts().head(4))}")
open(out, "w").write("\n".join(L) + "\n")
