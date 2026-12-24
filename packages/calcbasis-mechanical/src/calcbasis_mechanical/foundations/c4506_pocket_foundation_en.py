"""mechanical/C-4506 — Pocket foundation of a precast column (Eurocode 2)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import en1992
from ._gb import not_negative, positive

CALC_ID = "mechanical/C-4506"
SCOPE = "Follows EN 1992-1-1:2004 with its recommended values. The National Annex may set others."


def _formula(v, ctx):
    side, depth = v["column_depth"] / 1000.0, v["pocket_depth"] / 1000.0
    force, shear, moment = v["axial_force"], v["shear_force"], v["moment"]
    if v["surface"] == "keyed":
        lap, gap = v["lap_length"], v["bar_gap"]
        if lap is None or gap is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a keyed pocket needs lap_length and bar_gap.",
                hint="lap_length is l_0 of mechanical/C-1412, bar_gap the distance between the bars of the column and of the pocket.",
            )
        needed = lap + gap
        if v["pocket_depth"] < needed * (1.0 - 1e-9):
            ctx.warn("pocket_too_shallow", f"The bars need {needed:.4g} mm of lap.")
        return {"needed_lap": needed, "lap_utilization": 100.0 * needed / v["pocket_depth"]}
    if depth < 1.2 * side * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a smooth pocket must be at least 1.2 times as deep as the column side.",
            hint="Make the pocket deeper, or give it keyed walls.",
        )
    mu, width, strength = v["friction"], v["column_width"], v["tie_strength"]
    if mu is None or width is None or strength is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a smooth pocket needs friction, column_width and tie_strength.",
            hint="The code allows a friction of 0.3 at most; 0 is on the safe side.",
        )
    level = shear
    if v["base_friction"] == "yes":
        level = (shear + mu * force) / (1.0 + mu * mu)
    lower = (moment + shear * depth - level * (0.9 * depth + mu * side / 2.0)) / (0.8 * depth + mu * side)
    if lower < 0.0:
        if v["base_friction"] == "yes":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the moment is too small to use the full friction at the base.",
                hint="Set base_friction to no.",
            )
        lower = 0.0
    upper = lower + level
    base = force - mu * (upper - lower)
    if base < 0.0:
        ctx.warn(
            "pull_out",
            "The friction holds the whole load and the column can be pulled out. Check the pocket for uplift.",
        )
    return {
        "upper_force": upper,
        "lower_force": lower,
        "base_force": base,
        "column_shear": max(shear, abs(upper - shear)),
        "contact_pressure": 1000.0 * upper / (0.2 * depth * width),
        "top_ties": 1000.0 * upper / strength,
        "wall_moment": 0.9 * depth * upper,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pocket foundation of a precast column (Eurocode 2)",
        version="1.0.0",
        summary="Forces between a precast column and its pocket with smooth walls, the ties for them, and the lap of a pocket with keyed walls, to EN 1992-1-1, 10.9.6.",
        keywords=(
            "预制柱插入杯口 杯壁受力",
            "杯壁受多大的力",
            "pocket foundation",
            "socket foundation",
            "precast column",
            "smooth pocket",
            "keyed pocket",
            "lap length",
            "friction",
            "杯口基础",
            "欧标杯口",
            "预制柱",
            "光滑杯壁",
            "键槽杯壁",
            "Eurocode 2",
            "EN 1992",
        ),
        inputs=(
            Param(
                "surface",
                "Walls of the pocket: smooth, or keyed with indentations so that column and pocket act as one.",
                kind="choice",
                choices=("smooth", "keyed"),
            ),
            positive("column_depth", "Side of the column along the moment.", "mm", "h"),
            positive("pocket_depth", "Depth of the column in the pocket.", "mm", "l"),
            not_negative("axial_force", "Design axial force of the column.", "kN", "F_v"),
            not_negative("moment", "Design moment of the column at the top of the pocket.", "kN*m", "M"),
            not_negative("shear_force", "Design shear force there, turning the same way as the moment.", "kN", "F_h"),
            Param(
                "friction",
                "Coefficient of friction between column, filling and pocket, at most 0.3. A smaller value gives larger forces.",
                unit="1",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_max=0.3,
            ),
            Param(
                "base_friction",
                "Whether friction below the column helps against the shear.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="without it the force at the top of the pocket is usually larger",
            ),
            positive("column_width", "Side of the column across the moment.", "mm", "b", False),
            positive("tie_strength", "Design strength of the ties around the top of the pocket.", "MPa", "f_yd", False),
            positive(
                "lap_length", "Lap length l_0 of the bars by EN 1992-1-1, 8.7, for a keyed pocket.", "mm", "l_0", False
            ),
            not_negative(
                "bar_gap",
                "Horizontal distance between the bars of the column and those of the pocket, for a keyed pocket.",
                "mm",
                "s",
                False,
            ),
        ),
        outputs=(
            Output("upper_force", "Force on the wall at the top of the pocket.", "kN", "F_1"),
            Output("lower_force", "Force on the wall at the bottom of the pocket.", "kN", "F_2"),
            Output("base_force", "Force below the column.", "kN", "F_3"),
            Output("column_shear", "Largest shear of the column in the pocket.", "kN", "V_c"),
            Output(
                "contact_pressure", "Pressure of the upper force on the filling, over 0.2 of the depth.", "kPa", "σ_1"
            ),
            Output("top_ties", "Ties for the upper force, in both walls along the moment together.", "mm**2", "A_s"),
            Output("wall_moment", "Moment of the upper force at the bottom of the pocket.", "kN*m", "M_w"),
            Output("needed_lap", "Lap length that a keyed pocket needs.", "mm", "l_s"),
            Output("lap_utilization", "Needed lap over the pocket depth.", "percent", "η_s"),
        ),
        formulas=(
            "F_1 = F_2 + H",
            "H = F_h, or (F_h + μ·F_v)/(1 + μ²) with base friction",
            "F_2 = (M + F_h·l − H·(0.9·l + μ·h/2))/(0.8·l + μ·h) ≥ 0",
            "F_3 = F_v − μ·(F_1 − F_2)",
            "V_c = max(F_h, |F_1 − F_h|), σ_1 = F_1/(0.2·l·b)",
            "A_s = F_1/f_yd, M_w = 0.9·l·F_1",
            "keyed: l_s = l_0 + s ≤ l",
        ),
        assumptions=(
            "F_1 acts at 0.1·l below the top and F_2 at 0.1·l above the bottom of the column (Figure 10.7).",
            "The force below the column acts at its middle.",
            "The upper force spreads over 0.2·l. The code does not give this length.",
        ),
        limitations=(
            SCOPE,
            "Check the walls for M_w, the anchorage of their bars, the shear of the column in the pocket and the punching of the slab.",
            "For a smooth pocket the punching load is the whole column load.",
            "Keyed walls also need a check of the shear between column and pocket.",
        ),
        sources=(
            en1992(
                "10.9.6, Figure 10.7",
                "Forces in a smooth pocket, least depth, friction, and the lap of a keyed pocket.",
            ),
        ),
        related=(
            "mechanical/C-4504",
            "mechanical/C-4505",
            "mechanical/C-1412",
            "mechanical/C-4301",
        ),
        formula=_formula,
    )
)
