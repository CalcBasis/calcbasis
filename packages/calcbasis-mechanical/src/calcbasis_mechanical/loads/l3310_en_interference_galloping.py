"""mechanical/L-3310 — interference galloping of free-standing cylinders, EN 1991-1-4 Annex E.3."""

from __future__ import annotations

import math
from dataclasses import replace

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_wind import DAMPING, DENSITY, FREQUENCY, MASS, en1991_1_4, length, scruton

CALC_ID = "mechanical/L-3310"


def _formula(v, ctx):
    b, ratio = v["diameter"], v["spacing"] / v["diameter"]
    if ratio >= 3.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a/b = {ratio:.3g}; interference galloping is estimated for a/b < 3 only.",
            hint="Check vortex shedding of the row instead.",
        )
    if ratio < 1.0:
        raise CalcError("out_of_scope", f"{CALC_ID}: the cylinders overlap (a < b).", hint="a is a centre distance.")
    sc = scruton(v["log_decrement"], v["equivalent_mass"], v["air_density"], b)
    velocity = 3.5 * v["natural_frequency"] * b * math.sqrt(ratio * sc / v["stability_parameter"])
    out = {"critical_velocity": velocity, "scruton_number": sc, "spacing_ratio": ratio}
    if v["mean_velocity"] is not None:
        out["velocity_ratio"] = velocity / v["mean_velocity"]
        if out["velocity_ratio"] <= 1.25:
            ctx.warn(
                "galloping",
                "The critical velocity is not more than 1.25 v_m, the margin E.2 asks for in classical galloping.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Interference galloping of cylinders (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Critical wind velocity of interference galloping for two or more free-standing cylinders that stand less "
            "than three diameters apart without being connected, v_CIG = 3.5 n b √((a/b) Sc/a_IG), by EN 1991-1-4 "
            "Annex E.3."
        ),
        keywords=(
            "EN 1991-1-4",
            "interference galloping",
            "twin chimneys",
            "cylinder group",
            "干扰驰振",
            "双烟囱",
            "成组圆柱驰振",
        ),  # fmt: skip
        inputs=(
            length("diameter", "Diameter of the cylinders.", "b"),
            length("spacing", "Centre distance of the cylinders.", "a"),
            FREQUENCY,
            replace(DAMPING, required=True),
            replace(MASS, required=True),
            Param(
                "mean_velocity",
                "Mean wind velocity at the top, for comparison.",
                unit="m/s",
                symbol="v_m",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),  # fmt: skip
            Param(
                "stability_parameter",
                "Combined stability parameter.",
                symbol="a_IG",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=3.0,
                default_reason="Value given in E.3(2).",
            ),  # fmt: skip
            DENSITY,
        ),
        outputs=(
            Output("critical_velocity", "Critical velocity of interference galloping.", "m/s", "v_CIG"),
            Output("velocity_ratio", "Critical velocity over mean velocity.", "1", "v_CIG/v_m"),
            Output("scruton_number", "Scruton number.", "1", "Sc"),
            Output("spacing_ratio", "Spacing over diameter.", "1", "a/b", intermediate=True),
        ),
        formulas=("Sc = 2 δ_s m_e/(ρ b²)", "v_CIG = 3.5 n_y b √((a/b) Sc/a_IG), a/b < 3"),
        assumptions=(
            "Wind at the critical angle of about 10° to the line through the cylinders.",
            "E.3 states no margin on v_m; the warning uses the 1.25 of expression (E.19).",
        ),
        limitations=(
            "Coupling the cylinders avoids interference galloping, but classical galloping of the coupled group must "
            "then be checked (E.2.3).",
        ),
        sources=(en1991_1_4("Annex E.3, expression (E.23), Figure E.5", "a_IG = 3.0, valid for a/b < 3."),),
        related=("mechanical/L-3309", "mechanical/L-3306", "mechanical/L-3209"),
        formula=_formula,
    )
)
