"""Shared parts of the aluminium fire calculations to EN 1999-1-2:2007. The tables were read from the page images of a
public online copy."""

from __future__ import annotations

from calcbasis import Param, Source

from ..steel.g8401_en_fire_temperature_curves import check_steps, nominal
from ._gb50429 import EPS, bad, choice, load, need, outside, passes, positive  # noqa: F401  (re-exported)

DENSITY = 2700.0  # 3.2.2, kg/m3
LAST = 500.0  # end of the thermal data of 3.3.1, degC
MELTED = 550.0  # no strength and no stiffness left, degC

EN_FIRE_NOTE = (
    "Based on EN 1999-1-2:2007. A newer edition (EN 1999-1-2:2023) exists, and national annexes may change the partial "
    "factors. Check which edition applies to your project."
)
TWO_HOURS = "The strength values hold for up to two hours at the temperature. Longer heating lowers them further."

TEMPERATURES = (20.0, 100.0, 150.0, 200.0, 250.0, 300.0, 350.0, 550.0)
# Tables 1a, 1b and A.1: 0.2 % proof strength at these temperatures over the value at 20 degC
PROOF_RATIO = {
    "3003_O": (1.0, 1.0, 0.90, 0.79, 0.64, 0.46, 0.38, 0.0),
    "3003_H14": (1.0, 1.0, 0.76, 0.51, 0.26, 0.16, 0.10, 0.0),
    "3004_H34": (1.0, 1.0, 0.98, 0.57, 0.31, 0.19, 0.13, 0.0),
    "3004_H38": (1.0, 1.0, 0.88, 0.46, 0.25, 0.16, 0.10, 0.0),
    "5005_O": (1.0, 1.0, 1.0, 1.0, 0.82, 0.58, 0.39, 0.0),
    "5005_H14": (1.0, 0.93, 0.87, 0.66, 0.37, 0.19, 0.10, 0.0),
    "5005_H18": (1.0, 0.92, 0.85, 0.60, 0.32, 0.15, 0.08, 0.0),
    "5052_O": (1.0, 1.0, 1.0, 0.85, 0.63, 0.46, 0.28, 0.0),
    "5052_H34": (1.0, 1.0, 0.92, 0.52, 0.29, 0.20, 0.12, 0.0),
    "5052_H38": (1.0, 0.98, 0.80, 0.44, 0.24, 0.16, 0.10, 0.0),
    "5083_O": (1.0, 1.0, 0.98, 0.90, 0.75, 0.40, 0.22, 0.0),
    "5083_H12": (1.0, 1.0, 0.80, 0.60, 0.31, 0.16, 0.10, 0.0),
    "5086_O": (1.0, 1.0, 0.96, 0.91, 0.70, 0.46, 0.30, 0.0),
    "5086_H34": (1.0, 1.0, 0.85, 0.58, 0.34, 0.24, 0.15, 0.0),
    "5154_O": (1.0, 1.0, 0.96, 0.92, 0.70, 0.50, 0.30, 0.0),
    "5154_H34": (1.0, 1.0, 0.89, 0.61, 0.37, 0.26, 0.16, 0.0),
    "5454_O": (1.0, 1.0, 0.96, 0.88, 0.50, 0.32, 0.21, 0.0),
    "5454_H32": (1.0, 1.0, 0.92, 0.78, 0.36, 0.23, 0.14, 0.0),
    "5454_H34": (1.0, 1.0, 0.85, 0.58, 0.34, 0.24, 0.15, 0.0),
    "6005_T5": (1.0, 0.93, 0.81, 0.66, 0.42, 0.23, 0.11, 0.0),
    "6061_T6": (1.0, 0.95, 0.91, 0.79, 0.55, 0.31, 0.10, 0.0),
    "6063_T5": (1.0, 0.92, 0.87, 0.76, 0.49, 0.29, 0.14, 0.0),
    "6063_T6": (1.0, 0.91, 0.84, 0.71, 0.38, 0.19, 0.09, 0.0),
    "6082_T4": (1.0, 1.0, 0.84, 0.77, 0.77, 0.34, 0.19, 0.0),
    "6082_T6": (1.0, 0.90, 0.79, 0.65, 0.38, 0.20, 0.11, 0.0),
    "other": (1.0, 0.90, 0.75, 0.50, 0.23, 0.11, 0.06, 0.0),
}
# Table 2: modulus of elasticity, MPa
MODULUS = (
    (20.0, 50.0, 100.0, 150.0, 200.0, 250.0, 300.0, 350.0, 400.0, 550.0),
    (70000.0, 69300.0, 67900.0, 65100.0, 60200.0, 54600.0, 47600.0, 37800.0, 28000.0, 0.0),
)


def en1999_fire(section: str, note: str) -> Source:
    return Source(
        title="EN 1999-1-2:2007, Eurocode 9: Design of aluminium structures, structural fire design",
        publisher="CEN",
        license_status="method_cited",
        section=section,
        note=note + " Method cited; text not reproduced. Read from page images of a public online copy on 2026-12-23.",
    )


def interpolate(x, xs, ys):
    for a, b, p, q in zip(xs, xs[1:], ys, ys[1:], strict=False):
        if x <= b:
            return p + (q - p) * (x - a) / (b - a)
    return ys[-1]


def proof_ratio(alloy, temperature):
    return interpolate(temperature, TEMPERATURES, PROOF_RATIO[alloy])


def specific_heat(temperature):
    """3.3.1.2, J/(kg K)."""
    return 0.41 * temperature + 903.0


ALLOY = choice(
    "alloy",
    "Alloy and temper. 5005_H14 also covers H12, H24, H32 and H34; 5052_H34 also H12, H22 and H32; 5083_H12 also H22 "
    "and H32; 6063_T6 also 6060-T6 and T66; 3003 also 3103. Take other for the lower limit of all other alloys.",
    *PROOF_RATIO,
)
GAMMA_FIRE = positive(
    "gamma_m_fi",
    "Partial factor for the fire situation.",
    "1",
    "γ_M,fi",
    default=1.0,
    default_reason="Recommended value of EN 1999-1-2, 2.3.",
)
CURVE = choice(
    "curve",
    "Fire curve of EN 1991-1-2: standard (ISO 834), external or hydrocarbon.",
    "standard",
    "external",
    "hydrocarbon",
)
DURATION = positive("duration", "Time of fire exposure.", "min", "t")
START = positive(
    "initial_temperature",
    "Temperature of the metal at the start.",
    "degC",
    "θ_0",
    hard_max=LAST,
    default=20.0,
    default_reason="Start value of the fire curves.",
)
CRITICAL = positive(
    "critical_temperature",
    "Temperature for which you want the time.",
    "degC",
    "θ_cr",
    hard_max=LAST,
    default=170.0,
    default_reason="EN 1999-1-2, 4.2.1(5): up to 170 °C members need no strength check in fire.",
)


def temperature(name, description, symbol="θ_al", **extra) -> Param:
    return Param(name, description, unit="degC", symbol=symbol, **{"hard_min": 20.0, "hard_max": MELTED, **extra})


def heat_up(calc_id, v, rise):
    """Step through the fire; rise(gas now, gas later, metal, step in s) gives the temperature step of the metal."""
    total, metal, now = v["duration"] * 60.0, v["initial_temperature"], 0.0
    check_steps(total, v["time_step"])
    critical = v["critical_temperature"]
    reached = 0.0 if metal >= critical else None
    peak = metal
    while now < total - 1.0e-9:
        step = min(v["time_step"], total - now)
        later = metal + rise(nominal(v["curve"], now / 60.0), nominal(v["curve"], (now + step) / 60.0), metal, step)
        if reached is None and later >= critical:
            reached = (now + step * (critical - metal) / (later - metal)) / 60.0
        if later > LAST:
            after = (now + step * (LAST - metal) / (later - metal)) / 60.0
            critical_text = f" It passes {critical:g} °C after {reached:.1f} min."
            raise outside(
                calc_id,
                f"The metal passes 500 °C after {after:.1f} min, where the material data end.{critical_text}",
                "Aluminium has almost no strength left there. Use a shorter time or protect the member.",
            )
        metal, now = later, now + step
        peak = max(peak, metal)
    return metal, nominal(v["curve"], total / 60.0), reached, peak


COOL_ENOUGH = "Up to 170 °C the code needs no strength check in fire (4.2.1(5))."
HOTTEST = temperature("temperature", "Highest temperature of the metal in the section (A-8101, A-8102).")


def zones(*extra) -> Param:
    return Param(
        "zones",
        "Parts of the section, each with one temperature.",
        kind="table",
        symbol="i",
        max_rows=30,
        required=False,
        fields=(
            positive("zone_area", "Area of the part. Use ρ_o times the thickness in soft metal.", "mm**2", "A_i"),
            *extra,
            temperature("zone_temperature", "Temperature of the part.", "θ_i"),
        ),
    )
