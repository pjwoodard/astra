"""Calculate the astra_lora RF networks. Needs numpy. Run: python3 rf_match.py

Change the values below to the parts you fitted, then compare with the network
analyzer. Parts are lossy (inductor Q 45 at 915 MHz, 0.15 ohm and 0.3 nH in each
capacitor). The board itself is left out, so measured results will differ.
"""
import numpy as np

n, p = 1e-9, 1e-12
F0 = 915e6
# Transmit, in order from the chip (R30 is 0R, C23 is not fitted)
L21, L23, C24, C25, C26, L24, C27 = 47*n, 3.0*n, 2.4*p, 7.5*p, 47*p, 6.8*n, 2.4*p
# Antenna side of the switch
C28, C29, L25, C30 = 47*p, 2.2*p, 8.2*n, 2.2*p
# Receive (C33 is not fitted)
C31, L27, C32 = 3.3*p, 13*n, 2.7*p
# Targets. Transmit: between Semtech's load-pull for the SX1261 (11.7 + j4.8, AN1200.40)
# and ST's for the 22 dBm amplifier in the STM32WL (10.7 + j7.2, AN5457 table 8).
# Receive: Semtech's best source impedance (AN1200.40, section 4).
Z_TX, Z_RX = 11 + 6.5j, 74 + 134j


def ind(L, f): return 2j*np.pi*f*L + 2*np.pi*F0*L/45*np.sqrt(f/F0)
def cap(C, f): return 0.15 + 2j*np.pi*f*0.3*n + 1/(2j*np.pi*f*C)
def series(z): return np.array([[1, z], [0, 1]], complex)
def shunt(z): return np.array([[1, 0], [1/z, 1]], complex)
def par(a, b): return a*b/(a + b)


def transmit(f):
    m = shunt(ind(L21, f) + cap(47*p, f)) @ series(par(ind(L23, f), cap(C24, f))) @ shunt(cap(C25, f))
    m = m @ series(cap(C26, f) + ind(L24, f)) @ shunt(cap(C27, f))
    return m @ series(cap(C28, f)) @ shunt(cap(C29, f)) @ series(ind(L25, f)) @ shunt(cap(C30, f))


def z_in(m): return (m[0, 0]*50 + m[0, 1])/(m[1, 0]*50 + m[1, 1])
def loss(m): return 10*np.log10(abs(m[1, 0]*50 + m[1, 1])**2*z_in(m).real/50)
def mismatch(z, target): return -10*np.log10(1 - abs((z - target)/(z + np.conj(target)))**2)


def rejection(f):  # against a source matched at the target impedance
    m, zs = transmit(f), np.conj(Z_TX)
    return 10*np.log10(abs(m[0, 0]*50 + m[0, 1] + zs*(m[1, 0]*50 + m[1, 1]))**2/(4*zs.real*50))


def receive(f): return par(ind(L27, f), 50 + cap(C31, f) + cap(C32, f))


if __name__ == "__main__":
    for f in (902e6, F0, 928e6):
        m = transmit(f)
        print(f"{f/1e6:.0f} MHz  chip sees {z_in(m):.1f} ohm, network loss {loss(m):.2f} dB, "
              f"mismatch {mismatch(z_in(m), Z_TX):.2f} dB | receive {receive(f):.0f} ohm, "
              f"mismatch {mismatch(receive(f), Z_RX):.2f} dB")
    print("Harmonics rejected by, dB:", {k: round(float(rejection(k*F0))) for k in (2, 3, 4, 5)})
