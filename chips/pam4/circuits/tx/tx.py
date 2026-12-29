"""8x200G PAM4 Tx circuit (SAX): laser coupler -> 1x8 MMI tree -> 8 x (wg, ring mod, Tx coupler).
Netlist mirrors layouts/pam4_tx.py (lane_of, couplers). Per lane: heater lock to max OMA, PAM4 levels, ER, RLM, BW.
python3 tx.py [ssc|gc]; python3 tx.py gaps: one lane vs gap, to pick GAP"""
import sys
from pathlib import Path

import jax.numpy as jnp
import numpy as np
import sax

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # models.py, shared
from models import MODELS, WL, bandwidth, detuning, kappa2, q_loaded

N = 8
GAP = 0.29
ER_MIN = 3.5  # dB, 1.6T-DR8 modules: ER >= 3.5 dB, OMA >= -0.3 dBm (-1.2 + TDECQ above 0.9 dB), avg -3.3..4 dBm
LANE_OF = [7, 6, 5, 4, 3, 2, 1, 0]  # tree output (ascending y) -> lane, as layout
LANE_LEN = 2000.0  # um, routing per lane (laser -> ring -> facet), approx


def netlist(coupler="ssc", gap=GAP):
    inst = {"laser_cpl": {"component": coupler}, "s0": {"component": "mmi1x2"}}
    conn = {"laser_cpl,o1": "s0,o1"}
    for j in range(2):
        inst[f"s1_{j}"] = {"component": "mmi1x2"}
        conn[f"s0,o{2 + j}"] = f"s1_{j},o1"
        for m in range(2):
            inst[f"s2_{2 * j + m}"] = {"component": "mmi1x2"}
            conn[f"s1_{j},o{2 + m}"] = f"s2_{2 * j + m},o1"
    ports = {"laser": "laser_cpl,o2"}
    for i, k in enumerate(LANE_OF):
        inst |= {f"wg{k}": {"component": "waveguide", "settings": {"length": LANE_LEN}},
                 f"rm{k}": {"component": "ring_mod", "settings": {"gap": gap}},
                 f"cpl{k}": {"component": coupler}}
        conn |= {f"s2_{i // 2},o{2 + i % 2}": f"wg{k},o1", f"wg{k},o2": f"rm{k},o2", f"rm{k},o1": f"cpl{k},o1"}
        ports[f"tx{k}"] = f"cpl{k},o2"
    return {"instances": inst, "connections": conn, "ports": ports}


def circuit(coupler="ssc", gap=GAP):
    return sax.circuit(netlist(coupler, gap), models=MODELS)[0]


def transmission(tx, k, V, P, phase0=0.0, wl=WL):
    """laser -> tx{k} power transmission."""
    wl = wl + 0 * jnp.asarray(P)  # broadcast over heater sweeps
    S = tx(wl=wl, **{f"rm{k}": {"V": V, "P": P, "phase0": phase0}})
    return jnp.abs(S["laser", f"tx{k}"]) ** 2


def pam4(tx, k=0, gap=GAP, V_bias=0.0, swing=2.0, phase0=0.0, P_max=45e-3, n_P=1801, P_laser_dbm=20.0):
    """Heater lock (grid: max OMA with ER >= ER_MIN, else max OMA), 4 equal voltage steps from V_bias over swing. Returns dict of figures."""
    Vs = V_bias + swing * jnp.linspace(0, 1, 4)
    Ps = jnp.linspace(0, P_max, n_P)
    lo, hi = (transmission(tx, k, Vs[i], Ps, phase0) for i in (0, -1))
    oma, er = jnp.abs(hi - lo), 10 * jnp.abs(jnp.log10(hi / lo))
    ok = er >= ER_MIN
    P = Ps[jnp.argmax(jnp.where(ok, oma, 0) if ok.any() else oma)]
    T = np.sort([float(transmission(tx, k, v, P, phase0)) for v in Vs])
    p_mw = 10 ** (P_laser_dbm / 10) * T
    d = np.diff(T)
    Vm = V_bias + swing / 2
    return {
        "P_heater_mW": float(P) * 1e3,
        "levels_dBm": 10 * np.log10(p_mw),
        "avg_dBm": 10 * np.log10(p_mw.mean()),
        "OMA_dBm": 10 * np.log10(p_mw[-1] - p_mw[0]),
        "ER_dB": 10 * np.log10(T[-1] / T[0]),
        "RLM": 3 * d.min() / (T[-1] - T[0]),
        "f3dB_GHz": float(bandwidth(Vm, detuning(Vm, P, phase0=phase0), gap=gap)[0]) / 1e9,
    }


def line(name, r):
    print(f"{name}: heater {r['P_heater_mW']:.1f} mW, avg {r['avg_dBm']:.1f} dBm, OMA {r['OMA_dBm']:.1f} dBm, "
          f"ER {r['ER_dB']:.1f} dB, RLM {r['RLM']:.2f}, f3dB {r['f3dB_GHz']:.0f} GHz")


if __name__ == "__main__":
    if sys.argv[1:] == ["gaps"]:
        for g in (0.24, 0.25, 0.26, 0.27, 0.28, 0.29, 0.30, 0.31):
            line(f"gap {g * 1e3:.0f} nm, k2 {float(kappa2(g)):.3f}, Q_L {float(q_loaded(1.0, gap=g)):.0f}", pam4(circuit(gap=g), gap=g))
        sys.exit()
    coupler = sys.argv[1] if len(sys.argv) > 1 else "ssc"
    tx = circuit(coupler)
    _, f_rc, C = bandwidth()
    print(f"Q_L {float(q_loaded(1.0)):.0f}, RC {f_rc / 1e9:.0f} GHz, C {C * 1e15:.0f} fF")
    phase0 = np.random.default_rng(0).uniform(0, 2 * np.pi, N)  # fab ring detuning
    for k in range(N):
        line(f"tx{k}", pam4(tx, k, phase0=phase0[k]))
