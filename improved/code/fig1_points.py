"""Reads the dot positions of a raster Figure 1 in data units and matches them to the authors' workbook.
Axis calibration: tick marks outside the panel frame (y ticks 0, 10, 20, 30, 40; x ticks 7 to 12).
Dots: connected regions of saturated colour; a region near one dot in size gives one centre, a larger region is
split by the number of dots its area holds and is reported as merged (not used for matching).
Usage: fig1_points.py workbook.xlsx image.png|jpg label out.csv"""
import sys, numpy as np, pandas as pd
from PIL import Image
from scipy import ndimage
wbk, path, label, out = sys.argv[1:5]
a = np.asarray(Image.open(path).convert("RGB")).astype(int); g = a.sum(axis=2); H, W = g.shape
dark = g < 300
rows = np.where(dark.mean(axis=1) > 0.4)[0]; cols = np.where(dark.mean(axis=0) > 0.3)[0]
top, bot, left, right = rows.min(), rows.max(), cols.min(), cols.max()
s = max(1, (right-left)//400)
# y ticks: dark pixels in a strip left of the frame
tk = g < 500
strip = tk[top:bot+1, max(0,left-4*s):left-1]
yt = np.where(strip.mean(axis=1) > 0.5)[0] + top
yt = [int(np.mean(grp)) for grp in np.split(yt, np.where(np.diff(yt) > 1)[0]+1) if len(grp)]
strip = tk[bot+2:bot+4*s, left:right+1]
xt = np.where(strip.mean(axis=0) > 0.5)[0] + left
xt = [int(np.mean(grp)) for grp in np.split(xt, np.where(np.diff(xt) > 1)[0]+1) if len(grp)]
print(label, "frame", (top, bot, left, right), "y ticks px", yt, "x ticks px", xt)
yv = [0, 10, 20, 30, 40][:len(yt)][::-1] if len(yt) == 5 else None
xv = list(range(7, 13))
if len(yt) != 5 or len(xt) != 6: sys.exit(f"tick count unexpected: {len(yt)} y, {len(xt)} x")
by = np.polyfit(yt, [40, 30, 20, 10, 0], 1); bx = np.polyfit(xt, xv, 1)
sat = (a.max(axis=2) - a.min(axis=2)) > 70
sat[:top+2, :] = False; sat[bot-1:, :] = False; sat[:, :left+2] = False; sat[:, right-1:] = False
lab, n = ndimage.label(sat)
areas = ndimage.sum(sat, lab, range(1, n+1)); cents = ndimage.center_of_mass(sat, lab, range(1, n+1))
big = areas[areas > 0.3*np.median(areas)]
one = np.median(big)
COL = {"High income": (0x10,0x4E,0x8B), "Low income": (0x8B,0x3A,0x3A),
       "Lower middle income": (0xFF,0xA5,0x00), "Upper middle income": (0x2E,0x8B,0x57)}
pts = []
for i, (ar, (cy, cx)) in enumerate(zip(areas, cents)):
    if ar < 0.3*one: continue
    k = int(round(ar/one))
    mc = a[lab == i+1].mean(axis=0)
    grp = min(COL, key=lambda g: np.abs(mc - np.array(COL[g])).sum())
    pts.append((np.polyval(bx, cx), np.polyval(by, cy), k, grp))
P = pd.DataFrame(pts, columns=["x", "y", "dots", "group"])
print(label, "regions", len(P), "single-dot regions", (P.dots == 1).sum(), "dots counted", P.dots.sum())
wb = pd.read_excel(wbk)
single = P[P.dots == 1].reset_index(drop=True)
res = []
for _, r in wb.iterrows():
    d = np.hypot((single.x - r.log_GDP_pc)/0.05, (single.y - r.Exposed)/0.4)
    j = int(d.idxmin())
    res.append((r.countrycode, r.log_GDP_pc, r.Exposed, single.x[j], single.y[j], d[j]))
R = pd.DataFrame(res, columns=["code", "wb_x", "wb_y", "img_x", "img_y", "dist"])
R.to_csv(out, index=False)
close = R[R.dist < 1.5]
print(label, f"workbook countries with a single dot within 0.05 log points and 0.4 points of exposure: {len(close)} of {len(R)}")
print(label, "labelled countries:"); print(R[R.code.isin(["USA","FRA","MEX","THA","GHA","ZWE","ETH","AFG"])].round(2).to_string(index=False))
# Reverse check: single-dot regions of the image with no workbook country near them.
wx, wy = wb.log_GDP_pc.values, wb.Exposed.values
un = []
for _, r in single.iterrows():
    d = np.hypot((wx - r.x)/0.05, (wy - r.y)/0.4)
    if d.min() > 1.5:
        same = wb[(np.abs(wy - r.y) < 0.4) & (wb.income_lvl == r.group)]
        if len(same):
            s = same.iloc[(same.log_GDP_pc - r.x).abs().argmin()]
            note = f"exposure equal, GDP differs: {s.countrycode} workbook ({s.log_GDP_pc:.2f}, {s.Exposed:.2f})"
        else:
            j = int(d.argmin()); note = f"exposure differs: nearest {wb.countrycode.iloc[j]} workbook ({wx[j]:.2f}, {wy[j]:.2f})"
        un.append((round(r.x,2), round(r.y,2), r.group, note))
print(label, f"single dots with no workbook country near them: {len(un)} (dot x, dot y, dot colour group, reading)")
for u in un: print("  ", u)
