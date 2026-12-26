"""mechanical/Y-5501 — three-roll bending: roll setting, radius and springback."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SPRING_PLATE, THREE_ROLL, bisect, scope_error, spring_curvature

CALC_ID = "mechanical/Y-5501"


def _formula(v, ctx):
    thick, side, half = v["thickness"], 0.5 * v["side_roll"], 0.5 * v["roll_spacing"]
    if (v["finished_radius"] is None) == (v["down_travel"] is None):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: give either the finished radius or the travel.", hint="Leave one of them out."
        )
    if v["roll_spacing"] <= v["side_roll"]:
        raise scope_error(CALC_ID, "the side rolls touch each other.", "The spacing is between their axes.")
    limit = 0.0  # curvature at first yield
    if v["yield_strength"] is not None:
        limit = 2.0 * v["yield_strength"] / (v["elastic_modulus"] * 1000.0 * thick)
    out = {}
    if v["finished_radius"] is not None:
        wanted = 1.0 / (v["finished_radius"] + 0.5 * thick)
        curvature = wanted
        if limit > 0.0:
            curvature = bisect(lambda x: spring_curvature(x, limit) - wanted, limit, wanted + 1.5 * limit)
        loaded = 1.0 / curvature - 0.5 * thick
        if loaded <= 0.0:
            raise scope_error(CALC_ID, "the plate springs back too far for this radius.", "Check strength and modulus.")
        reach = loaded + thick + side
        if reach <= half:
            raise scope_error(CALC_ID, "the plate falls through between the side rolls.", "Set the side rolls closer.")
        travel = half**2 / (reach + math.sqrt(reach**2 - half**2))
        final = v["finished_radius"]
    else:
        travel, offset = v["down_travel"], thick + side
        loaded = (half**2 + (offset - travel) ** 2 - offset**2) / (2.0 * travel)
        reach = loaded + offset
        if loaded <= 0.0 or reach <= half or reach < travel:
            raise scope_error(CALC_ID, "the travel is too large for these rolls.", "Use less travel.")
        curvature = 1.0 / (loaded + 0.5 * thick)
        left = spring_curvature(curvature, limit) if limit > 0.0 else curvature
        if left <= 0.0:
            raise scope_error(CALC_ID, "the plate stays elastic and springs back flat.", "Use more travel.")
        final = 1.0 / left - 0.5 * thick
    if loaded < 0.5 * v["top_roll"] * (1.0 - 1e-9):
        raise scope_error(CALC_ID, "the radius under load is smaller than the top roll.", "Use a thinner top roll.")
    if limit > 0.0:
        out["elastic_radius"] = 1.0 / limit
        if limit / curvature > 0.5:
            ctx.warn("much_springback", "Half of the section or more stays elastic: the radius follows every scatter.")
    return out | {
        "travel": travel,
        "loaded_radius": loaded,
        "final_radius": final,
        "springback_ratio": (loaded + 0.5 * thick) / (final + 0.5 * thick),
        "contact_angle": math.degrees(math.asin(half / reach)),
        "fibre_strain": 50.0 * thick * curvature,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Three-roll bending: roll setting, radius and springback",
        version="1.0.0",
        summary="Down travel of the top roll of a symmetrical three-roll machine for a wanted radius, or the radius for a given travel, with the springback of the plate.",
        keywords=(
            "plate rolling",
            "three-roll bending",
            "roll bending",
            "springback",
            "卷板机",
            "三辊卷板",
            "压下量",
            "卷板回弹",
        ),
        inputs=(
            Param("thickness", "Thickness of the plate.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "top_roll", "Diameter of the top roll.", unit="mm", symbol="D_t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "side_roll",
                "Diameter of the two side rolls.",
                unit="mm",
                symbol="D_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roll_spacing",
                "Distance between the axes of the side rolls.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "finished_radius",
                "Inside radius wanted after unloading; leave out to have it computed.",
                unit="mm",
                symbol="R_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "down_travel",
                "Travel of the top roll from the point where it touches the flat plate; leave out to have it computed.",
                unit="mm",
                symbol="w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength of the plate; leave out to neglect the springback.",
                unit="MPa",
                symbol="Y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of the plate.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("travel", "Travel of the top roll.", "mm", "w_t"),
            Output("loaded_radius", "Inside radius between the rolls.", "mm", "R_1"),
            Output("final_radius", "Inside radius after unloading.", "mm", "R_f"),
            Output(
                "springback_ratio",
                "Radius under load over radius after unloading, at the middle of the plate.",
                "1",
                "K_s",
            ),
            Output("contact_angle", "Angle between the vertical and the line to a side roll.", "deg", "θ"),
            Output("fibre_strain", "Strain of the outer fibre under load.", "percent", "ε"),
            Output("elastic_radius", "Radius at the middle of the plate below which it starts to yield.", "mm", "R_e"),
        ),
        formulas=(
            "w = D_s/2 + R_1 + t − √((R_1 + t + D_s/2)² − (L/2)²)",
            "sin θ = L/(2·(R_1 + t + D_s/2))",
            "1/ρ_f = 1/ρ_1 − (1/R_e)·(1.5 − 0.5·(ρ_1/R_e)²), ρ = R + t/2",
            "R_e = E·t/(2·Y)",
        ),
        assumptions=(
            "The plate forms one arc between the side rolls, with the radius that it touches the top roll with.",
            "Ideally plastic plate, bent in one pass; for wide plate enter the modulus over 1 − ν².",
        ),
        limitations=(
            "Real plate is bent most under the top roll and less towards the side rolls: finite element results in the source give inside radii about a third smaller than this geometry. Set less travel at first and correct after measuring.",
            "Both ends stay straight over about half the roll spacing unless they are bent beforehand.",
            "Rolls deflect: wide plates need cambered rolls.",
        ),
        sources=(
            THREE_ROLL,
            SPRING_PLATE,
        ),
        related=(
            "mechanical/Y-5502",
            "mechanical/Y-5108",
            "mechanical/V-1015",
        ),
        formula=_formula,
    )
)
