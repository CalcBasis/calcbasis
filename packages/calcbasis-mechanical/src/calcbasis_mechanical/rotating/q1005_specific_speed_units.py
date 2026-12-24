"""mechanical/Q-1005 — conversion of specific speed between unit systems."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SIMILARITY, G

CALC_ID = "mechanical/Q-1005"


FACTORS = {
    "nq": 1.0,
    "china_ns": 3.65,
    "us_ns": math.sqrt(1.0 / 6.30901964e-5) * 0.3048**0.75,
    "japan_ns": math.sqrt(60.0),
    "type_number": math.pi / 30.0 / G**0.75,
}


def _formula(v, ctx):
    nq = v["specific_speed"] / FACTORS[v["system"]]
    if not 1.0 <= nq <= 1000.0:
        ctx.warn("unusual_value", f"This is nq = {nq:.3g}. Pumps lie between about 5 and 400; check the system.")
    return {name: nq * factor for name, factor in FACTORS.items()}


register(
    Calculation(
        id=CALC_ID,
        name="Conversion of specific speed between unit systems",
        version="1.0.0",
        summary="Converts a specific speed between the metric nq, the Chinese ns, the US value with gallons and feet, the Japanese value with cubic metres per minute and the dimensionless type number.",
        keywords=(
            "specific speed conversion",
            "nq to Ns",
            "type number",
            "US specific speed",
            "Chinese specific speed",
            "比转速换算",
            "比转数",
            "型式数",
            "美制比转速",
            "日本比转速",
        ),
        inputs=(
            Param(
                "specific_speed",
                "Value to convert, as a plain number in the chosen system.",
                symbol="n_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "system",
                "System of the given value: nq (rpm, m³/s, m), china_ns (3.65 times nq), us_ns (rpm, US gal/min, ft), japan_ns (rpm, m³/min, m) or type_number (dimensionless).",
                kind="choice",
                choices=("nq", "china_ns", "us_ns", "japan_ns", "type_number"),
            ),
        ),
        outputs=(
            Output("nq", "With rpm, m³/s and m.", "1", "n_q"),
            Output("china_ns", "With the factor 3.65.", "1", "n_s"),
            Output("us_ns", "With rpm, US gal/min and ft.", "1", "N_S"),
            Output("japan_ns", "With rpm, m³/min and m.", "1", "N_J"),
            Output("type_number", "Dimensionless, with the angular speed.", "1", "K"),
        ),
        formulas=(
            "n_q = N·√Q/H^0.75",
            "n_s = 3.65·n_q",
            "N_S = n_q·√15850.32/3.28084^0.75 = 51.645·n_q",
            "N_J = √60·n_q",
            "K = (2π/60)·n_q/g^0.75",
        ),
        assumptions=(
            "All values use the flow and head at the best point, per stage, and the same convention for double suction.",
        ),
        limitations=(
            "Some makers halve the flow of a double suction impeller and some do not. That changes the value by the square root of two.",
        ),
        sources=(SIMILARITY,),
        related=(
            "mechanical/P-340",
            "mechanical/Q-1001",
        ),
        formula=_formula,
    )
)
