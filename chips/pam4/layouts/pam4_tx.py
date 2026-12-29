"""8x200G PAM4 Tx hard IP (DR8): 1 CW laser (PM fiber) -> 1x8 MMI tree -> 8 ring mods -> 8 Tx fibers.
FAU 9 ch: pos 0 laser, 1..8 Tx (-> MPO-16 DR8 Tx 1..8 via shuffle).
No test ports. Optical edge west (x=0), flip-chip bumps per lane. Variants: coupler="ssc" (edge, FAU) or "gc" (vertical FAU).
python3 pam4_tx.py -> pam4_tx_ssc.gds, pam4_tx_gc.gds"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gdsfactory as gf

from components.draw import place, wg
from components.gc.cell import gc
from components.ring.cell import ring_mod_fc
from components.ssc.cell import ssc
from pdk import FIBER_PITCH, LASER_FIBER, TX_FIBERS

COUPLERS = {"ssc": ssc, "gc": gc}
X_COUPLER = {"ssc": 200.0, "gc": 60.0}  # coupler waveguide port x (fiber/facet at x~0)
X_RING, X_TREE = 400.0, 1000.0  # ring bus west end, tree input
DX_U, DX_U0 = 30.0, 40.0  # U-turn x step, first offset past tree outputs


def y_fiber(i):
    """FAU position i y; laser (0) at bottom."""
    return i * FIBER_PITCH


@gf.cell
def pam4_tx(coupler="ssc", gap=0.29, margin=100.0) -> gf.Component:
    c = gf.Component()
    cpl, xc = COUPLERS[coupler](), X_COUPLER[coupler]

    # couplers on MPO positions (laser + Tx only)
    couplers = {i: place(c, cpl, "o1", (xc, y_fiber(i)), 0) for i in (LASER_FIBER, *TX_FIBERS)}

    # laser -> 1x8 tree (input W, outputs E)
    tree = gf.components.splitter_tree(noutputs=8, spacing=(90, 50), cross_section="strip")
    p_in = next(p for p in tree.ports if p.orientation == 180)
    t = place(c, tree, p_in.name, (X_TREE, y_fiber(LASER_FIBER)), 180)
    wg(c, [couplers[LASER_FIBER].ports["o1"].center, t.ports[p_in.name].center])
    outs = sorted((p for p in t.ports if p.orientation == 0), key=lambda p: p.center[1])
    x_out = max(p.center[0] for p in outs)

    # nested U-turns north, no crossings: lowest output -> outermost U -> top lane
    lane_of = [7, 6, 5, 4, 3, 2, 1, 0]  # tree output (ascending y) -> lane
    nest = [7, 6, 5, 4, 3, 2, 1, 0]
    for j, p in enumerate(outs):
        k = lane_of[j]
        y = y_fiber(TX_FIBERS[k])
        rm = place(c, ring_mod_fc(gap=gap), "o1", (X_RING, y), 180)
        xe = x_out + DX_U0 + DX_U * nest[j]
        (x0, y0), (x1, _) = p.center, rm.ports["o2"].center
        wg(c, [(x0, y0), (xe, y0), (xe, y), (x1, y)])
        wg(c, [rm.ports["o1"].center, couplers[TX_FIBERS[k]].ports["o1"].center])
        for e in ("h1", "h2", "g", "s"):
            c.add_port(f"L{k}_{e}", port=rm.ports[e])
        c.add_port(f"tx{k}", port=couplers[TX_FIBERS[k]].ports["o2"])
    c.add_port("laser", port=couplers[LASER_FIBER].ports["o2"])

    # hard IP boundary (abutment box), optical edge at x=0
    x1, y0, y1 = c.xmax + margin, c.ymin - margin, c.ymax + margin
    c.add_polygon([(0, y0), (x1, y0), (x1, y1), (0, y1)], layer="FLOORPLAN")
    c.info.update(dict(coupler=coupler, fau={"laser": LASER_FIBER, **{f"tx{k}": f for k, f in enumerate(TX_FIBERS)}}))
    return c


if __name__ == "__main__":
    here = Path(__file__).parent
    for v in ("ssc", "gc"):
        pam4_tx(v).write_gds(here / f"pam4_tx_{v}.gds")
