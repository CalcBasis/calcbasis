"""Independent working for every numeric task of the benchmark.

Only the standard library is used here, on purpose: nothing is imported from CalcBasis, so the
expected answers cannot inherit an error of the engine that is being tested. Each function returns
the answer in the unit of the task. For tasks taken from a published example, tasks.json holds the
printed answer and check_tasks.py confirms that the working below agrees with it.
"""

from math import exp, log, log10, pi, radians, sin, sqrt

LBF = 4.4482216152605  # N
INCH = 25.4  # mm
PSI = 6894.757293168  # Pa
G = 9.80665


def colebrook(re: float, rel_roughness: float) -> float:
    f = 0.02
    for _ in range(60):
        f = (-2 * log10(rel_roughness / 3.7 + 2.51 / (re * sqrt(f)))) ** -2
    return f


def n01():  # EN 1993-1-8 table 3.4: M20 8.8, A_s = 245 mm2
    shear = 0.6 * 800 * 245 / 1.25
    tension = 0.9 * 800 * 245 / 1.25
    return 50e3 / shear + 80e3 / (1.4 * tension)


def n02():  # AISC 360-22 J3.11a: tearout 1.2 lc t Fu, bearing 2.4 d t Fu, phi = 0.75
    clear = 1.25 - (13 / 16) / 2
    return 0.75 * min(1.2 * clear * 0.375 * 58, 2.4 * 0.75 * 0.375 * 58)


def n03():  # ISO 16047 torque and clamp force, N·mm to lbf·ft
    pitch, d2, mu_thread, mu_bearing, bearing = 1.75, 10.863, 0.12, 0.14, 15.05
    thread = 0.5 * (pitch + 1.154 * pi * mu_thread * d2) / (pi - mu_thread * pitch / d2)
    return 40e3 * (thread + mu_bearing * bearing / 2) / 1000 / (LBF * 0.3048)


def n04():  # AISC 360-22 J2.4: kds = 1 + 0.5 sin^1.5(theta)
    return 0.75 * 0.6 * 70 * (5 / 16 / sqrt(2)) * 8 * (1 + 0.5 * sin(radians(60)) ** 1.5)


def n05():  # ASME B31.3 304.1.2 eq. (3a), then corrosion allowance and 12.5 % mill tolerance
    pressure_design = 900 * 8.625 / (2 * (20000 + 900 * 0.4)) * INCH
    return (pressure_design + 1.5) / 0.875


def n06():  # Darcy-Weisbach with Colebrook
    d = 4.026 * INCH / 1000
    v = 150 * 3.785411784e-3 / 60 / (pi * d**2 / 4)
    f = colebrook(998.2 * v * d / 1.002e-3, 0.045e-3 / d)
    return f * 500 * 0.3048 / d * 998.2 * v**2 / 2 / 1000


def n07():  # Joukowsky, wave speed in an elastic pipe free to move lengthwise
    a = sqrt(2.19e9 / 998 / (1 + 2.19e9 * 0.300 / (207e9 * 0.008)))
    return 998 * a * 2.0 / 1e5


def n08():  # ASME VIII-1 UG-27(c)(1), corroded inside radius
    s = 20000 * PSI / 1e6
    return 2.0 * (750 + 3) / (s * 0.85 - 0.6 * 2.0) + 3


def n09():  # AISC 360-22 E3, W14x90, Lcx = 30 ft, Lcy = 15 ft
    slenderness = max(360 / 6.14, 180 / 3.70)
    fe = pi**2 * 29000 / slenderness**2
    return 0.9 * 0.658 ** (50 / fe) * 50 * 26.5


def n10():  # AISC 360-22 F2, W18x50, Lb = 17.5 ft > Lr, Cb of eq. F1-1
    cb = 12.5 / (2.5 + 3 * 0.4375 + 4 * 0.75 + 3 * 0.9375)
    ratio = 17.5 * 12 / 1.98
    fcr = cb * pi**2 * 29000 / ratio**2 * sqrt(1 + 0.078 * 1.24 / (88.9 * 17.4) * ratio**2)
    return 0.9 * min(fcr * 88.9, 50 * 101) / 12


def n11():  # EN 1993-1-1 6.3.1, curve c about z-z (h/b <= 1.2, tf <= 100 mm)
    lam = (4000 / 50.7) / (pi * sqrt(210000 / 355))
    phi = 0.5 * (1 + 0.49 * (lam - 0.2) + lam**2)
    chi = 1 / (phi + sqrt(phi**2 - lam**2))
    return chi * 7810 * 355 / 1000


def n12():  # EN 1991-1-4 4.3 to 4.5, terrain category III
    kr = 0.19 * (0.3 / 0.05) ** 0.07
    ln = log(20 / 0.3)
    return (1 + 7 / ln) * 0.5 * 1.25 * (kr * ln * 26) ** 2 / 1000


def n13():  # ASCE 7-02 C8, example 1
    flow = 0.0104 * 2500 * 3.75
    return 5.2 * (2 + 1 + (flow - 80) / (170 - 80))


def n14():  # NISTIR 4551 eq. (3.6a), inches of water to Pa
    return 7.64 * (1 / 460 - 1 / 530) * 300 * 249.0889


def n15():  # FHWA NHI-06-089, strip footing, water at the base
    return 500 * 14.8 + 125 * 5 * 6.4 + 0.5 * (125 - 62.4) * 6 * 5.4


def n16():  # IS 456 annex G: Mu = 0.87 fy Ast d (1 - Ast fy / (b d fck))
    b, d, fck, fy, mu = 300, 562.5, 15, 415, 170e6
    a = 0.87 * fy**2 / (b * fck)
    c = 0.87 * fy * d
    return (c - sqrt(c**2 - 4 * a * mu)) / (2 * a) / 100


def n17():  # EN 1992-1-1 6.2.2
    k = min(2.0, 1 + sqrt(200 / 200))
    v = 0.18 / 1.5 * k * (100 * 0.005 * 30) ** (1 / 3)
    return max(v, 0.035 * k**1.5 * sqrt(30)) * 1000 * 200 / 1000


def n18():  # EN 1995-1-1 2.4.1, 3.2 and 6.1.6
    kh = min(1.3, (150 / 120) ** 0.2)
    return 24 * kh * 0.8 / 1.3 * (50 * 120**2 / 6) / 1e6


def n19():  # ISO 281 basic rating life of a ball bearing
    return (29.6e3 / (900 * LBF)) ** 3 * 1e6 / (60 * 1500)


def n20():  # Lienhard, A Heat Transfer Textbook, example 7.1
    d, k, alpha, q, u = 0.001, 0.6396, 1.546e-7, 6000, 0.2
    return (54 - 11 / 48 * q * d / k) * u * k / (4 * q * alpha) * d


def n21():  # Lienhard, example 3.5: parallel flow, NTU = 1.5, C ratio 0.5
    ntu, ratio = 500 * 30 / 10000, 0.5
    return (1 - exp(-ntu * (1 + ratio))) / (1 + ratio) * 10000 * 110 / 1000


def n22():  # EPA cost manual 5.2 chapter 1: Ntu = ln(yi/yo) for a very large absorption factor
    return log(1 / (1 - 0.99)) * 2.24 * 0.3048


def n23():  # MIT 2.810 homework 4 (2015): F = 0.7 T L UTS for one cut and four holes
    return 0.7 * 0.1 * (4 + 4 * pi * 0.25) * 70710 * LBF / 1000


def n24():  # retracting cylinder: rod-side pressure less back pressure on the full bore
    bore, rod = pi / 4 * 0.100**2, pi / 4 * 0.056**2
    return ((bore - rod) * 210e5 - bore * 10e5) / LBF


def n25():  # NPSH available, Purdue ME 30800 example pump_18
    d, q = 0.102, 0.0105
    v = q / (pi * d**2 / 4)
    f = colebrook(1000 * v * d / 1e-3, 0.045e-3 / d)
    return (101e3 - 1820) / (1000 * G) - 4 - f * 100 / d * v**2 / (2 * G)


def n26():  # API 650 5.6.3.2, greater of design and hydrostatic test thickness
    design = 2.6 * 120 * (48 - 1) * 0.9 / 23200 + 1 / 16
    test = 2.6 * 120 * (48 - 1) / 24900
    return max(design, test) * INCH


def n27():  # Fenske equation
    return log((0.95 / 0.05) * (0.95 / 0.05)) / log(2.5)


def n28():  # Euler-Eytelwein: T2 = Fe / (e^(mu phi) - 1)
    return 12 / (exp(0.35 * radians(210)) - 1)


def n29():  # stirred tank, second order in A
    return 10 * 0.8 / (0.05 * 60 * 2.0 * (1 - 0.8) ** 2) / 1000


def n30():  # helical compression spring with the Wahl factor
    index = 32 / 4
    wahl = (4 * index - 1) / (4 * index - 4) + 0.615 / index
    return wahl * 8 * 250 * 32 / (pi * 4**3)


WORKING = {f"N{i:02d}": globals()[f"n{i:02d}"] for i in range(1, 31)}

if __name__ == "__main__":
    for task, working in WORKING.items():
        print(task, f"{working():.6g}")
