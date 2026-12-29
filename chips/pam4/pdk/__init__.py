"""PAM4 Tx PDK: SOI 220/90 nm, O-band (1310 nm), gpdk layer map + own stack, xsections, constants.
Matches components/{ring,pn,heater} sims (rib 400 nm, TiN heater 1.5 um over core)."""
import gdsfactory as gf
from gdsfactory.gpdk import LAYER, get_generic_pdk
from gdsfactory.technology import LayerLevel, LayerStack, LogicalLayer

# %% constants
WL = 1.31  # um, O-band, all lanes same wl (DR8-style parallel fibers)
GBD = 106.25  # GBd PAM4 -> 212.5 Gb/s raw (200G + FEC)
N_LANES = 8
# on-chip FAU (9 ch): pos 0 laser in (PM, from ELSFP-type laser module), pos 1..8 Tx (SMF).
# In-box shuffle: FAU Tx 1..8 -> faceplate MPO-16 DR8 fibers 1..8 (Tx); MPO 9..16 = Rx (not this IP).
FIBER_PITCH = 250.0
LASER_FIBER = 0
TX_FIBERS = tuple(range(1, N_LANES + 1))  # lane k -> FAU pos k + 1 -> MPO-16 fiber k + 1
BUMP_PITCH, BUMP_D = 100.0, 50.0  # Cu pillar flip-chip to driver/serdes

P_TOP, N_BOT = (21, 1), (20, 1)  # Z junction in the ring core: shallow p over deep n (not in gpdk)

# heights [um], z=0 at BOX top
H_CORE, H_SLAB = 0.22, 0.09
H_BOX, H_CLAD = 2.0, 1.5
Z_HEATER, H_HEATER = H_CORE + H_CLAD, 0.12
Z_M1, H_M1 = 1.0, 0.5
Z_M2, H_M2 = 2.2, 0.7
Z_M3, H_M3 = 3.5, 2.0


# %% layer stack
def _level(layer, zmin, thickness, material, order=1):
    return LayerLevel(layer=LogicalLayer(layer=layer), zmin=zmin, thickness=thickness, material=material, mesh_order=order)


def layer_stack() -> LayerStack:
    return LayerStack(layers={
        "core": _level(LAYER.WG, 0, H_CORE, "Si"),
        "slab": _level(LAYER.SLAB90, 0, H_SLAB, "Si", 2),
        "heater": _level(LAYER.HEATER, Z_HEATER, H_HEATER, "TiN"),
        "viac": _level(LAYER.VIAC, H_SLAB, Z_M1 - H_SLAB, "W"),
        "m1": _level(LAYER.M1, Z_M1, H_M1, "Al"),
        "via1": _level(LAYER.VIA1, Z_M1 + H_M1, Z_M2 - Z_M1 - H_M1, "W"),
        "m2": _level(LAYER.M2, Z_M2, H_M2, "Al"),
        "via2": _level(LAYER.VIA2, Z_M2 + H_M2, Z_M3 - Z_M2 - H_M2, "W"),
        "m3": _level(LAYER.M3, Z_M3, H_M3, "Al"),
    })


# %% cross sections
def strip(width=0.4, **kw):
    return gf.cross_section.strip(width=width, radius=10, **kw)


def rib(width=0.4, **kw):
    return gf.cross_section.rib(width=width, radius=10, cladding_offsets=(2,), **kw)


def metal(width=5.0, layer="M2", **kw):
    return gf.cross_section.metal1(width=width, layer=layer, **kw)


# %% pdk
PDK = gf.Pdk(
    name="pam4",
    base_pdks=[get_generic_pdk()],
    layers=LAYER,
    layer_stack=layer_stack(),
    layer_views=get_generic_pdk().layer_views,
    cross_sections={"strip": strip, "rib": rib, "metal": metal},
)
PDK.activate()
