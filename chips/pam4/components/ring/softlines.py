"""Mesh lines of the racetrack (gap 250 nm, nres 6): soft lines snap the grid to feature edges. python3 softlines.py -> softlines.png
Lines from softlines.jl (softlines.json), grid from runs/race_g250."""
import json
from pathlib import Path

import klayout.db as kdb
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon, Rectangle

here = Path(__file__).resolve().parent
run, wl = here / "runs" / "race_g250", 1.31
SOFT, HARD, SI, SLAB = "#d9480f", "#555555", "#5b8fd6", "#d3e2f7"
L = {a["dim"] - 1: {k: np.array(a[k]) * wl for k in ("hard", "soft", "lines")} for a in json.load(open(here / "softlines.json"))["log"]}
g = [np.load(run / "grid.json.dat" / f"_REF_rulers_._{i}.npy") * wl for i in range(3)]

ly = kdb.Layout()
ly.read(str(run / "layout.gds"))
wgs = [np.array([(p.x, p.y) for p in q.each_point_hull()]) * ly.dbu for q in kdb.Region(ly.top_cell().begin_shapes_rec(ly.find_layer(1, 0))).merged().decompose_convex_to_region().each()]

fig, ax = plt.subplots(2, 2, figsize=(13, 10), dpi=130)


def lines(a, i, vertical):
    f = a.axvline if vertical else a.axhline
    for y in L[i]["hard"]:
        f(y, color=HARD, ls="--", lw=1)
    for y in L[i]["soft"]:
        kept = np.abs(L[i]["lines"] - y).min() < 1e-9
        f(y, color=SOFT, lw=1.2, ls="-" if kept else ":")


def cells(a, x, y):
    for v in x:
        a.axvline(v, color="k", lw=0.35, alpha=0.35)
    for v in y:
        a.axhline(v, color="k", lw=0.35, alpha=0.35)


# whole ring, and the coupling gap with the grid
for a, (x0, x1, y0, y1) in ((ax[0, 0], (-15.6, 13.6, -11.6, 12.2)), (ax[0, 1], (-0.75, 0.75, 9.6, 11.05))):
    for p in wgs:
        a.add_patch(Polygon(p, fc=SI, ec="none"))
    lines(a, 0, True)
    lines(a, 1, False)
    a.set(xlim=(x0, x1), ylim=(y0, y1), aspect="equal", xlabel="x [um]", ylabel="y [um]")
cells(ax[0, 1], g[0], g[1])
ax[0, 0].plot([], [], color=SOFT, label="soft line (feature edge)")
ax[0, 0].plot([], [], color=HARD, ls="--", label="hard line (domain, ports)")
ax[0, 0].legend(loc="center", fontsize=9)
ax[0, 0].set_title("Top view")
n = int(((g[1] > 10.2 - 1e-3) & (g[1] < 10.45 - 1e-3)).sum())
ax[0, 1].set_title(f"Coupling gap, 250 nm: {n} cells, edges on grid lines")

# cross section at the gap
a = ax[1, 0]
a.add_patch(Rectangle((-12, 0), 24, 0.09, fc=SLAB))
for y in (9.8, 10.45):
    a.add_patch(Rectangle((y, 0), 0.4, 0.22, fc=SI))
cells(a, g[1], g[2])
lines(a, 1, True)
lines(a, 2, False)
a.set(xlim=(9.6, 11.05), ylim=(-0.25, 0.5), xlabel="y [um]", ylabel="z [um]", title="Cross section at x = 0: slab top and core top on grid lines", aspect="equal")

# cell size along y
a = ax[1, 1]
a.stairs(np.diff(g[1]) * 1e3, g[1], color="#1f4e8e", lw=1.5)
lines(a, 1, True)
a.set(xlim=(-11.6, 12.2), ylim=(0, None), xlabel="y [um]", ylabel="cell size dy [nm]", title="Cell size along y")
fig.tight_layout()
fig.savefig(here / "softlines.png")
plt.show()
for i, k in enumerate("xyz"):
    inside = L[i]["lines"][1:-1]
    print(k, "soft lines", np.round(L[i]["soft"], 3), "| largest distance line to grid [nm]: %.2f" % (1e3 * np.abs(g[i][:, None] - inside[None]).min(0).max()), "| cells %.0f..%.0f nm" % (np.diff(g[i]).min() * 1e3, np.diff(g[i]).max() * 1e3))
print("gap cells", n)
