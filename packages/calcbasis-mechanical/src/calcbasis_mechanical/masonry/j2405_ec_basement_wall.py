"""mechanical/J-2405 — masonry basement wall under earth pressure (Eurocode 6)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_DESIGN_STRENGTH, EC_SCOPE, en1996_3, scope_error

CALC_ID = "mechanical/J-2405"


def _formula(v, ctx):
    height, fill, thickness = v["height"], v["fill_height"], v["wall_thickness"]
    if height > 2.6 * (1.0 + 1e-9) or thickness < 200.0 * (1.0 - 1e-9):
        raise scope_error(
            CALC_ID,
            "this method holds for walls up to 2.6 m high and from 200 mm thick.",
            "Use a full analysis with mechanical/J-2401.",
        )
    if fill > height * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the fill is higher than the wall.", "Use a full analysis.")
    distance = v["cross_wall_distance"]
    factor = 20.0 if distance is None else min(max(60.0 - 20.0 * distance / height, 20.0), 40.0)
    needed = v["soil_weight"] * height * fill**2 / (factor * thickness / 1000.0)
    allowed = thickness * v["strength"] / 3.0
    out = {
        "force_needed": needed,
        "force_allowed": allowed,
        "needed_ratio": needed / v["smallest_force"],
        "allowed_ratio": v["largest_force"] / allowed,
        "factor": factor,
    }
    out["utilization"] = max(out["needed_ratio"], out["allowed_ratio"])
    if out["needed_ratio"] > 1.0:
        ctx.warn("too_little_load", "The vertical load is too small to hold the wall against the earth.")
    if out["allowed_ratio"] > 1.0:
        ctx.warn("overloaded", "The vertical load is above what the wall carries.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Masonry basement wall under earth pressure (Eurocode 6)",
        version="1.0.0",
        summary="Simplified check of a masonry basement wall: smallest vertical load that keeps the earth back, and largest that the wall may carry.",
        keywords=(
            "basement wall",
            "earth pressure",
            "cellar wall",
            "retaining",
            "backfill",
            "地下室墙",
            "土压力",
            "覆土",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "height",
                "Clear height of the basement wall, up to 2.6 m.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fill_height",
                "Height of the wall below the ground.",
                unit="m",
                symbol="h_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Thickness of the wall, 200 mm or more.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "soil_weight",
                "Weight of the soil per cubic metre.",
                unit="kN/m**3",
                symbol="ρ_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            EC_DESIGN_STRENGTH,
            Param(
                "largest_force",
                "Largest design load per metre at half height of the fill.",
                unit="kN/m",
                symbol="N_max",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "smallest_force",
                "Smallest design load per metre at half height of the fill.",
                unit="kN/m",
                symbol="N_min",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cross_wall_distance",
                "Distance between cross walls or other stiffeners. Without it none count.",
                unit="m",
                symbol="b_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Larger of the two ratios.", "1", "u"),
            Output("force_needed", "Vertical load per metre that keeps the wall from bending out.", "kN/m", "N_req"),
            Output("force_allowed", "Largest vertical load per metre.", "kN/m", "N_lim"),
            Output("needed_ratio", "Load needed over smallest load.", "1", "u_min"),
            Output("allowed_ratio", "Largest load over load allowed.", "1", "u_max"),
            Output("factor", "Factor for the cross walls, 20 to 40.", "1", "β"),
        ),
        formulas=(
            "N_max ≤ N_lim = t·f_d/3",
            "N_min ≥ N_req = ρ_e·h·h_e²/(β·t)",
            "β = 20 for b_c ≥ 2·h, 60 − 20·b_c/h between, 40 for b_c ≤ h",
        ),
        assumptions=(
            "The floor over the basement holds the top of the wall and stands before the fill goes in.",
            "The ground is level or falls away from the wall, and no water presses on it.",
            "The load on the ground beside the wall is at most 5 kN/m², and no single load above 15 kN stands within 1.5 m.",
        ),
        limitations=(
            EC_SCOPE,
            "The wall must not slide on a damp proof course; the method counts on a friction of 0.6.",
            "Not for a wall with water pressure or for retaining walls with a free top.",
        ),
        sources=(en1996_3("4.5", "Equations 4.11 and 4.12 and their conditions."),),
        related=(
            "mechanical/J-2401",
            "mechanical/J-2404",
            "mechanical/J-1101",
            "mechanical/J-2407",
        ),
        formula=_formula,
    )
)
