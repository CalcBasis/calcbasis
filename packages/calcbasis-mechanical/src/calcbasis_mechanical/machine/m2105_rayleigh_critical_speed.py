"""mechanical/M-2105 — first critical speed of a shaft with several masses by the Rayleigh method."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._shaft import nasa_rp1123
from ._vibration import GRAVITY, OPERATING_SPEED, compare_speed, rpm

CALC_ID = "mechanical/M-2105"


def _formula(v, ctx):
    rows = v["masses"]
    first = sum(row["mass"] * row["deflection"] for row in rows)  # kg·mm
    second = sum(row["mass"] * row["deflection"] ** 2 for row in rows)
    if second <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: no mass has a deflection above zero.",
            hint="Give the static deflection of the shaft at each body under all the weights.",
        )
    omega = math.sqrt(GRAVITY * 1e3 * first / second)
    out = {
        "critical_speed": rpm(omega),
        "natural_frequency": omega / (2.0 * math.pi),
        "equivalent_deflection": second / first,
    }
    compare_speed(ctx, out, v["operating_speed"], out["critical_speed"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Critical speed of a shaft with several masses (Rayleigh method)",
        version="1.0.0",
        summary=(
            "First bending critical speed of a shaft that carries gears, pulleys or disks, from the mass of each "
            "body and the static deflection of the shaft at that body under all the weights together."
        ),
        keywords=(
            "critical speed",
            "Rayleigh method",
            "Rayleigh-Ritz",
            "whirling speed",
            "multiple disks",
            "static deflection",
            "临界转速",
            "瑞利法",
            "多圆盘轴",
            "静挠度",
            "轴的临界转速",
        ),
        inputs=(
            Param(
                "masses",
                "Bodies on the shaft, one row each. Divide the shaft itself into a few lengths and list them too if "
                "its mass matters.",
                kind="table",
                fields=(
                    Param("mass", "Mass of the body.", unit="kg", symbol="m_i", hard_min=0.0),
                    Param(
                        "deflection",
                        "Static deflection of the shaft at the body, with all weights acting, as a positive value.",
                        unit="mm",
                        symbol="δ_i",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
            ),
            OPERATING_SPEED,
        ),
        outputs=(
            Output("critical_speed", "First critical speed.", "rpm", "n_c"),
            Output("speed_ratio", "Operating speed over critical speed.", "1", "n/n_c"),
            Output("natural_frequency", "First natural frequency in bending.", "Hz", "f_1"),
            Output("equivalent_deflection", "Deflection of a single mass with the same critical speed.", "mm", "δ_e"),
        ),
        formulas=(
            "ω = √(g·Σ m_i·δ_i/Σ m_i·δ_i²)",
            "n_c = 60·ω/(2π)",
            "δ_e = Σ m_i·δ_i²/Σ m_i·δ_i",
        ),
        assumptions=(
            "The shaft vibrates in the shape of its static deflection line.",
            "Only the weights of the bodies cause the deflections, not belt pulls or gear forces.",
        ),
        limitations=(
            "The result is slightly above the true value, because the assumed shape is not the exact one.",
            "On a shaft with an overhang turn the weights so that all deflections go the way of the vibration: "
            "loads on the overhang act opposite to those in the span.",
            "Gyroscopic effects, damping and higher critical speeds are not covered.",
        ),
        sources=(
            nasa_rp1123(
                "Shaft vibration, eq. (33)",
                "ω_c = (g·Σ W_i·δ_i/Σ W_i·δ_i²)^½. Deflections of the bearings are added to those of the shaft; "
                "a detailed analysis is desirable within about 20 % of the critical speed.",
            ),
        ),
        related=("mechanical/M-2104", "mechanical/M-2106", "mechanical/M-2107"),
        formula=_formula,
    )
)
