"""mechanical/C-5302 — Strip of a flexible raft below columns (IS 2950)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import not_negative, positive
from ._raft import SPRINGS, is2950

CALC_ID = "mechanical/C-5302"
SCOPE = "Follows IS 2950 (Part 1):1981 with Amendment 1 of 1988."


def _formula(v, ctx):
    rows, k = v["columns"], v["subgrade_modulus"] * 1000.0
    width, stiff = v["width"], v["bending_stiffness"] * 1000.0
    loads = [r["load"] for r in rows]
    spans = [r["span"] for r in rows[:-1]]
    if any(s <= 0.0 for s in spans):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: every column but the last needs its distance to the next one.",
            hint="Give 0 only in the last row.",
        )
    lam = (k * width / (4.0 * stiff)) ** 0.25
    if min(spans) < 1.75 / lam * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a span below {1.75 / lam:.4g} m (1.75/λ) makes the strip rigid.",
            hint="Use a straight line of soil pressure, mechanical/C-4405.",
        )
    for i, span in enumerate(spans):
        if min(loads[i], loads[i + 1]) < 0.8 * max(loads[i], loads[i + 1]) * (1.0 - 1e-9):
            ctx.warn(
                "loads_differ",
                "Loads of neighbouring columns differ by more than 20 %. The standard then asks for the theory of plates or beams on springs.",
            )
            break
        if i and min(span, spans[i - 1]) < 0.8 * max(span, spans[i - 1]) * (1.0 - 1e-9):
            ctx.warn(
                "spans_differ", "Neighbouring spans differ by more than 20 %. The method is made for even spacing."
            )
            break
    last = len(loads) - 1
    pressure, moment = [0.0] * (last + 1), [0.0] * (last + 1)
    before, after = [0.0] * (last + 1), [0.0] * (last + 1)
    for i in range(1, last):
        left, right, load = spans[i - 1], spans[i], loads[i]
        mean = (left + right) / 2.0
        moment[i] = -load / (4.0 * lam) * (0.24 * lam * mean + 0.16)
        pressure[i] = 5.0 * load / mean + 48.0 * moment[i] / mean**2
        before[i] = 2.0 * load * right / (left * mean) - pressure[i] * mean / left
        after[i] = 2.0 * load * left / (right * mean) - pressure[i] * mean / right
    tips = []
    for i, span, low, over in (
        (0, spans[0], before[1], v["overhang_1"]),
        (last, spans[-1], after[last - 1], v["overhang_2"]),
    ):
        load = loads[i]
        first = load / (4.0 * lam) * (0.13 * lam * span + 1.06 * lam * over - 0.50)
        rest = 4.0 * load - low * span
        second = rest / (4.0 * over + span) * over**2 / 2.0
        size = min(first, second)
        near = (rest - 6.0 * size / over) / (over + span)
        tip = 3.0 * size / over**2 - near / 2.0
        if size <= 0.0 or tip < 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the overhang of {over:g} m is too short for the formulas of the end column.",
                hint="Make it longer, or use a beam on springs (mechanical/C-5004).",
            )
        moment[i], pressure[i] = -size, near
        tips.append(tip)
    after[0], before[last] = before[1], after[last - 1]
    fields = []
    for i, span in enumerate(spans):
        low = (after[i] + before[i + 1]) / 2.0
        free = span**2 / 48.0 * (pressure[i] + 4.0 * low + pressure[i + 1])
        fields.append(free + (moment[i] + moment[i + 1]) / 2.0)
    lowest = min(*before[1:], *after[:-1])
    if lowest < 0.0:
        ctx.warn(
            "lift_off", "The pressure between two columns falls below zero. The spans are too long for this method."
        )
    return {
        "characteristic": lam,
        "rigid_span": 1.75 / lam,
        "largest_pressure": max(*pressure, *tips) / width,
        "smallest_pressure": min(lowest, *tips) / width,
        "column_moment": min(moment[1:-1]),
        "end_moment_1": moment[0],
        "end_moment_2": moment[-1],
        "span_moment": max(fields),
        "smallest_span_moment": min(fields),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Strip of a flexible raft below columns (IS 2950)",
        version="1.0.0",
        summary="Soil pressures and moments of a raft strip or a strip footing below a row of columns by the simplified method for flexible foundations of IS 2950 (Part 1):1981, Appendix E.",
        keywords=(
            "flexible raft",
            "IS 2950",
            "strip method",
            "contact pressure",
            "column strip",
            "combined footing",
            "negative moment",
            "柔性筏板",
            "印度规范筏基",
            "条带法",
            "基底反力",
            "柱下弯矩",
            "跨中弯矩",
        ),
        inputs=(
            Param(
                "columns",
                "Columns from one end of the strip to the other.",
                kind="table",
                min_rows=3,
                max_rows=30,
                fields=(
                    positive("load", "Load of the column.", "kN", "P_i"),
                    not_negative("span", "Distance to the next column; 0 in the last row.", "m", "l_i"),
                ),
            ),
            positive("overhang_1", "Length of the strip beyond the middle of the first column.", "m", "C_1"),
            positive("overhang_2", "Length beyond the middle of the last column.", "m", "C_2"),
            positive("width", "Width of the strip.", "m", "B"),
            positive("bending_stiffness", "Bending stiffness E·I of the strip.", "MN*m**2", "EI"),
            positive("subgrade_modulus", "Modulus of subgrade reaction for this width (C-5002).", "MN/m**3", "k"),
        ),
        outputs=(
            Output("characteristic", "Characteristic coefficient of the strip.", "1/m", "λ"),
            Output("rigid_span", "Largest span at which the strip still counts as rigid.", "m", "l_rig"),
            Output("largest_pressure", "Largest soil pressure.", "kPa", "p_max"),
            Output("smallest_pressure", "Smallest soil pressure.", "kPa", "p_min"),
            Output(
                "column_moment",
                "Largest moment below an inner column; negative means tension at the bottom.",
                "kN*m",
                "M_i",
            ),
            Output("end_moment_1", "Moment below the first column.", "kN*m", "M_e1"),
            Output("end_moment_2", "Moment below the last column.", "kN*m", "M_e2"),
            Output("span_moment", "Largest moment in the middle of a span, tension at the top.", "kN*m", "M_m"),
            Output("smallest_span_moment", "Smallest moment in the middle of a span.", "kN*m", "M_m,min"),
        ),
        formulas=(
            "λ = (k·B/(4·EI))^(1/4), l ≥ 1.75/λ",
            "M_i = −P_i/(4·λ)·(0.24·λ·l + 0.16), p_i = 5·P_i/l + 48·M_i/l²",
            "p_ml = 2·P_i·l_r/(l_l·l) − p_i·l/l_l, l = (l_l + l_r)/2",
            "M_e = −min(P/(4·λ)·(0.13·λ·l_1 + 1.06·λ·C − 0.5), (4·P − p_m·l_1)/(4·C + l_1)·C²/2)",
            "p_e = (4·P + 6·M_e/C − p_m·l_1)/(C + l_1), p_c = −3·M_e/C² − p_e/2",
            "M_m = l²/48·(p_l + 4·p_m + p_r) + (M_l + M_r)/2",
        ),
        assumptions=(
            "The pressure is largest below the columns, smallest in the middle of the spans, and straight between them.",
            SPRINGS,
            "For the end column formula (a) is printed without its minus sign. It is read as the size of a moment with tension at the bottom, like formula (b) after the amendment.",
        ),
        limitations=(
            SCOPE,
            "The structure is flexible: relative stiffness below 0.5 (mechanical/C-5007).",
            "The signs of this page follow the standard: negative moments below the columns pull at the bottom of the strip.",
            "The shear of the strip and its bars follow by IS 456 (mechanical/C-1405, C-1407).",
        ),
        sources=(is2950("5.2.1, Appendices C and E, with Amendment 1", "Conditions, pressures and moments."),),
        related=(
            "mechanical/C-5007",
            "mechanical/C-5004",
            "mechanical/C-4404",
            "mechanical/C-4405",
        ),
        formula=_formula,
    )
)
