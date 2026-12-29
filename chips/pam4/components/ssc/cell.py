"""Edge coupler (o1: waveguide side, o2: fiber side)."""
import gdsfactory as gf

import pdk  # noqa: F401  activates PDK


@gf.cell
def ssc(length=200.0, w_tip=0.18, width=0.4) -> gf.Component:
    """Inverse-taper edge coupler (spot-size converter) to SMF/PM fiber; tip at die facet."""
    return gf.components.taper(length=length, width1=width, width2=w_tip, cross_section="strip")
