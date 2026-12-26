"""mechanical/J-7602 — glued lap, scarf or finger joint in tension."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TIMBER_STATICS, missing, scope_error

CALC_ID = "mechanical/J-7602"


def _need(v, *names):
    if any(v[name] is None for name in names):
        raise missing(CALC_ID, f"this joint needs {' and '.join(names)}.", "Give the sizes of the joint.")


def _formula(v, ctx):
    force, area = 1000.0 * v["force"], v["width"] * v["thickness"]
    share, use = 1.0, 0.0
    out = {}
    if v["joint"] == "finger":
        _need(v, "finger_length", "pitch", "tip_width")
        if v["tip_width"] >= v["pitch"] / 2.0:
            raise scope_error(
                CALC_ID, "the tips are as wide as half the pitch, so no flanks are left.", "Check tip_width and pitch."
            )
        share = 1.0 - v["tip_width"] / v["pitch"]
        out["net_share"] = share
        glued = 2.0 * v["finger_length"] / v["pitch"] * area
    elif v["joint"] == "scarf":
        _need(v, "slope", "cross_tension")
        slant = 1.0 + v["slope"] ** 2
        glued = area * math.sqrt(slant)
        out["glue_tension"] = force / area / slant
        use = out["glue_tension"] / v["cross_tension"]
    else:
        _need(v, "lap_length")
        glued = v["width"] * v["lap_length"] * (1.0 if v["glue_lines"] == "one" else 2.0)
        if v["glue_lines"] == "one":
            ctx.warn(
                "bends",
                "Two lapped boards pull off centre, which bends them and peels the glue. Use two glue lines, or add screws.",
            )
    shear = force / area * v["slope"] / slant if v["joint"] == "scarf" else force / glued
    use += shear / v["glue_strength"]
    wood = force / (area * share)
    out |= {"glue_shear": shear, "wood_stress": wood, "glue_area": glued}
    out["utilization"] = max(use, wood / v["tensile_strength"])
    out["capacity"] = v["force"] / out["utilization"]
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The joint is not strong enough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Glued lap, scarf or finger joint in tension",
        version="1.0.0",
        summary="Stress in the glue lines and in the weakened wood of a glued lap, scarf or finger joint that carries tension.",
        keywords=(
            "glue line",
            "finger joint",
            "scarf joint",
            "lap joint",
            "adhesive",
            "胶缝",
            "指接",
            "斜接",
            "搭接",
            "胶缝剪应力",
            "截面削弱",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "joint",
                "finger: finger joint. scarf: two slopes glued together. lap: boards glued side by side.",
                kind="choice",
                choices=("finger", "scarf", "lap"),
            ),
            Param("force", "Design tension.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param("width", "Width of the board.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "thickness",
                "Thickness of the board, for a lap the thinner one.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tensile_strength",
                "Design tensile strength of the wood along the grain.",
                unit="MPa",
                symbol="f_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "glue_strength",
                "Design shear strength of the glue line, not above that of the wood.",
                unit="MPa",
                symbol="f_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cross_tension",
                "Design tensile strength across the grain, for a scarf.",
                unit="MPa",
                symbol="f_t90",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "finger_length",
                "Length of the fingers.",
                unit="mm",
                symbol="l_j",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pitch",
                "Distance of the fingers.",
                unit="mm",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("tip_width", "Width of a finger tip.", unit="mm", symbol="b_t", required=False, hard_min=0.0),
            Param(
                "slope",
                "Length of a scarf for each unit of its thickness, for example 10.",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lap_length",
                "Length of the lap.",
                unit="mm",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "glue_lines",
                "Glue lines of a lap: 1 for two boards, 2 for a board between two others.",
                kind="choice",
                choices=("one", "two"),
                required=False,
                default="one",
                default_reason="two boards",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization, the largest of the checks. Safe up to 1.", "1", "u"),
            Output("capacity", "Tension that the joint carries.", "kN", "N_u"),
            Output("glue_shear", "Mean shear stress in the glue lines.", "MPa", "τ_g"),
            Output("glue_tension", "Tension at right angles to the glue line of a scarf.", "MPa", "σ_90"),
            Output("wood_stress", "Stress in the weakened wood.", "MPa", "σ_t"),
            Output("net_share", "Share of the section left at the finger tips.", "1", "v"),
            Output("glue_area", "Area of the glue lines.", "mm**2", "A_g"),
        ),
        formulas=(
            "finger: σ_t = N/(b·t·(1 - b_t/p)), τ_g = N·p/(2·b·t·l_j)",
            "scarf: τ_g = N/(b·t)·n/(1 + n²), σ_90 = N/(b·t)/(1 + n²), τ_g/f_g + σ_90/f_t90 ≤ 1",
            "lap: τ_g = N/(m·b·l)",
        ),
        assumptions=(
            "Even shear stress along the glue line. Near the ends of a long lap the true stress is higher.",
            "The flanks of the fingers are so steep that they carry the force in shear alone.",
            "Tension across the glue line and shear of a scarf add up on a straight line.",
        ),
        limitations=(
            "Only statics. The strength of the glue line has to come from tests or from the approval of the glue, and a factory joint from its own tests, see mechanical/J-5009.",
            "Glued joints that are loaded for long, get wet or hot, or are glued on site need lower values or fasteners that carry the load alone.",
        ),
        sources=(TIMBER_STATICS,),
        related=(
            "mechanical/J-5009",
            "mechanical/J-6001",
            "mechanical/J-7603",
        ),
        formula=_formula,
    )
)
