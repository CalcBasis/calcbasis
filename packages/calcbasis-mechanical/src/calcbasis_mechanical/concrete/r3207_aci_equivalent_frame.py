"""mechanical/R-3207 — Flat plate by the equivalent frame method (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._aci import (
    FC,
    SCOPE_CODES,
    aci318,
    check_range,
)

CALC_ID = "mechanical/R-3207"


def _part(low: float, high: float, power: int) -> float:
    return (high ** (power + 1) - low ** (power + 1)) / (power + 1)


def _slab(length: float, end: float, stiff: float) -> tuple[float, float, float]:
    """Stiffness, far stiffness and fixed-end moment for EI = 1 and an even load of 1. The ends are stiffer."""
    pieces = ((0.0, end, 1.0 / stiff), (end, length - end, 1.0), (length - end, length, 1.0 / stiff))
    turn = [sum(c * _part(a, b, k) for a, b, c in pieces) for k in range(3)]
    same = turn[0] - 2.0 * turn[1] / length + turn[2] / length**2
    cross = turn[1] / length - turn[2] / length**2
    size = same**2 - cross**2
    fixed = (turn[1] * length - turn[2]) / 2.0 / turn[0]
    return same / size, cross / size, fixed


def _column(height: float, slab: float) -> float:
    """Stiffness of a column for EI = 1, fixed at its far end and rigid inside the slabs."""
    low, high = slab / 2.0, height - slab / 2.0
    turn = [_part(low, high, k) for k in range(3)]
    same = turn[0] - 2.0 * turn[1] / height + turn[2] / height**2
    cross = turn[1] / height - turn[2] / height**2
    return same / (same**2 - cross**2)


def _solve(loads: list[float], same: float, cross: float, fixed: float, column: float) -> list[tuple[float, float]]:
    """Hogging moments at the two ends of each span."""
    size = len(loads) + 1
    main = [column + same * (1 if i in (0, size - 1) else 2) for i in range(size)]
    right = [fixed * ((loads[i] if i < size - 1 else 0.0) - (loads[i - 1] if i else 0.0)) for i in range(size)]
    for i in range(1, size):
        share = cross / main[i - 1]
        main[i] -= share * cross
        right[i] -= share * right[i - 1]
    turn = [0.0] * size
    turn[-1] = right[-1] / main[-1]
    for i in range(size - 2, -1, -1):
        turn[i] = (right[i] - cross * turn[i + 1]) / main[i]
    return [
        (fixed * w - same * turn[i] - cross * turn[i + 1], fixed * w + cross * turn[i] + same * turn[i + 1])
        for i, w in enumerate(loads)
    ]


def _formula(v, ctx):
    f, h = v["concrete_strength"], v["thickness"]
    check_range("aci318_95", f, None, CALC_ID)
    span, across = v["span"] * 1000.0, v["cross_span"] * 1000.0
    along, wide = v["column_along"], v["column_across"]
    if along >= span / 2.0 or wide >= across / 2.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the columns are too large for these spans.", hint="Columns in mm, spans in m."
        )
    heights = [v["height_below"] * 1000.0] + ([] if v["height_above"] is None else [v["height_above"] * 1000.0])
    if min(heights) <= 2.0 * h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the storey height is too small for this slab.",
            hint="Give it from middle to middle of the slabs, in m.",
        )
    count = round(v["spans"])
    inertia = across * h**3 / 12.0
    same, cross, fixed = _slab(span, along / 2.0, 1.0 / (1.0 - wide / across) ** 2)
    own = v["column_strength"]
    columns = sum(_column(x, h) for x in heights) * wide * along**3 / 12.0
    if own is not None:
        columns *= math.sqrt(own / f)
    thin, large = min(h, along), max(h, along)
    constant = (1.0 - 0.63 * thin / large) * thin**3 * large / 3.0
    torsion = 2.0 * 9.0 * constant / (across * (1.0 - wide / across) ** 3)
    joint = 1.0 / (1.0 / columns + 1.0 / torsion)
    dead = v["dead_factor"] * v["dead_load"] * across / 1000.0
    live = v["live_factor"] * v["live_load"] * across / 1000.0
    face = min(along / 2.0, 0.175 * span)

    def frame(pattern):
        loads = [dead + share * live for share in pattern]
        ends = _solve(loads, same * inertia, cross * inertia, fixed, joint)
        rows = []
        for w, (left, right) in zip(loads, ends, strict=True):
            push = w * span / 2.0 + (left - right) / span
            back = w * span - push
            middle = push * (push / w) / 2.0 - left if w > 0.0 else 0.0
            rows.append((left - push * face + w * face**2 / 2.0, middle, right - back * face + w * face**2 / 2.0, left))
        return rows

    full = frame([1.0] * count)
    pattern = v["live_load"] > 0.75 * v["dead_load"] * (1.0 + 1e-9) and v["loading"] == "patterns"
    odd = frame([0.75 * (i % 2 == 0) for i in range(count)]) if pattern else full
    even = frame([0.75 * (i % 2 == 1) for i in range(count)]) if pattern else full

    def support(i):
        near = frame([0.75 * (j in (i - 1, i)) for j in range(count)]) if pattern else full
        return max(max(rows[i - 1][2], rows[i][0]) for rows in (full, near))

    first = frame([0.75 * (j == 0) for j in range(count)]) if pattern else full
    end = max(rows[0][1] for rows in (full, odd))
    outer = max(rows[0][0] for rows in (full, first))
    clear = span - 2.0 * face
    static = (dead + live) * clear**2 / 8.0
    total = full[0][1] + (full[0][0] + full[0][2]) / 2.0
    result = {
        "outer_moment": outer / 1e6,
        "end_span_moment": end / 1e6,
        "first_inner_moment": support(1) / 1e6,
        "column_moment": max(rows[0][3] for rows in (full, first)) / 1e6,
        "static_moment": static / 1e6,
        "end_span_sum": total / 1e6,
        "slab_stiffness": same * inertia / 1e3,
        "column_stiffness": columns / 1e3,
        "torsion_stiffness": torsion / 1e3,
        "joint_stiffness": joint / 1e3,
        "torsion_constant": constant,
        "carry_over": cross / same,
        "design_load": (dead + live) * 1000.0 / across,
    }
    if count >= 3:
        result["inner_span_moment"] = max(rows[1][1] for rows in (full, even)) / 1e6
    if count >= 4:
        result["inner_support_moment"] = support(2) / 1e6
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Flat plate by the equivalent frame method (ACI 318-95)",
        version="1.0.0",
        summary="Moments of a flat plate over equal spans from a frame with equivalent columns, for all spans loaded and for loads on part of the spans, to ACI 318-95, 13.7.",
        keywords=(
            "equivalent frame method",
            "flat plate",
            "two-way slab",
            "equivalent column",
            "torsional member",
            "pattern loading",
            "critical section",
            "ACI 318",
            "等代框架法",
            "无梁楼盖",
            "板柱结构",
            "等效柱",
            "活荷载不利布置",
            "美标双向板",
        ),
        inputs=(
            positive(
                "span",
                "Span of the slab in the direction of the frame, between the middles of the columns.",
                "m",
                "l_1",
            ),
            positive("cross_span", "Width of the strip, between the middles of the panels on both sides.", "m", "l_2"),
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            positive("column_along", "Size of the columns along the frame.", "mm", "c_1"),
            positive("column_across", "Size of the columns across the frame.", "mm", "c_2"),
            positive("height_below", "Storey height below the slab, from middle to middle of the slabs.", "m", "H_1"),
            positive("height_above", "Storey height above the slab. Leave it out for a roof.", "m", "H_2", False),
            Param("spans", "Number of equal spans.", whole=True, unit="1", symbol="n", hard_min=2.0, hard_max=20.0),
            positive("dead_load", "Dead load on the floor, without load factor.", "kN/m**2", "q_D"),
            not_negative("live_load", "Live load on the floor, without load factor.", "kN/m**2", "q_L"),
            FC,
            positive(
                "column_strength",
                "Cylinder strength of the concrete of the columns, if it differs.",
                "MPa",
                "f_cc",
                False,
            ),
            Param(
                "loading",
                "patterns: also three quarters of the live load on part of the spans, if it is above three quarters of the dead load. full: all spans loaded, for live loads that always act everywhere.",
                kind="choice",
                choices=("patterns", "full"),
                default="patterns",
                default_reason="13.7.6.3",
            ),
            Param(
                "dead_factor",
                "Load factor of the dead load.",
                unit="1",
                symbol="γ_D",
                default=1.4,
                default_reason="9.2.1",
                hard_min=0.9,
                hard_max=1.6,
            ),
            Param(
                "live_factor",
                "Load factor of the live load.",
                unit="1",
                symbol="γ_L",
                default=1.7,
                default_reason="9.2.1",
                hard_min=1.0,
                hard_max=1.8,
            ),
        ),
        outputs=(
            Output("outer_moment", "Hogging moment at the face of the outer column.", "kN*m", "M_e"),
            Output("end_span_moment", "Largest sagging moment in the end span.", "kN*m", "M_p1"),
            Output("first_inner_moment", "Hogging moment at the first inner column, at its face.", "kN*m", "M_n1"),
            Output("inner_span_moment", "Largest sagging moment in the second span. Needs 3 spans.", "kN*m", "M_p2"),
            Output(
                "inner_support_moment",
                "Hogging moment at the face of the second inner column. Needs 4 spans.",
                "kN*m",
                "M_n2",
            ),
            Output("column_moment", "Moment that the outer columns above and below take together.", "kN*m", "M_c"),
            Output("static_moment", "Total static moment of a panel.", "kN*m", "M_o"),
            Output(
                "end_span_sum", "Sagging plus mean hogging moment of the end span with all spans loaded.", "kN*m", "M_t"
            ),
            Output("slab_stiffness", "Stiffness of the slab over its modulus of elasticity.", "cm**3", "K_s"),
            Output("column_stiffness", "Stiffness of the columns at a joint, the same way.", "cm**3", "K_c"),
            Output(
                "torsion_stiffness", "Stiffness of the twisted strips beside a column, the same way.", "cm**3", "K_t"
            ),
            Output("joint_stiffness", "Stiffness of the equivalent column, the same way.", "cm**3", "K_ec"),
            Output("torsion_constant", "Torsional constant of the strip.", "mm**4", "C_t"),
            Output("carry_over", "Carry-over factor of the slab.", "1", "k_o"),
            Output("design_load", "Factored load.", "kN/m**2", "q_u"),
        ),
        formulas=(
            "1/K_ec = 1/K_c + 1/K_t, K_t = 2·9·C_t/[l_2·(1 − c_2/l_2)³]",
            "C_t = (1 − 0.63·x/y)·x³·y/3, x and y are the smaller and larger one of h and c_1",
            "I_s = l_2·h³/12, over the columns I_s/(1 − c_2/l_2)²",
            "columns: I = c_2·c_1³/12, rigid within the slab, fixed at the far ends",
            "K_s, K_c and k_o from the integrals of 1/I along the members",
            "moments of the frame by slope deflection, with K_ec at each joint",
            "moments at the face of the column, at most 0.175·l_1 from its middle",
            "q_L > 0.75·q_D: also γ_D·q_D everywhere with 0.75·γ_L·q_L on the worst spans",
            "M_o = q_u·l_2·l_n²/8, l_n = l_1 − c_1 ≥ 0.65·l_1, q_u = γ_D·q_D + γ_L·q_L",
        ),
        assumptions=(
            "All spans and all columns are equal. The slab has no beams, drop panels or column heads.",
            "The floor is loaded alone, with the far ends of the columns fixed (13.7.2.5).",
            "The section of the slab counts uncracked.",
        ),
        limitations=(
            SCOPE_CODES,
            "For loads from above only. Side loads need cracked stiffnesses (13.5.1.2).",
            "If the panels meet the limits of 13.6.1, the moments may be made smaller so that M_t is not above M_o (13.7.7.4).",
            "Split the moments to column and middle strips with the shares of R-3206.",
        ),
        sources=(
            aci318("13.7", "Equivalent frame method."),
            aci318("R13.7.5", "Stiffness of the twisted strips."),
            aci318("13.0", "Torsional constant."),
        ),
        related=(
            "mechanical/R-3206",
            "mechanical/R-3307",
            "mechanical/R-3203",
            "mechanical/R-7306",
        ),
        formula=_formula,
    )
)
