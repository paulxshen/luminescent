# %% [markdown]
# Ring PN cross section (lateral depletion), SOI 220/90, 1310 nm: CHARGE + MODE ->
# dneff(V), loss(V), C(V); forward points for series R. p inside ring, n outside.

# %% parameters
import numpy as np
import gdsfactory as gf
from gdsfactory.technology import LogicalLayer, LayerLevel, LayerStack
import luminescent as lumi

fwd = globals().get("fwd", False)  # run.py pn: reverse bias; pn:fwd=True: forward points
quick = globals().get("quick", "")  # variant name: 3 biases, own run folder, eg pn:quick="a",ov=0.12
path = "runs/pn" + "_fwd" * fwd + (f"_{quick}" if quick else "")

wavelength = 1.31
length = 2  # along x; uniform cross section
w_core, h_core, h_slab = 0.4, 0.22, 0.09
w_p1 = 0.3  # rib edge to p+/n+ (intermediate) edge
w_clear = 0.8  # rib edge to thick Si pad
w_pad, w_via, h_via = 1.0, 0.5, 0.5
margin, zmargin = 0.5, 1
x_cs = length / 2

# junction: Z shape: p over n across the core center |y| < ov (horizontal junction along the mode), plain p | n outside
ov = globals().get("ov", 0.16)  # half overlap; 0: plain lateral junction
N_p = globals().get("N_p", 3e18)  # p side and p top peak
N_n = globals().get("N_n", 4e18)  # n side and n bottom peak
d_p, d_n = globals().get("d_p", 0.05), globals().get("d_n", 0.17)  # implant depths in the overlap
straggle = globals().get("straggle", 0.04)
N_p1 = 1e19  # p+, n+ in slab
N_pp = 1e20  # p++, n++ pads

biases = [0, -0.8, -1.0, -1.2] if fwd else [0, 1, 2] if quick else [0, 0.5, 1, 1.5, 2, 2.5, 3]  # n contact; >0 reverse, <0 forward

# %% materials
# Si free-carrier fits at 1.3 um (Nedeljkovic 2011)
si = dict(lumi.MATERIALS["Si"])
si["charge"] = {**si["charge"], "dn": [[2.98e-22, 1.016], [1.25e-18, 0.835]], "dalpha": [[3.48e-22, 1.229], [1.02e-19, 1.089]]}
materials = {**lumi.MATERIALS, "Si": si, "metal": lumi.PEC()}

# %% geometry
WG, SLAB, VIAP, VIAN = (1, 0), (2, 0), (3, 0), (4, 0)
P, N, P1, N1, PP, NP, PT, NB = [(i, 0) for i in range(20, 28)]  # PT, NB: p top, n bottom
via = lambda layer: LayerLevel(layer=LogicalLayer(layer=layer), thickness=h_via, zmin=h_core, material="metal", mesh_order=1)
layer_stack = LayerStack(layers={
    "core": LayerLevel(layer=LogicalLayer(layer=WG), thickness=h_core, zmin=0, material="Si", mesh_order=1),
    "slab": LayerLevel(layer=LogicalLayer(layer=SLAB), thickness=h_slab, zmin=0, material="Si", mesh_order=2),
    "via_p": via(VIAP),
    "via_n": via(VIAN),
})

y_p1 = w_core / 2 + w_p1
y_pad = w_core / 2 + w_clear
y_end = y_pad + w_pad
c = gf.Component()
rect = lambda y0, y1, layer: c.add_polygon([(0, y0), (length, y0), (length, y1), (0, y1)], layer=layer)
rect(-w_core / 2, w_core / 2, WG)
rect(-y_end, -y_pad, WG)
rect(y_pad, y_end, WG)
rect(-y_end, y_end, SLAB)
rect(-y_end, -y_end + w_via, VIAP)
rect(y_end - w_via, y_end, VIAN)
rect(-y_end, -ov, P)
rect(ov, y_end, N)
if ov:
    rect(-ov, ov, PT)
    rect(-ov, ov, NB)
rect(-y_end, -y_p1, P1)
rect(y_p1, y_end, N1)
rect(-y_end, -y_pad, PP)
rect(y_pad, y_end, NP)
c.add_port("o1", center=(0.2, 0), width=w_core, orientation=180, layer=WG)
c.flatten()

zmin, zmax = -zmargin, h_core + h_via + zmargin
bbox = [[0, -y_end - margin, zmin], [length, y_end + margin, zmax]]
lumi.gf_mesh(path, c, layer_stack, materials, zmin, zmax)

# %% monitors
w_port = w_core + 1.4  # +-0.9 um: excludes thick p++/n++ pads (>=1.0), else MODE locks on a pad mode
frames = [lumi.plane_frame("wg_mode", start=[-w_port / 2, -zmargin], stop=[w_port / 2, h_core + zmargin], nmodes=1, modes="auto", wls_mode_solver=[1.30, wavelength, 1.32])]  # 3 wavelengths: ng
monitors = [lumi.gf_monitor("o1", c, layer_stack, frame="wg_mode")]

# %% setup
lumi.setup(
    path=path,
    wl=wavelength,
    materials=materials,
    background="SiO2",
    length_unit=1e-6,
    dispersion=True,  # ng
    frames=frames,
    sources=[],
    monitors=monitors,
    nres=8,
    solvers=[
        lumi.CHARGE(
            x=x_cs,
            bbox=[b[1:] for b in bbox],  # in-plane (y, z)
            implants=[
                lumi.implant(P, "p", N_p, lateral=0.02),
                lumi.implant(N, "n", N_n, lateral=0.02),
                *([lumi.implant(PT, "p", N_p, depth=d_p, straggle=straggle, lateral=0.02),
                   lumi.implant(NB, "n", N_n, depth=d_n, straggle=straggle, lateral=0.02)] if ov else []),
                lumi.implant(P1, "p", N_p1, lateral=0.02),
                lumi.implant(N1, "n", N_p1, lateral=0.02),
                lumi.implant(PP, "p", N_pp, depth=0.05, straggle=0.1),
                lumi.implant(NP, "n", N_pp, depth=0.05, straggle=0.1),
            ],
            contacts=[lumi.contact("via_p", 0), lumi.contact("via_n", biases)],
            dx={"Si": 0.01},
        ),
        lumi.MODE("wg_mode"),
    ],
)
