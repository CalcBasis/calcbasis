"""mechanical/Y-8003 — ideal critical diameter from the composition."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import HARDENABILITY, scope_error

CALC_ID = "mechanical/Y-8003"


CARBON = (
    (0.39, 0.0, 0.54, 0.0),
    (0.55, 0.171, 0.001, 0.265),
    (0.65, 0.115, 0.268, -0.038),
    (0.75, 0.143, 0.2, 0.0),
    (0.90, 0.062, 0.409, -0.135),
)
BASE_RANGE = {
    "carbon": (0.10, 0.70),
    "manganese": (0.50, 1.65),
    "silicon": (0.15, 0.60),
    "nickel": (0.0, 1.50),
    "chromium": (0.0, 1.35),
    "molybdenum": (0.0, 0.55),
    "copper": (0.0, 0.35),
    "vanadium": (0.0, 0.20),
}


def _formula(v, ctx):
    c, mn, ni = v["carbon"], v["manganese"], v["nickel"]
    if c < 0.01:
        raise scope_error(CALC_ID, "the factors start at 0.01 % carbon.", "Steel with less carbon does not harden.")
    _, a0, a1, a2 = next((row for row in CARBON if c <= row[0]), CARBON[-1])
    factors = {
        "carbon_factor": a0 + a1 * c + a2 * c**2,
        "manganese_factor": 1.0 + 3.3333 * mn if mn <= 1.2 else -1.12 + 5.1 * mn,
        "silicon_factor": 1.0 + 0.7 * v["silicon"],
        "nickel_factor": 1.0 + 0.363 * ni if ni <= 1.5 else 0.3211 + 1.4501 * ni - 0.6119 * ni**2 + 0.1253 * ni**3,
        "chromium_factor": 1.0 + 2.16 * v["chromium"],
        "molybdenum_factor": 1.0 + 3.0 * v["molybdenum"],
        "other_factor": (1.0 + 0.365 * v["copper"]) * (1.0 + 1.73 * v["vanadium"]) * (1.0 + 2.5 * v["zirconium"]),
    }
    outside = [n for n, (low, high) in BASE_RANGE.items() if not low <= v[n] <= high]
    if outside:
        ctx.warn(
            "outside_base_range",
            "Outside the range of the base method, extended factors used: " + ", ".join(outside) + ".",
        )
    return factors | {"ideal_diameter": 25.4 * math.prod(factors.values())}


register(
    Calculation(
        id=CALC_ID,
        name="Ideal critical diameter from the composition",
        version="1.0.0",
        summary="Ideal critical diameter of a steel without boron from the multiplying factors of carbon, manganese, silicon, nickel, chromium, molybdenum, copper, vanadium and zirconium.",
        keywords=(
            "hardenability",
            "ideal critical diameter",
            "DI",
            "multiplying factor",
            "Grossmann",
            "ASTM A255",
            "淬透性",
            "理想临界直径",
            "合金系数",
        ),
        inputs=(
            Param("carbon", "Carbon.", unit="percent", symbol="C", hard_min=0.0, hard_min_exclusive=True, hard_max=0.9),
            Param("manganese", "Manganese.", unit="percent", symbol="Mn", hard_min=0.0, hard_max=1.95),
            Param(
                "silicon",
                "Silicon.",
                unit="percent",
                symbol="Si",
                required=False,
                default=0.0,
                default_reason="not present",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "nickel",
                "Nickel.",
                unit="percent",
                symbol="Ni",
                required=False,
                default=0.0,
                default_reason="not present",
                hard_min=0.0,
                hard_max=3.5,
            ),
            Param(
                "chromium",
                "Chromium.",
                unit="percent",
                symbol="Cr",
                required=False,
                default=0.0,
                default_reason="not present",
                hard_min=0.0,
                hard_max=2.5,
            ),
            Param(
                "molybdenum",
                "Molybdenum.",
                unit="percent",
                symbol="Mo",
                required=False,
                default=0.0,
                default_reason="not present",
                hard_min=0.0,
                hard_max=0.55,
            ),
            Param(
                "copper",
                "Copper.",
                unit="percent",
                symbol="Cu",
                required=False,
                default=0.0,
                default_reason="not present",
                hard_min=0.0,
                hard_max=0.55,
            ),
            Param(
                "vanadium",
                "Vanadium.",
                unit="percent",
                symbol="V",
                required=False,
                default=0.0,
                default_reason="not present",
                hard_min=0.0,
                hard_max=0.2,
            ),
            Param(
                "zirconium",
                "Zirconium.",
                unit="percent",
                symbol="Zr",
                required=False,
                default=0.0,
                default_reason="not present",
                hard_min=0.0,
                hard_max=0.25,
            ),
        ),
        outputs=(
            Output(
                "ideal_diameter",
                "Ideal critical diameter: 50 % martensite at the centre in an ideal quench.",
                "mm",
                "D_I",
            ),
            Output("carbon_factor", "Diameter of the carbon alone.", "inch", "f_C"),
            Output("manganese_factor", "Factor of manganese.", "1", "f_Mn"),
            Output("silicon_factor", "Factor of silicon.", "1", "f_Si"),
            Output("nickel_factor", "Factor of nickel.", "1", "f_Ni"),
            Output("chromium_factor", "Factor of chromium.", "1", "f_Cr"),
            Output("molybdenum_factor", "Factor of molybdenum.", "1", "f_Mo"),
            Output("other_factor", "Factors of copper, vanadium and zirconium together.", "1", "f_o"),
        ),
        formulas=(
            "D_I = f_C·f_Mn·f_Si·f_Ni·f_Cr·f_Mo·f_o",
            "f_C = 0.54·C (C ≤ 0.39 %), then 0.171 + 0.001·C + 0.265·C² (≤ 0.55 %) and three more ranges",
            "f_Mn = 1 + 3.3333·Mn (Mn ≤ 1.2 %), −1.12 + 5.1·Mn above",
            "f_Si = 1 + 0.7·Si, f_Cr = 1 + 2.16·Cr, f_Mo = 1 + 3·Mo",
            "f_Ni = 1 + 0.363·Ni (Ni ≤ 1.5 %)",
            "f_o = (1 + 0.365·Cu)·(1 + 1.73·V)·(1 + 2.5·Zr)",
        ),
        assumptions=(
            "Grain size number 7, as built into the carbon factor of the method.",
            "The steel is fully austenitic and even before the quench.",
        ),
        limitations=(
            "Not for boron steel: boron adds a factor that is not included.",
            "Heats of one grade scatter; use the composition of the heat and not the middle of the grade.",
            "The factors were read in a public handbook and not in ASTM A255.",
        ),
        sources=(HARDENABILITY,),
        related=(
            "mechanical/Y-8004",
            "mechanical/Y-8005",
            "mechanical/Y-8001",
        ),
        formula=_formula,
    )
)
