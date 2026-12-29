"""Shared drawing helpers: racetrack bands, rays, vias, wires, waveguides, placement."""
import numpy as np
import gdsfactory as gf

import pdk  # noqa: F401  activates PDK


def arc(c, r0, r1, a0, a1, layer, dx=0.0, da=2.0):
    """Annular sector r0..r1, angles a0..a1 [deg], ccw, shifted dx."""
    a = np.radians(np.linspace(a0, a1, max(int(abs(a1 - a0) / da), 2) + 1))
    pts = np.r_[np.c_[r1 * np.cos(a), r1 * np.sin(a)], np.c_[r0 * np.cos(a[::-1]), r0 * np.sin(a[::-1])]]
    c.add_polygon(pts + [dx, 0], layer=layer)


def band(c, r0, r1, a0, a1, layer, lc=0.0):
    """Racetrack sector (bends r0..r1 at x=+-lc/2, straights length lc at top/bottom), angles a0..a1 [deg] from center.
    Straight at 90 (top) / 270 (bottom) included when inside the span."""
    h, full = lc / 2, a1 - a0 >= 360
    edges = [-270, -90, 90, 270, 450, 630]
    for e0, e1 in zip(edges[:-1], edges[1:]):
        lo, hi = max(a0, e0), min(a1, e1)
        if lo < hi:
            arc(c, r0, r1, lo, hi, layer, h if e0 % 360 == 270 else -h)
        if lc and (a0 < e1 < a1 or (full and e1 == a1)):
            y0, y1 = (r0, r1) if e1 % 360 == 90 else (-r1, -r0)
            c.add_polygon([(-h, y0), (h, y0), (h, y1), (-h, y1)], layer=layer)


def shift(a, lc):
    """x shift of the bend containing angle a; 0 on the top/bottom straight centers."""
    ca = np.cos(np.radians(a))
    return 0.0 if abs(ca) < 1e-9 else np.sign(ca) * lc / 2


def ray(c, r0, r1, a, w, layer, lc=0.0):
    """Radial bar r0..r1 at angle a [deg], width w, on racetrack."""
    u, n = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]), np.array([-np.sin(np.radians(a)), np.cos(np.radians(a))])
    c.add_polygon(np.array([r0 * u - w / 2 * n, r1 * u - w / 2 * n, r1 * u + w / 2 * n, r0 * u + w / 2 * n]) + [shift(a, lc), 0], layer=layer)


def sq(c, xy, s, layer):
    x, y = xy
    c.add_polygon([(x - s / 2, y - s / 2), (x + s / 2, y - s / 2), (x + s / 2, y + s / 2), (x - s / 2, y + s / 2)], layer=layer)


def polar(r, a, lc=0.0):
    return r * np.cos(np.radians(a)) + shift(a, lc), r * np.sin(np.radians(a))


def wire(c, pts, layer="M3", width=3.0):
    """Manhattan metal wire through pts."""
    return c << gf.path.extrude(gf.Path(pts), layer=layer, width=width)


def wg(c, pts, xs="strip", radius=10.0):
    """Waveguide through pts (straight if 2 pts, else euler-smoothed corners)."""
    p = gf.Path(pts) if len(pts) == 2 else gf.path.smooth(np.asarray(pts, float), radius=radius)
    return c << gf.path.extrude(p, cross_section=xs)


def place(c, comp, port, xy, orientation):
    """Add comp so its port sits at xy, facing orientation [deg]."""
    ref = c << comp
    p = comp.ports[port]
    ref.connect(port, gf.Port("_", center=xy, width=p.width, orientation=(orientation + 180) % 360, layer=p.layer), allow_type_mismatch=True)
    return ref
