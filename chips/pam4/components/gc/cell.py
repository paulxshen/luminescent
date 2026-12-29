"""Grating coupler (o1: waveguide side, o2: fiber side)."""
import numpy as np
import gdsfactory as gf

from pdk import WL


@gf.cell
def gc(wl=WL, fiber_angle=8.0, neff=2.8, n_clad=1.45) -> gf.Component:
    """O-band TE focusing grating coupler, shallow etch; period from phase matching."""
    period = wl / (neff - n_clad * np.sin(np.radians(fiber_angle)))
    c = gf.components.grating_coupler_elliptical_trenches(
        wavelength=wl, fiber_angle=fiber_angle, neff=neff, ncladding=n_clad, grating_line_width=period / 2, cross_section="strip"
    )
    return c
