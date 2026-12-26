"""mechanical/Y-8002 — ac1 and Ac3 temperature from the composition."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import AC3_TABLE, TRZASKA

CALC_ID = "mechanical/Y-8002"


FITTED = {
    "carbon": (0.06, 0.68),
    "manganese": (0.13, 2.04),
    "silicon": (0.12, 1.75),
    "chromium": (0.0, 2.30),
    "nickel": (0.0, 3.85),
    "molybdenum": (0.0, 1.05),
    "vanadium": (0.0, 0.38),
    "copper": (0.0, 0.38),
}


def _formula(v, ctx):
    c, mn, si, cr, ni, mo, va, cu = (v[k] for k in FITTED)
    start = 741.9 - 29.1 * c - 14.0 * mn + 12.6 * si + 15.9 * cr - 16.8 * ni - 16.2 * mo + 45.2 * va + 36.3 * cu
    first = 910.0 - 203.0 * math.sqrt(c) + 44.7 * si - 15.2 * ni + 31.5 * mo + 104.4 * va + 13.1 * v["tungsten"]
    second = 902.0 - 255.0 * c + 19.0 * si - 11.0 * mn - 5.0 * cr + 13.0 * mo - 20.0 * ni + 55.0 * va
    if any(not low - 1e-9 <= v[k] <= high + 1e-9 for k, (low, high) in FITTED.items()):
        ctx.warn("outside_fit", "The composition lies outside the steels to which the Ac1 equation was fitted.")
    if min(first, second) < start:
        ctx.warn("ac3_below_ac1", "Ac3 comes out below Ac1: the steel is near the eutectoid, and the equations fail.")
    return {
        "ac1": start,
        "ac3_andrews": first,
        "ac3_hougardy": second,
        "ac3_difference": abs(first - second),
        "hardening_temperature": max(first, second) + v["above"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ac1 and Ac3 temperature from the composition",
        version="1.0.0",
        summary="Temperatures at which austenite starts and ends to form when a steel is heated, by regression equations, and a hardening temperature above Ac3.",
        keywords=(
            "Ac1",
            "Ac3",
            "critical temperature",
            "austenitising temperature",
            "临界温度",
            "奥氏体化",
            "淬火温度",
            "相变点",
        ),
        inputs=(
            Param("carbon", "Carbon.", unit="percent", symbol="C", hard_min=0.0, hard_max=0.8),
            Param(
                "manganese",
                "Manganese.",
                unit="percent",
                symbol="Mn",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=2.5,
            ),
            Param(
                "silicon",
                "Silicon.",
                unit="percent",
                symbol="Si",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=2.5,
            ),
            Param(
                "chromium",
                "Chromium.",
                unit="percent",
                symbol="Cr",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=3.0,
            ),
            Param(
                "nickel",
                "Nickel.",
                unit="percent",
                symbol="Ni",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=4.5,
            ),
            Param(
                "molybdenum",
                "Molybdenum.",
                unit="percent",
                symbol="Mo",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=1.5,
            ),
            Param(
                "vanadium",
                "Vanadium.",
                unit="percent",
                symbol="V",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "copper",
                "Copper.",
                unit="percent",
                symbol="Cu",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "tungsten",
                "Tungsten.",
                unit="percent",
                symbol="W",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "above",
                "Hardening temperature above Ac3.",
                unit="delta_degC",
                symbol="ΔT",
                required=False,
                default=40.0,
                default_reason="middle of the usual 30 to 50 K",
                hard_min=0.0,
                hard_max=200.0,
            ),
        ),
        outputs=(
            Output("ac1", "Ac1, Trzaska.", "degC", "T_1"),
            Output("ac3_andrews", "Ac3, Andrews.", "degC", "T_3A"),
            Output("ac3_hougardy", "Ac3, Hougardy.", "degC", "T_3H"),
            Output("ac3_difference", "Difference between both Ac3 values.", "delta_degC", "ΔT_3"),
            Output("hardening_temperature", "Hardening temperature above the higher Ac3.", "degC", "T_h"),
        ),
        formulas=(
            "Ac1 = 741.9 − 29.1·C − 14.0·Mn + 12.6·Si + 15.9·Cr − 16.8·Ni − 16.2·Mo + 45.2·V + 36.3·Cu",
            "Ac3 = 910 − 203·√C + 44.7·Si − 15.2·Ni + 31.5·Mo + 104.4·V + 13.1·W (Andrews)",
            "Ac3 = 902 − 255·C + 19·Si − 11·Mn − 5·Cr + 13·Mo − 20·Ni + 55·V (Hougardy)",
        ),
        assumptions=("The steel is hypoeutectoid and is heated slowly.",),
        limitations=(
            "The Ac1 equation scatters by about 16 °C (one standard error) about its 500 steels; the Ac3 equations are not better.",
            "Fast heating, as in induction hardening, shifts both temperatures up by tens of degrees.",
            "Steels above about 0.8 % carbon are hardened from above Ac1, not Ac3.",
        ),
        sources=(
            TRZASKA,
            AC3_TABLE,
        ),
        related=(
            "mechanical/Y-8001",
            "mechanical/Y-8003",
            "mechanical/Y-8006",
        ),
        formula=_formula,
    )
)
