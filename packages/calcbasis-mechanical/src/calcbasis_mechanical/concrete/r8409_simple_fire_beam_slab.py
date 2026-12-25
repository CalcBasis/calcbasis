"""mechanical/R-8409 — Beam or slab in a fire, simple method (EN 1992-1-2)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._fire_en import SCOPE_FIRE, en1992_fire
from ._prestress import interpolate

CALC_ID = "mechanical/R-8409"


def _hot(temperature):
    """k_s of Figure 5.1, curve 1 (bars)."""
    return interpolate(((350.0, 1.0), (500.0, 0.6), (700.0, 0.1), (1200.0, 0.0)), temperature)


def _formula(v, ctx):
    load, span = v["fire_load"], v["span"]
    heat = v["bar_temperature"]
    share = _hot(heat)
    boost = v["steel_factor"] / v["fire_steel_factor"]
    spare = min(v["steel_ratio"], 1.3)
    inner = boost * share * v["cold_moment"] * spare
    ends = []
    for side in ("left", "right"):
        cold = v[f"{side}_moment"]
        if cold == 0.0:
            ends.append(0.0)
            continue
        d, a = v["support_depth"], v["support_axis"]
        if d is None or a is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a moment at a support needs support_depth and support_axis.",
                hint="Give the effective depth there and the axis distance of the bottom bars.",
            )
        if a >= d:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: support_axis must be below support_depth.",
                hint="It is the distance from the bottom face to the bars.",
            )
        ends.append(boost * cold * min(v[f"{side}_steel_ratio"], 1.3) * (d - a) / d)
    if v["top_bar_temperature"] is not None:
        ends = [x * _hot(v["top_bar_temperature"]) for x in ends]
    whole = load * span**2 / 8.0
    carried = 2.0 / span**2 * (math.sqrt(inner + ends[0]) + math.sqrt(inner + ends[1])) ** 2
    if carried <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at these temperatures the bars have no strength left.",
            hint="Check the bar temperatures; the strength of steel ends at 1200 °C.",
        )
    result = {
        "utilization": 100.0 * load / carried,
        "fire_moment": whole,
        "span_strength": inner,
        "load_strength": carried,
        "bar_factor": share,
        "largest_moment_free": inner / whole * 100.0,
    }
    if ends[0] > 0.0:
        result["left_strength"] = ends[0]
    if ends[1] > 0.0:
        result["right_strength"] = ends[1]
    if max(ends) > 0.0:
        result["anchor_factor"] = boost * v["fire_concrete_factor"] / v["concrete_factor"]
        if v["top_bar_temperature"] is None:
            ctx.warn(
                "top_bars_unknown",
                "The strength at the supports holds only if the top bars there stay at or below 350 °C. Check this temperature.",
            )
    if load > carried * (1.0 + 1e-9):
        ctx.warn("overloaded", "The load in the fire is above the strength. Put the bars deeper or use more of them.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam or slab in a fire, simple method (EN 1992-1-2)",
        version="1.0.1",
        summary="Bending strength in a fire of beams and slabs with mostly even loads from their strength when cold and the temperature of the bars, for single and continuous spans, by Annex E of EN 1992-1-2.",
        keywords=(
            "fire",
            "simplified method",
            "continuous beam",
            "slab",
            "bar temperature",
            "redistribution",
            "Annex E",
            "EN 1992-1-2",
            "Eurocode 2",
            "欧标",
            "抗火",
            "连续梁",
            "简化方法",
        ),
        inputs=(
            positive(
                "fire_load", "Design load in the fire. For a slab the load on a strip of one metre.", "kN/m", "w_fi"
            ),
            positive("span", "Effective span.", "m", "l"),
            positive(
                "cold_moment", "Design moment in the span when cold, for which the bars were chosen.", "kN*m", "M_Ed"
            ),
            Param(
                "steel_ratio",
                "Given over needed bars in the span. Above 1.3 it counts as 1.3.",
                unit="1",
                symbol="r_s",
                default=1.0,
                default_reason="no spare bars",
                hard_min=0.5,
                hard_max=10.0,
            ),
            positive(
                "bar_temperature",
                "Mean temperature of the bottom bars in the span at the end of the fire.",
                "degC",
                "θ",
            ),
            zero(
                "left_moment",
                "Design moment at the left support when cold, as a positive number.",
                "kN*m",
                "M_1",
                "a support that turns freely",
            ),
            zero("right_moment", "The same at the right support.", "kN*m", "M_2", "a support that turns freely"),
            Param(
                "left_steel_ratio",
                "Given over needed top bars at the left support.",
                unit="1",
                symbol="r_1",
                default=1.0,
                default_reason="no spare bars",
                hard_min=0.5,
                hard_max=10.0,
            ),
            Param(
                "right_steel_ratio",
                "The same at the right support.",
                unit="1",
                symbol="r_2",
                default=1.0,
                default_reason="no spare bars",
                hard_min=0.5,
                hard_max=10.0,
            ),
            positive("support_depth", "Effective depth at the supports.", "mm", "d", False),
            positive(
                "support_axis",
                "Distance from the bottom face to the centre of the bottom bars, as the fire table asks for.",
                "mm",
                "a",
                False,
            ),
            positive(
                "top_bar_temperature",
                "Temperature of the top bars at the supports. Above 350 °C it lowers the strength there.",
                "degC",
                "θ_t",
                False,
            ),
            Param(
                "steel_factor",
                "Partial factor of the steel when cold.",
                unit="1",
                symbol="γ_s",
                default=1.15,
                default_reason="normal design",
                hard_min=1.0,
                hard_max=1.3,
            ),
            Param(
                "fire_steel_factor",
                "Partial factor of the steel in the fire.",
                unit="1",
                symbol="γ_sfi",
                default=1.0,
                default_reason="recommended value",
                hard_min=0.9,
                hard_max=1.2,
            ),
            Param(
                "concrete_factor",
                "Partial factor of the concrete when cold.",
                unit="1",
                symbol="γ_c",
                default=1.5,
                default_reason="normal design",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "fire_concrete_factor",
                "Partial factor of the concrete in the fire.",
                unit="1",
                symbol="γ_cfi",
                default=1.0,
                default_reason="recommended value",
                hard_min=0.9,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("utilization", "Load over strength.", "percent", "η"),
            Output("load_strength", "Largest even load in the fire.", "kN/m", "w_R"),
            Output("span_strength", "Bending strength in the span in the fire.", "kN*m", "M_Rs"),
            Output("left_strength", "Bending strength at the left support in the fire.", "kN*m", "M_R1"),
            Output("right_strength", "Bending strength at the right support in the fire.", "kN*m", "M_R2"),
            Output("fire_moment", "Moment of the load on a single span.", "kN*m", "M_fi"),
            Output(
                "largest_moment_free",
                "Strength in the span over this moment. At 100 % the supports are not needed.",
                "percent",
                "p_s",
            ),
            Output("bar_factor", "Strength of the bottom bars over that when cold.", "1", "k_s"),
            Output(
                "anchor_factor",
                "Anchorage length of the top bars in the fire over the design length when cold.",
                "1",
                "r_l",
            ),
        ),
        formulas=(
            "M_fi = w_fi·l²/8",
            "k_s from curve 1 of Figure 5.1: 1.0 up to 350 °C, 0.6 at 500 °C, 0.1 at 700 °C, 0 at 1200 °C",
            "M_Rs = γ_s/γ_sfi·k_s·M_Ed·min(r_s, 1.3)",
            "M_R1 = γ_s/γ_sfi·M_1·min(r_1, 1.3)·(d − a)/d, M_R2 in the same way; times k_s of the top bars if they are hotter than 350 °C",
            "w_R = 2/l²·(√(M_Rs + M_R1) + √(M_Rs + M_R2))²",
            "r_l = γ_s/γ_sfi·γ_cfi/γ_c",
        ),
        assumptions=(
            "The load is mostly even.",
            "The beam or slab can turn enough at the supports to pass moments on. The span then fails with hinges at the supports and in the span.",
        ),
        limitations=(
            SCOPE_FIRE,
            "The axis distance of the bottom bars should be the one that the tables of the code ask for, or less than it only as far as this page checks.",
            "Not for continuous beams that are narrower than 200 mm near the supports and at the same time lower than twice the least width of Table 5.5, column 5.",
            "The top bars must be anchored over the whole length on which the supports pull at the top in the fire. This length is longer than when cold.",
            "You need the temperature of the bars, for example from Annex A of the code.",
        ),
        sources=(
            en1992_fire("Annex E, Expressions (E.1) to (E.5)", "Simple method for beams and slabs."),
            en1992_fire("Figure 5.1, curve 1", "Strength of hot bars."),
        ),
        related=(
            "mechanical/R-8406",
            "mechanical/R-8407",
            "mechanical/R-8404",
            "mechanical/R-8401",
        ),
        formula=_formula,
    )
)
