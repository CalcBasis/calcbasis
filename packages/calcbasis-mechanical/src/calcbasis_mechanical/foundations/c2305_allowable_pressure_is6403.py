"""mechanical/C-2305 — Allowable bearing pressure from shear and settlement (IS 6403)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._bearing import SAFETY, is1904, is6403
from ._gb import positive

CALC_ID = "mechanical/C-2305"
SCOPE = "Follows IS 6403:1981 with Amendment 1. A newer edition may differ."


def _formula(v, ctx):
    points = [(0.0, 0.0)]
    for i in (1, 2, 3):
        p, s = v[f"pressure_{i}"], v[f"settlement_{i}"]
        if p is None and s is None:
            continue
        if p is None or s is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: pressure_{i} and settlement_{i} belong together.",
                hint="Give both or neither.",
            )
        points.append((p, s))
    points.sort()
    for (p0, s0), (p1, s1) in zip(points, points[1:], strict=False):
        if p1 <= p0 or s1 <= s0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a larger pressure must give a larger settlement.",
                hint="Check the trial pressures and their settlements.",
            )
    limit = v["permissible_settlement"]
    if limit > points[-1][1] * (1.0 + 1e-12):
        by_settlement = points[-1][0]
        ctx.warn(
            "trial_pressure_too_low",
            f"Even the largest trial pressure of {by_settlement:g} kPa stays below the permissible settlement. It counts as the limit; try a larger one.",
        )
    else:
        by_settlement = points[-1][0]
        for (p0, s0), (p1, s1) in zip(points, points[1:], strict=False):
            if limit <= s1 * (1.0 + 1e-12):
                by_settlement = p0 + (p1 - p0) * (limit - s0) / (s1 - s0)
                break
    safe = v["net_ultimate_capacity"] / v["safety_factor"]
    allowed = min(safe, by_settlement)
    result = {
        "allowable_pressure": allowed,
        "net_safe_capacity": safe,
        "settlement_pressure": by_settlement,
        "governing": 1.0 if safe <= by_settlement else 2.0,
        "real_safety": v["net_ultimate_capacity"] / allowed,
    }
    if v["load"] is not None:
        result["needed_area"] = v["load"] / allowed
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Allowable bearing pressure from shear and settlement (IS 6403)",
        version="1.0.0",
        summary="Allowable net pressure of a footing as the smaller of the net safe bearing capacity and the pressure that keeps the settlement in its limit, found between trial pressures.",
        keywords=(
            "allowable bearing pressure",
            "safe bearing pressure",
            "permissible settlement",
            "IS 6403",
            "IS 1904",
            "容许承载力",
            "印度规范",
            "沉降控制",
            "安全系数",
            "允许沉降",
        ),
        inputs=(
            positive(
                "net_ultimate_capacity",
                "Net ultimate bearing capacity, for example from mechanical/C-2304.",
                "kPa",
                "q_d",
            ),
            SAFETY,
            positive(
                "permissible_settlement",
                "Largest settlement that the structure bears.",
                "mm",
                "s_a",
                soft_max=125.0,
                range_reason="50 to 125 mm in IS 1904, Table 1",
            ),
            positive("pressure_1", "First trial pressure, net.", "kPa", "p_1"),
            positive("settlement_1", "Settlement at the first trial pressure.", "mm", "s_1"),
            positive("pressure_2", "Second trial pressure, net.", "kPa", "p_2"),
            positive("settlement_2", "Settlement at the second trial pressure.", "mm", "s_2"),
            positive("pressure_3", "Third trial pressure, net.", "kPa", "p_3", False),
            positive("settlement_3", "Settlement at the third trial pressure.", "mm", "s_3", False),
            positive("load", "Net load of the footing, to find its area.", "kN", "N", False),
        ),
        outputs=(
            Output("allowable_pressure", "Net pressure that the footing may put on the ground.", "kPa", "q_a"),
            Output("net_safe_capacity", "Net ultimate capacity over the safety factor.", "kPa", "q_ns"),
            Output("settlement_pressure", "Net pressure at the permissible settlement.", "kPa", "q_s"),
            Output("governing", "1: shear failure decides. 2: settlement decides.", "1", "m"),
            Output("real_safety", "Net ultimate capacity over the allowable pressure.", "1", "F_r"),
            Output("needed_area", "Area of the base for the load.", "m**2", "A"),
        ),
        formulas=(
            "q_ns = q_d/F_S",
            "q_s: straight lines between (0, 0), (p_1, s_1), (p_2, s_2), (p_3, s_3), read at s_a",
            "q_a = min(q_ns, q_s)",
            "F_r = q_d/q_a, A = N/q_a",
        ),
        assumptions=(
            "The trial settlements belong to the real size and depth of the footing. A new size needs new trial settlements.",
        ),
        limitations=(
            SCOPE,
            "IS 1904, Table 1 gives permissible settlements as a guide, for example 50 mm for isolated footings of steel structures and 75 mm for rafts on sand.",
            "Differences in settlement between footings need their own check.",
        ),
        sources=(
            is6403(
                "6.1 and 6.1.1",
                "The smaller of net safe bearing capacity and safe bearing pressure; interpolation between trial pressures.",
            ),
            is1904("16.3 and Table 1", "Permissible settlements."),
        ),
        related=(
            "mechanical/C-2304",
            "mechanical/C-2104",
            "mechanical/C-3101",
            "mechanical/C-3105",
        ),
        formula=_formula,
    )
)
