"""Flip-chip Cu pillar landing."""
import gdsfactory as gf

from pdk import BUMP_D


@gf.cell
def bump(d=BUMP_D) -> gf.Component:
    """Cu pillar landing: M3 octagon-ish disc + pad opening."""
    c = gf.Component()
    c << gf.components.circle(radius=d / 2 + 5, layer="M3")
    c << gf.components.circle(radius=d / 2, layer="PADOPEN")
    c.add_port("e1", center=(0, 0), width=d, orientation=270, layer="M3", port_type="electrical")
    return c
