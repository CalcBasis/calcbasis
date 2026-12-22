"""mechanical/L-3309 — onset wind velocity of galloping, EN 1991-1-4 Annex E.2."""

from __future__ import annotations

from dataclasses import replace

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_wind import DAMPING, DENSITY, FREQUENCY, MASS, en1991_1_4, interpolate, length, need, scruton

CALC_ID = "mechanical/L-3309"
UNKNOWN_FACTOR = 10.0  # E.2.2(1)
RECTANGLE = ((1 / 3, 0.4), (1 / 2, 0.7), (2 / 3, 1.0), (1.0, 1.2), (1.5, 1.7), (2.0, 2.0))  # Table E.7, rectangles


def instability_factor(v) -> float:
    if v["section"] == "unknown":
        return UNKNOWN_FACTOR
    if v["section"] == "given":
        need(v, CALC_ID, ("instability_factor",), "section given")
        return v["instability_factor"]
    need(v, CALC_ID, ("depth",), "a rectangular section")
    ratio = v["depth"] / v["width"]
    if not 1 / 3 - 1e-9 <= ratio <= 2.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: d/b = {ratio:.3g} is outside 1/3 to 2; the code does not allow extrapolation.",
            hint="Use section unknown (a_G = 10) or given.",
        )
    return interpolate(RECTANGLE, ratio)


def _formula(v, ctx):
    b, n = v["width"], v["natural_frequency"]
    ag = instability_factor(v)
    sc = scruton(v["log_decrement"], v["equivalent_mass"], v["air_density"], b)
    onset = 2.0 * sc / ag * n * b
    use = 1.25 * v["mean_velocity"] / onset
    if use >= 1.0:
        ctx.warn("galloping", "v_CG does not exceed 1.25 v_m: galloping is possible at the design wind velocity.")
    out = {"onset_velocity": onset, "utilization": use, "scruton_number": sc, "factor": ag}
    if v["critical_velocity"] is not None:
        out["interaction_ratio"] = onset / v["critical_velocity"]
        if 0.7 < out["interaction_ratio"] < 1.5:
            ctx.warn(
                "interaction",
                "v_CG/v_crit is between 0.7 and 1.5: vortex shedding and galloping are likely to interact; the code "
                "recommends specialist advice.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Galloping onset wind velocity (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Onset wind velocity of galloping v_CG = 2 Sc n b/a_G by EN 1991-1-4 Annex E.2, the check "
            "v_CG > 1.25 v_m and the warning when it lies close to the critical velocity of vortex shedding. The "
            "factor a_G is interpolated for rectangles, given, or 10 when unknown."
        ),
        keywords=(
            "EN 1991-1-4",
            "galloping",
            "onset velocity",
            "aeroelastic instability",
            "aG",
            "驰振",
            "驰振起振风速",
            "气动弹性失稳",
        ),  # fmt: skip
        inputs=(
            Param(
                "section",
                "rectangular, given (your own a_G) or unknown (a_G = 10).",
                kind="choice",
                choices=("rectangular", "given", "unknown"),
            ),  # fmt: skip
            length("width", "Width b of the section across the wind.", "b"),
            length("depth", "Depth d of a rectangular section along the wind.", "d", required=False),
            Param(
                "instability_factor",
                "Factor of galloping instability, for section given (Table E.7).",
                symbol="a_G",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),  # fmt: skip
            FREQUENCY,
            replace(DAMPING, required=True),
            replace(MASS, required=True),
            Param(
                "mean_velocity",
                "Mean wind velocity at the height where galloping is expected.",
                unit="m/s",
                symbol="v_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "critical_velocity",
                "Critical velocity of vortex shedding (mechanical/L-3306), for the interaction check.",
                unit="m/s",
                symbol="v_crit",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),  # fmt: skip
            DENSITY,
        ),
        outputs=(
            Output("onset_velocity", "Onset wind velocity of galloping.", "m/s", "v_CG"),
            Output("utilization", "1.25 v_m over v_CG; must stay below 1.", "1", "1.25 v_m/v_CG"),
            Output("scruton_number", "Scruton number.", "1", "Sc"),
            Output("factor", "Factor of galloping instability used.", "1", "a_G,used"),
            Output("interaction_ratio", "Onset velocity over critical velocity.", "1", "v_CG/v_crit"),
        ),
        formulas=(
            "Sc = 2 δ_s m_e/(ρ b²)",
            "v_CG = 2 Sc n_y b/a_G",
            "v_CG > 1.25 v_m",
        ),
        assumptions=(
            "Rectangles are interpolated through the points of Table E.7, also between d/b = 2/3 and 1 where the "
            "table changes orientation.",
        ),
        limitations=(
            "Other sections of Table E.7, and iced cables, need a_G as an input.",
            "Coupled cylinders, interference galloping, divergence and flutter are not covered.",
        ),
        sources=(
            en1991_1_4(
                "Annex E.2.2, expressions (E.18) to (E.20), Table E.7; E.1.3.3 expression (E.4)",
                "a_G = 10 when no factor is known; rectangle values of Table E.7 with linear interpolation.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-3306", "mechanical/L-3305"),
        formula=_formula,
    )
)
