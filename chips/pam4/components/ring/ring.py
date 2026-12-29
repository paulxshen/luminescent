# %% [markdown]
# All-pass rib racetrack, SOI 220/90, 1310 nm: FDTD through-port spectrum -> loaded Q, FSR, ER vs gap.
# Constant index at 1310 nm (plain names, length_unit set): ng and FSR lack material dispersion, about 5% in Si.
# Doping loss not included here (added in post from pn.py).

# %% parameters
import numpy as np
import gdsfactory as gf
from gdsfactory.technology import LogicalLayer, LayerLevel, LayerStack
import luminescent as lumi


wavelength = 1.31
wavelengths = np.linspace(1.29, 1.33, 801)

r = 10.0  # bend centerline radius
lc = globals().get("lc", 4.0)  # straight length (coupling side + opposite)
w_wg = 0.4
gap = globals().get("gap", 0.29)  # run.py may override, eg ring:gap=0.15
h_core, h_slab = 0.22, 0.09

nres = globals().get("nres", 6)
path = f"runs/race_g{round(gap * 1000)}" + (f"_n{nres}" if nres != 6 else "")
margin = 1
source_offset = 2
zmargin = 1

# %% geometry
WG, SLAB = (1, 0), (2, 0)
layer_stack = LayerStack(layers={
    "core": LayerLevel(layer=LogicalLayer(layer=WG), thickness=h_core, zmin=0, material="Si", mesh_order=1),
    "slab": LayerLevel(layer=LogicalLayer(layer=SLAB), thickness=h_slab, zmin=0, material="Si", mesh_order=2),
})

c = gf.Component()
race = gf.path.straight(lc) + gf.path.arc(r, 180) + gf.path.straight(lc) + gf.path.arc(r, 180)  # from bottom straight, ccw
rt = c << gf.path.extrude(race, layer=WG, width=w_wg)
rt.move((-lc / 2, -r))
l = 2 * r + lc + 2 * margin + w_wg
y_bus = r + w_wg + gap
s = c << gf.components.straight(length=l + source_offset, width=w_wg)
s.move((-l / 2 - source_offset, y_bus))
c.add_port("o1", center=(-l / 2, y_bus), width=w_wg, orientation=180, layer=WG)
c.add_port("o2", port=s.ports["o2"])
x0, x1 = -l / 2 - source_offset, l / 2
y0, y1 = -r - w_wg / 2 - margin, y_bus + w_wg / 2 + margin
c.add_polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer=SLAB)
c.flatten()

zmin, zmax = -zmargin, h_core + zmargin
bbox = [[x0, y0, zmin], [x1, y1, zmax]]
lumi.gf_mesh(path, c, layer_stack, lumi.MATERIALS, zmin, zmax)

# %% sources and monitors
w_port = w_wg + 2 * margin
frames = [lumi.plane_frame("mode", wls_mode_solver=[wavelength], start=[-w_port / 2, zmin], stop=[w_port / 2, zmax], boundaries=["PML", "PML"], nmodes=1),
    lumi.points_frame("trace", points=[[0, 0]], time_domain=True),  # ringdown for harminv Q
]
sources = [lumi.gf_source("o1", c, layer_stack, source_offset, frame="mode", wl=wavelength, bandwidth=wavelength / 8)]
monitors = [
    lumi.gf_monitor("o1", c, layer_stack, frame="mode"),
    lumi.gf_monitor("o2", c, layer_stack, frame="mode"),
    lumi.gf_monitor("o1", c, layer_stack, frame="trace", name="u1"),
]

# %% setup
lumi.setup(
    path=path,
    wl=wavelength,
    wls=wavelengths,
    materials=lumi.MATERIALS,
    background="SiO2",
    length_unit=1e-6,
    frames=frames,
    sources=sources,
    monitors=monitors,
    nres=nres,
    subpixel_smoothing=1,
    views=[lumi.view("Hz", z=h_core / 2)],
    solvers=[lumi.MODE(), lumi.FDTD(bbox=bbox, boundaries=["PML", "PML", "PML"], courant=0.95, tmax=15000, shot_every=100, shutoff=0.001)],
)
