"""Calculate the astra_lora RF networks. Needs numpy. Run: python3 rf_match.py

The values are Semtech's, from the LR2021 module e788v01a. Change them to see what
each part does, or to the parts you fitted, and compare with a network analyzer.
Parts are lossy (inductor Q below, 0.2 ohm and 0.25 nH in each capacitor). The board
and the chip are left out, so measured results will differ.
"""
import numpy as np

n, p = 1e-9, 1e-12
# feed L and C, series L and C, shunt C, trap L and C, shunt C, low-pass L, shunt C, shunt L
BANDS = {
    "915 MHz": (915e6, 25, (12*n, 47*p, 4.7*n, 22*p, 7.5*p, 3.9*n, 1.8*p, 3.9*p, 7.5*n, 1.8*p, 22*n)),
    "2445 MHz": (2445e6, 40, (18*n, 47*p, 1.5*n, 6.8*p, 2.7*p, 1.6*n, 1.1*p, 1.2*p, 1.1*n, 2.0*p, None)),
}


def ind(L, f, f0, q): return 2j*np.pi*f*L + 2*np.pi*f0*L/q*np.sqrt(f/f0)
def cap(C, f): return 0.2 + 2j*np.pi*f*0.25*n + 1/(2j*np.pi*f*C)
def series(z): return np.array([[1, z], [0, 1]], complex)
def shunt(z): return np.array([[1, 0], [1/z, 1]], complex)
def par(a, b): return a*b/(a + b)


def transmit(f, f0, q, v):
    Lf, Cf, Ls, Cs, C1, Lt, Ct, C2, L2, C3, Lg = v
    i = lambda L: ind(L, f, f0, q)
    m = shunt(i(Lf) + cap(Cf, f)) @ series(i(Ls) + cap(Cs, f)) @ shunt(cap(C1, f))
    m = m @ series(par(i(Lt), cap(Ct, f))) @ shunt(cap(C2, f)) @ series(i(L2)) @ shunt(cap(C3, f))
    return m @ shunt(i(Lg)) if Lg else m


def z_in(m): return (m[0, 0]*50 + m[0, 1])/(m[1, 0]*50 + m[1, 1])
def volts(m): return 20*np.log10(abs(50/(m[0, 0]*50 + m[0, 1])))
def loss(m): return 10*np.log10(abs(m[1, 0]*50 + m[1, 1])**2*z_in(m).real/50)


for name, (f0, q, v) in BANDS.items():
    m = transmit(f0, f0, q, v)
    z = z_in(m)
    print(f"{name}: amplifier sees {z.real:.1f} {z.imag:+.1f}j ohm, loss {loss(m):.1f} dB")
    print("  harmonic voltage at the antenna, relative to the fundamental: " + ", ".join(
        f"{k}x {volts(transmit(k*f0, f0, q, v)) - volts(m):.0f} dB" for k in (2, 3, 4, 5)))
