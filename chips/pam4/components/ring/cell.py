"""Ring modulator cells: ring_mod, ring_mod_fc (+ flip-chip bumps).
PN = ../pn/pn.py (lateral, p inside), heater = ../heater/heater.py (TiN over core), ring/gap = ring.py."""
import numpy as np
import gdsfactory as gf

from components.bump.cell import bump
from components.draw import band, polar, ray, sq, wg, wire
from pdk import BUMP_D, N_BOT, P_TOP

LEADS = {"h1": 150, "h2": 120, "g": 90, "s": 60}  # lead angles [deg]; doping gap south (bus), heater gap 120..150


@gf.cell
def ring_mod(radius=10.0, lc=4.0, width=0.4, gap=0.29, ov=0.16, w_p1=0.3, w_clear=0.8, w_pad=1.0, w_heater=1.0, span=(-45, 225), r_lead=None) -> gf.Component:
    """All-pass rib racetrack (bends radius, straights lc), PN (p in, n out, depletion; Z junction: p over n within +-ov of the core center), TiN heater.
    Bus south (y<0) along bottom straight, leads north. Ports: o1 (W), o2 (E) bus; h1, h2 heater, g (p), s (n) on M3, facing N."""
    c = gf.Component()
    r, w = radius, width
    r_lead = r_lead or r + 6
    a0, a1 = span
    # Si: core ring + slab + thick pads (inner p, outer n)
    rband = lambda r0, r1, b0, b1, layer: band(c, r0, r1, b0, b1, layer, lc)
    rband(r - w / 2, r + w / 2, -90, 270, "WG")
    r_pad = (r - w / 2 - w_clear - w_pad, r - w / 2 - w_clear), (r + w / 2 + w_clear, r + w / 2 + w_clear + w_pad)
    rband(2 * r - r_pad[1][1] - 0.5, r_pad[1][1] + 0.5, -90, 270, "SLAB90")
    for ri in r_pad:
        rband(*ri, a0, a1, "WG")
    # implants (pn.py): p | p over n | n across the core, p+/n+ from w_p1, p++/n++ on pads
    rband(r_pad[0][0], r - ov, a0, a1, "P")
    rband(r + ov, r_pad[1][1], a0, a1, "N")
    rband(r - ov, r + ov, a0, a1, P_TOP)
    rband(r - ov, r + ov, a0, a1, N_BOT)
    rband(r_pad[0][0], r - w / 2 - w_p1, a0, a1, "PP")
    rband(r + w / 2 + w_p1, r_pad[1][1], a0, a1, "NP")
    rband(*r_pad[0], a0, a1, "PPP")
    rband(*r_pad[1], a0, a1, "NPP")
    # contacts + M1 on pads
    rc = [np.mean(ri) for ri in r_pad]
    for rci in rc:
        rband(rci - 0.25, rci + 0.25, a0 + 3, a1 - 3, "VIAC")
        rband(rci - 0.5, rci + 0.5, a0, a1, "M1")
    # heater: TiN over core, gap between h lead angles
    ah1, ah2 = LEADS["h1"], LEADS["h2"]
    rband(r - w_heater / 2, r + w_heater / 2, ah1, ah2 + 360, "HEATER")
    # leads to r_lead, then via stack to M3
    for a in (ah1, ah2):
        sq(c, polar(r, a, lc), 2, "HEATER")
        sq(c, polar(r, a, lc), 1, "VIA1")
        ray(c, r, r_lead, a, 1.5, "M2", lc)
    sq(c, polar(rc[0], LEADS["g"], lc), 1, "VIA1")
    ray(c, rc[0], r_lead, LEADS["g"], 1.5, "M2", lc)
    ray(c, rc[1], r_lead, LEADS["s"], 1.5, "M1", lc)
    sq(c, polar(r_lead, LEADS["s"], lc), 1, "VIA1")
    for name, a in LEADS.items():
        xy = polar(r_lead, a, lc)
        sq(c, xy, 2.5, "M2")
        sq(c, xy, 1.5, "VIA2")
        sq(c, xy, 3, "M3")
        c.add_port(name, center=xy, width=3, orientation=90, layer="M3", port_type="electrical")
    # bus: strip ends, rib (slab) at ring via 20 um slab tapers
    yb, xt, lt, ws = -(r + w + gap), r + lc / 2 + 5, 20, w + 4
    b = wg(c, [(-xt - lt, yb), (xt + lt, yb)])
    c.add_polygon([(-xt - lt, yb - w / 2), (-xt, yb - ws / 2), (xt, yb - ws / 2), (xt + lt, yb - w / 2),
                   (xt + lt, yb + w / 2), (xt, yb + ws / 2), (-xt, yb + ws / 2), (-xt - lt, yb + w / 2)], layer="SLAB90")
    c.add_port("o1", port=b.ports["o1"])
    c.add_port("o2", port=b.ports["o2"])
    L = 2 * np.pi * r + 2 * lc
    c.info.update(dict(radius=r, lc=lc, gap=gap, length=L, doped_fraction=((a1 - a0) / 360 * 2 * np.pi * r + lc) / L))  # top straight doped
    return c


BUMPS = {"h1": -150, "h2": -50, "g": 50, "s": 150}  # bump x [um] rel ring, row at y_bump; order = lead order, no crossings
LEVELS = {"h1": 24, "h2": 32, "g": 32, "s": 24}  # M3 jog heights; outer lead lower


@gf.cell
def ring_mod_fc(y_bump=80.0, **kw) -> gf.Component:
    """ring_mod + flip-chip bump row (H1 H2 G S) on M3. Ports: o1, o2, h1, h2, g, s (bump centers)."""
    c = gf.Component()
    rmc = ring_mod(**kw)
    rm = c << rmc
    for name, xb in BUMPS.items():
        x0, y0 = rm.ports[name].center
        wire(c, [(x0, y0), (x0, LEVELS[name]), (xb, LEVELS[name]), (xb, y_bump)], width=3 if name.startswith("h") else 5)
        b = c << bump()
        b.move((xb, y_bump))
        c.add_port(name, port=b.ports["e1"])
        c << gf.components.text(name.upper(), size=10, position=(xb, y_bump + BUMP_D / 2 + 10), justify="center", layer="TEXT")
    c.add_port("o1", port=rm.ports["o1"])
    c.add_port("o2", port=rm.ports["o2"])
    c.info.update(rmc.info.model_dump())
    return c
