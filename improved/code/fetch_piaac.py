"""Fetch the PIAAC second-cycle public use files (csv) from the OECD's open file server and check each one against
the sha256 the authors recorded in their package (data_hash_report.csv).
Usage: fetch_piaac.py <data_hash_report.csv> <output folder>"""
import csv, hashlib, os, sys, urllib.request
BASE = "https://webfs.oecd.org/piaac/cy2-puf-data/CSV/"
COUNTRIES = ["fra", "usa", "bel", "chl", "cze", "esp", "pol", "svk"]  # France: donor of the US. USA: only a test.
report, out = sys.argv[1:3]
want = {r[0]: r[2] for r in csv.reader(open(report, encoding="utf-8-sig")) if len(r) > 2}
os.makedirs(out, exist_ok=True)
bad = 0
for c in COUNTRIES:
    name = f"prg{c}p2.csv"; path = os.path.join(out, name)
    if not os.path.exists(path):
        with urllib.request.urlopen(BASE + name, timeout=600) as r: body = r.read()
        open(path, "wb").write(body)
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    ok = h == want.get(name); bad += not ok
    print(name, os.path.getsize(path), h, "same as the authors' file" if ok else f"DIFFERENT from the authors' file ({want.get(name)})")
sys.exit(1 if bad else 0)
