"""SAX compact models, calibrated on components/*/runs (lumi FDTD/CHARGE/THERMAL), 1310 nm.
race_g160..250 (nres 6): fit_ring.py -> kappa2(gap); race_*_n10: round-trip a (nres 6 adds grid loss: 0.961). ng: pn.py MODE, dispersion on.
pn: neff(V), loss(V) [dB/um], C(V) [F/um], forward I(V) -> series R. heater: core dT 13.1 K @ 5 mW."""
import jax.numpy as jnp
import sax

WL = 1.31

# %% pn.py (CHARGE+MODE), Z junction (ov 0.16, p 3e18, n 4e18), reverse bias V>0 on n contact
PN_V = jnp.array([0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
PN_NEFF = jnp.array([2.686219, 2.686296, 2.686360, 2.686414, 2.686464, 2.686512, 2.686557])
PN_LOSS = jnp.array([5.149e-03, 4.970e-03, 4.820e-03, 4.685e-03, 4.559e-03, 4.443e-03, 4.334e-03])  # dB/um
PN_C = jnp.array([1.21e-15, 1.12e-15, 9.85e-16, 9.06e-16, 8.48e-16, 7.90e-16, 7.61e-16])  # F/um
PN_RL = 502.0  # ohm*um, forward dV/dI (-1.0..-1.2 V, pn:fwd=True)

# %% ring.py fits, heater.py
NG = 3.99
A_RT = 0.985  # field round-trip, undoped (Q_i ~44k)
PHI_G160, G_DECAY = 1.051, 0.1386  # coupling phase, kappa^2 = sin^2 phi: 0.745/0.570/0.400/0.269 @ 160/190/220/250 nm; extrapolated beyond 250
DT_DP = 2.62e3  # K/W core
DNDT = 1.8e-4  # /K, Si (neff ~ n for confined mode)


def _interp(V, y):
    return jnp.interp(V, PN_V, y)


def kappa2(gap):
    return jnp.sin(PHI_G160 * jnp.exp(-(gap - 0.16) / G_DECAY)) ** 2


# %% models (ports o1 in/wg side, o2 out/fiber side)


def ring_mod(wl=WL, V=0.0, P=0.0, radius=10.0, lc=4.0, gap=0.29, doped_fraction=0.72, phase0=0.0) -> sax.SDict:
    """All-pass PN racetrack. V reverse bias [V], P heater power [W], phase0 fab offset [rad]."""
    L = 2 * jnp.pi * radius + 2 * lc
    n0 = PN_NEFF[0]
    dn = doped_fraction * (_interp(V, PN_NEFF) - n0) + DNDT * DT_DP * P
    neff = n0 - (NG - n0) * (wl - WL) / WL + dn
    a = A_RT * 10 ** (-doped_fraction * L * _interp(V, PN_LOSS) / 20)
    r = jnp.sqrt(1 - kappa2(gap))
    e = a * jnp.exp(1j * (2 * jnp.pi * neff * L / wl + phase0))
    return sax.reciprocal({("o1", "o2"): (r - e) / (1 - r * e)})


def waveguide(wl=WL, length=1000.0, neff=2.55, ng=4.2, loss=1.5) -> sax.SDict:
    """Strip 400 nm; length [um], loss [dB/cm]."""
    n = neff - (ng - neff) * (wl - WL) / WL
    return sax.reciprocal({("o1", "o2"): 10 ** (-loss * length * 1e-4 / 20) * jnp.exp(2j * jnp.pi * n * length / wl)})


def mmi1x2(wl=WL, loss=0.2) -> sax.SDict:
    """Ideal 3 dB MMI, excess loss [dB]."""
    t = 10 ** (-loss / 20) / jnp.sqrt(2)
    return sax.reciprocal({("o1", "o2"): t, ("o1", "o3"): t})


def ssc(wl=WL, loss=1.5) -> sax.SDict:
    """Edge coupler to SMF/PM fiber, broadband."""
    return sax.reciprocal({("o1", "o2"): 10 ** (-loss / 20) + 0 * wl})


def gc(wl=WL, loss=3.0, wl0=WL, bw1=0.03) -> sax.SDict:
    """Grating coupler; bw1 = 1 dB bandwidth [um]."""
    db = loss + (2 * (wl - wl0) / bw1) ** 2
    return sax.reciprocal({("o1", "o2"): 10 ** (-db / 20)})


MODELS = {"ring_mod": ring_mod, "waveguide": waveguide, "mmi1x2": mmi1x2, "ssc": ssc, "gc": gc}


# %% electro-optic figures


def q_loaded(V=0.0, radius=10.0, lc=4.0, gap=0.29, doped_fraction=0.72, wl=WL):
    L = 2 * jnp.pi * radius + 2 * lc
    a = A_RT * 10 ** (-doped_fraction * L * _interp(V, PN_LOSS) / 20)
    ra = jnp.sqrt(1 - kappa2(gap)) * a
    return jnp.pi * NG * L * jnp.sqrt(ra) / (wl * (1 - ra))


def bandwidth(V=1.0, detuning=0.0, radius=10.0, lc=4.0, gap=0.29, doped_fraction=0.72, C_pad=20e-15, R_s=10.0, wl=WL):
    """Small-signal EO f3dB [Hz] vs DC, and RC alone, C. detuning: round-trip phase from resonance [rad].
    Ring: (s + 2 gl) / ((s + g)^2 + D^2), amplitude rates g = ge (bus) + gl (loss): off resonance it peaks and widens.
    RC: junction + bump/pad C, driver R_s + junction R."""
    L = 2 * jnp.pi * radius + 2 * lc
    Ld = doped_fraction * L
    rate = 299792458 / NG / (L * 1e-6)  # round trips / s
    ge = -0.5 * jnp.log(1 - kappa2(gap)) * rate
    gl = -jnp.log(A_RT * 10 ** (-Ld * _interp(V, PN_LOSS) / 20)) * rate
    g, D = ge + gl, detuning * rate
    C = _interp(V, PN_C) * Ld + C_pad
    f_rc = 1 / (2 * jnp.pi * (R_s + PN_RL / Ld) * C)
    f = jnp.linspace(0, 200e9, 2001)
    s = 2j * jnp.pi * f
    H = jnp.abs((s + 2 * gl) / ((s + g) ** 2 + D**2) / (1 + 1j * f / f_rc))
    return f[jnp.argmax(H < H[0] / jnp.sqrt(2))], f_rc, C


def detuning(V=0.0, P=0.0, radius=10.0, lc=4.0, doped_fraction=0.72, phase0=0.0, wl=WL):
    """Round-trip phase from the nearest resonance [rad]."""
    L = 2 * jnp.pi * radius + 2 * lc
    dn = doped_fraction * (_interp(V, PN_NEFF) - PN_NEFF[0]) + DNDT * DT_DP * P
    ph = 2 * jnp.pi * (PN_NEFF[0] - (NG - PN_NEFF[0]) * (wl - WL) / WL + dn) * L / wl + phase0
    return (ph + jnp.pi) % (2 * jnp.pi) - jnp.pi
