"""mechanical/C-1304 — Stress in the ground from a triangular or trapezoidal load."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import SCOPE, gb50007, positive, zero
from ._ground import corner, triangle_low_corner

CALC_ID = "mechanical/C-1304"


def _formula(v, ctx):
    low, high, b, length, z = (v[k] for k in ("low_pressure", "high_pressure", "width", "length", "depth"))
    if low > high:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: low_pressure is above high_pressure.",
            hint="Swap the two pressures.",
        )
    even = corner(b, length, z)
    first = triangle_low_corner(b, length, z)
    second = even - first
    return {
        "low_corner_stress": low * even + (high - low) * first,
        "high_corner_stress": low * even + (high - low) * second,
        "centre_stress": (low + high) / 2.0 * 4.0 * corner(b / 2.0, length / 2.0, z),
        "factor_1": first,
        "factor_2": second,
        "even_factor": even,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stress in the ground from a triangular or trapezoidal load",
        version="1.0.0",
        summary="Vertical stress below the corners and the centre of a rectangle whose pressure changes along one side, as below an eccentric footing or an embankment slope, to GB 50007, Appendix K.",
        keywords=(
            "triangular load",
            "trapezoidal load",
            "eccentric footing stress",
            "附加应力系数",
            "三角形分布荷载",
            "梯形荷载",
            "附录K",
            "GB 50007",
        ),
        inputs=(
            zero("low_pressure", "Pressure at the side with the smaller load.", "kPa", "p_1", "triangular load"),
            positive("high_pressure", "Pressure at the side with the larger load.", "kPa", "p_2"),
            positive("width", "Side of the area along which the pressure changes.", "m", "b"),
            positive("length", "Other side of the area.", "m", "l"),
            positive("depth", "Depth below the base.", "m", "z"),
        ),
        outputs=(
            Output("low_corner_stress", "Stress below a corner at the side with the smaller load.", "kPa", "σ_1"),
            Output("high_corner_stress", "Stress below a corner at the side with the larger load.", "kPa", "σ_2"),
            Output("centre_stress", "Stress below the centre.", "kPa", "σ_c"),
            Output("factor_1", "Factor of the triangle below its zero corner, point 1 of Table K.0.2.", "1", "α_1"),
            Output("factor_2", "Factor of the triangle below its loaded corner, point 2 of Table K.0.2.", "1", "α_2"),
            Output("even_factor", "Corner factor of an even load.", "1", "α"),
        ),
        formulas=(
            "m = l/b, n = z/b",
            "α_1 = m·n/(2π)·[1/√(m² + n²) − n²/((1 + n²)·√(1 + m² + n²))]",
            "α_2 = α − α_1, α as in C-1303",
            "σ_1 = p_1·α + (p_2 − p_1)·α_1",
            "σ_2 = p_1·α + (p_2 − p_1)·α_2",
            "σ_c = 4·α_c·(p_1 + p_2)/2, α_c for b/2 and l/2",
        ),
        assumptions=(
            "The ground is elastic, uniform and reaches far down and sideways.",
            "The load is flexible: it presses with the same pressure everywhere.",
        ),
        limitations=(
            SCOPE,
            "For a point elsewhere, split the area into rectangles with a corner at the point.",
            "width may be the shorter or the longer side; the pressure always changes along it.",
        ),
        sources=(
            gb50007(
                "Appendix K, Table K.0.2", "Factors of the triangular load; the formula gives the values of the table."
            ),
        ),
        related=(
            "mechanical/C-1303",
            "mechanical/C-1307",
            "mechanical/C-2001",
        ),
        formula=_formula,
    )
)
