"""Fit T and R of ring FDTD spectra with CW/CCW backscatter (coupled-mode), each resonance on its own -> kappa2, a, split.
t = 1 - 2 Ge s / (s^2 + b^2), r = 2 Ge b / (s^2 + b^2), s = Gi + Ge + i d; rates per um of optical path, b complex.
python3 fit_ring.py [race_g160 race_g190 ...]  (folders in components/ring/runs; ring_* = circular)"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import luminescent as lumi
import numpy as np
from scipy.optimize import least_squares
from scipy.signal import find_peaks

RUNS = Path(__file__).resolve().parents[1] / "components" / "ring" / "runs"
R, LC = 10.0, 4.0


def spectra(run):
    s = lumi.load(str(RUNS / run))
    o1, o2 = (s["monitors"][k]["modal"][0] for k in ("o1", "o2"))
    return np.asarray(s["wavelengths"]), np.abs(o2["+"] / o1["-"]) ** 2, np.abs(o1["+"] / o1["-"]) ** 2


def doublets(run, prominence=0.03, width=0.0015):
    """Resonances with resolved splitting, as (dip 1, dip 2) [um]: T dips within `width`, the shallower at least half as deep (ripple is not)."""
    wl, T, _ = spectra(run)
    p = find_peaks(-T, prominence=prominence)[0]
    return [(round(wl[i], 5), round(wl[j], 5)) for i, j in zip(p, p[1:])
            if wl[j] - wl[i] < width and min(1 - T[i], 1 - T[j]) > max(0.1, 0.5 * max(1 - T[i], 1 - T[j]))]


def model(wl, p):
    """p: wl0 [um], ln Gi, ln Ge, Re b, Im b [1e-3/um], T scale."""
    w0, gi, ge, br, bi, sc = p
    gi, ge, b = np.exp(gi), np.exp(ge), br + 1j * bi
    s = gi + ge + 2e3j * np.pi * (1 / wl - 1 / w0)
    den = s**2 + b**2
    return sc * np.abs(1 - 2 * ge * s / den) ** 2, sc * np.abs(2 * ge * b / den) ** 2


def _fit_one(wl, T, Rf, w0, gi=None):
    """Least squares for one resonance; gi fixes intrinsic loss (weak R: loss <-> coupling ambiguous)."""
    res = lambda p: np.concatenate(model(wl, p)) - np.r_[T, Rf]
    g0, g1 = (-7, 3) if gi is None else (np.log(gi) - 1e-3, np.log(gi) + 1e-3)
    lo, hi = (w0 - 1e-3, g0, -7, -9, -9, 0.9), (w0 + 1e-3, g1, 3, 9, 9, 1.1)
    starts = [(w0, np.log(i), np.log(e), b, 0.1, 1.0) for i in ((0.1, 0.5) if gi is None else (gi,)) for e in (0.1, 0.5) for b in (0.1, 1)]
    return min((least_squares(res, p, bounds=(lo, hi), x_scale=(1e-4, 1, 1, 1, 1, 0.1)) for p in starts), key=lambda f: f.cost)


def fit(run, win=0.0015, Rmin=0.1, a=None):
    """-> (text, median kappa2, a). a: fixed round-trip amplitude, for wide (strongly coupled) resonances: loss <-> coupling ambiguous there."""
    wl, T, Rf = spectra(run)
    L = 2 * np.pi * R + (2 * LC if run.startswith("race") else 0)
    pk, _ = find_peaks(-T, prominence=0.05, distance=80)  # > 4 nm apart
    ng = 1.31**2 / (np.median(np.diff(wl[pk])) * L)
    ms = [(w0, abs(wl - w0) < win) for w0 in wl[pk] if wl[0] + win < w0 < wl[-1] - win]
    x = 2e-3 * ng * L
    if a is None:
        fs = [_fit_one(wl[m], T[m], Rf[m], w0) for w0, m in ms]
        strong = [Rf[m].max() > Rmin for _, m in ms]
        gi = np.exp(np.median([f.x[1] for f, s in zip(fs, strong) if s]))
        fs = [f if s else _fit_one(wl[m], T[m], Rf[m], w0, gi) for f, s, (w0, m) in zip(fs, strong, ms)]
    else:
        gi, strong = -2 * np.log(a) / x, [False] * len(ms)
        fs = [_fit_one(wl[m], T[m], Rf[m], w0, gi) for w0, m in ms]
    txt = f"{run}: ng {ng:.3f}\n   wl0     kappa2  a      Q_L   |b|    Rmax  rms\n"
    k2 = []
    for f, s, (_, m) in zip(fs, strong, ms):
        i, e = np.exp(f.x[1:3])
        k2.append(1 - np.exp(-e * x))
        txt += "   %.4f  %.3f   %.4f %5.0f  %.3f  %.2f  %.3f%s\n" % (f.x[0], k2[-1], np.exp(-i * x / 2), np.pi * 1e3 / f.x[0] / (i + e),
            abs(f.x[3] + 1j * f.x[4]), Rf[m].max(), np.sqrt(np.mean(f.fun**2)), "" if s else "  a fixed")
    k2, a = np.median(k2), np.exp(-gi * x / 2)
    return txt + "   median kappa2 %.3f, a %.4f" % (k2, a), k2, a


if __name__ == "__main__":
    runs = sys.argv[1:] or [f"race_g{g}" for g in (160, 190, 220, 250)]
    with ProcessPoolExecutor(len(runs)) as ex:
        out = list(ex.map(fit, runs))
        # loss is the same for all gaps: a from the last run (widest gap, narrowest dips); refit runs off by > 0.02 with it
        a = out[-1][2]
        redo = {i: ex.submit(fit, runs[i], 0.0027, a=a) for i, o in enumerate(out) if abs(o[2] - a) > 0.02}
        print(*[(redo[i].result() if i in redo else o)[0] for i, o in enumerate(out)], sep="\n")
