# Luminescent (Lumi FDTD)

GPU-accelerated, fully differentiable FDTD for simulation and inverse design of photonics and RF.

- Topology optimization with minimum feature size constraints
- Bundled mode, thermal and charge transport solvers
- Python frontend, with gdsfactory, `.gds`, `.stl` and `.step` geometry

## Install

```sh
pip install -U "luminescent[gf,app]"
```

Jobs run for free within size and runtime limits.

## Example chip: 8x200G PAM4 transmitter

[`chips/pam4`](chips/pam4) is a 1310 nm silicon photonic DR8 transmitter design: one CW laser, a 1x8 MMI splitter tree and 8 ring modulators, with edge or grating couplers. Ring, PN junction and heater models are calibrated on Lumi FDTD, charge, mode and thermal simulations.

| Folder | Contents |
| --- | --- |
| [`components`](chips/pam4/components) | Device cells and simulations |
| [`circuits`](chips/pam4/circuits) | SAX compact models, Tx circuit, [schematic](chips/pam4/circuits/tx/schematic/pam4_tx.svg) |
| [`layouts`](chips/pam4/layouts) | Full-chip layout script and GDS |
| [`pdk`](chips/pam4/pdk) | Layer stack and constants |

Simulated per lane (2 V swing, 20 dBm laser, edge couplers): OMA 1.5 dBm, extinction ratio 3.6 dB or better, electro-optic bandwidth about 55 GHz. These are model results, not measurements.

```sh
pip install sax
python3 chips/pam4/circuits/tx/tx.py       # circuit results per lane
python3 chips/pam4/layouts/pam4_tx.py      # write GDS
```

## Links

[Docs and examples](https://docs.luminescentai.com) · [Issues](https://github.com/paulxshen/Luminescent.jl/issues) · paul@luminescentai.com
