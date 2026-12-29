# %% [markdown]
# TiN heater over the rib racetrack (open between the leads at 120..150 deg, as cell.py): THERMAL -> core dT per mW (thermal bias / resonance tuning).

# %% parameters
import sys
import gdsfactory as gf
from gdsfactory.technology import LogicalLayer, LayerLevel, LayerStack
import luminescent as lumi

sys.path.insert(0, "../..")
from components.draw import band  # as ring/cell.py

path = "runs/heater"

r, lc = 10.0, 4.0  # as ring.py
ah1, ah2 = 150, 120  # lead angles [deg], as ring/cell.py
w_wg, h_core, h_slab = 0.4, 0.22, 0.09
w_slab = 4.0  # slab annulus width
w_heater, h_heater = 1.0, 0.12
h_box, h_clad, h_sub, h_air = 2, 1.5, 5, 1
margin = 10
power = 0.005  # [W]

# %% geometry
materials = {**lumi.MATERIALS, "TiN": lumi.material(n=2, k=29)}
WG, SLAB, HEATER, CHIP = (1, 0), (2, 0), (3, 0), (4, 0)
layer_stack = LayerStack(layers={
    "core": LayerLevel(layer=LogicalLayer(layer=WG), thickness=h_core, zmin=0, material="Si", mesh_order=1),
    "slab": LayerLevel(layer=LogicalLayer(layer=SLAB), thickness=h_slab, zmin=0, material="Si", mesh_order=1),
    "heater": LayerLevel(layer=LogicalLayer(layer=HEATER), thickness=h_heater, zmin=h_core + h_clad, material="TiN", mesh_order=1),
    "clad": LayerLevel(layer=LogicalLayer(layer=CHIP), thickness=h_core + h_clad, zmin=0, material="SiO2", mesh_order=2),
    "box": LayerLevel(layer=LogicalLayer(layer=CHIP), thickness=h_box, zmin=-h_box, material="SiO2", mesh_order=2),
    "sub": LayerLevel(layer=LogicalLayer(layer=CHIP), thickness=h_sub, zmin=-h_box - h_sub, material="Si", mesh_order=2),
})

c = gf.Component()
band(c, r - w_wg / 2, r + w_wg / 2, -90, 270, WG, lc)
band(c, r - w_slab / 2, r + w_slab / 2, -90, 270, SLAB, lc)
band(c, r - w_heater / 2, r + w_heater / 2, ah1, ah2 + 360, HEATER, lc)
L = r + lc / 2 + margin
c.add_polygon([(-L, -L), (L, -L), (L, L), (-L, L)], layer=CHIP)
c.flatten()

zmin, zmax = -h_box - h_sub, h_core + h_clad + h_heater + h_air
bbox = [[-L, -L, zmin], [L, L, zmax]]
lumi.gf_mesh(path, c, layer_stack, materials, zmin, zmax)

# %% setup
lumi.setup(
    path=path,
    sources=[],
    monitors=[],
    frames=[],
    materials=materials,
    background="air",
    length_unit=1e-6,
    solvers=[
        lumi.THERMAL(
            bbox=bbox,
            sources=[lumi.heater("heater", power)],
            boundaries=[[None, None], [None, None], [lumi.isothermal(300), None]],
            dx={"Si": 0.25, "SiO2": 0.25, "TiN": 0.1},
        )
    ],
)
