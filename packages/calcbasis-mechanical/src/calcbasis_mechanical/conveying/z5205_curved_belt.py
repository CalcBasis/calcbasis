"""mechanical/Z-5205 — pull of a side flexing belt or chain through curves."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CHAIN_GUIDE, CURVE_PULL, MODULAR_CURVE, G, scope_error

CALC_ID = "mechanical/Z-5205"


def _formula(v, ctx):
    rows, half = v["sections"], v["belt_width"] / 2.0
    edge = v["friction"] if v["curve_friction"] is None else v["curve_friction"]
    for i, row in enumerate(rows, 1):
        curve = row["angle"] > 0.0
        if curve == (row["length"] > 0.0) or curve != (row["radius"] > 0.0):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: section {i} must be a straight part (length) or a curve (angle and radius).",
                hint="Put a straight part after a curve into its own row.",
            )
        if curve and row["radius"] <= half:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: section {i} turns inside the belt.", hint="Give the radius at the middle."
            )

    worst, press = 0.0, 0.0

    def run(pull: float, mass: float, parts) -> float:
        nonlocal worst, press
        drag = v["friction"] * mass * G
        for row in parts:
            if row["angle"] > 0.0:
                radius, turn = row["radius"] / 1000.0, math.radians(row["angle"])
                if edge * turn > 50.0:
                    raise scope_error(CALC_ID, "friction in this curve is far too high.", "Check the friction factor.")
                pull = pull * math.exp(edge * turn) + drag * radius / edge * math.expm1(edge * turn)
                worst, press = max(worst, pull), max(press, pull / radius)
            else:
                pull += drag * row["length"]
        return pull

    tail = run(v["slack_pull"], v["belt_line_mass"], rows[::-1])
    drive = run(tail, v["belt_line_mass"] + v["product_load"], rows)
    out = {
        "tail_pull": tail,
        "drive_pull": drive,
        "effective_pull": drive - v["slack_pull"],
        "total_angle": sum(row["angle"] for row in rows),
    }
    if out["total_angle"] > 0.0:
        out["greatest_curve_pull"] = worst
        out["edge_force"] = press
        inner = min(row["radius"] for row in rows if row["angle"] > 0.0) - half
        out["smallest_inner_radius"] = inner
        if v["radius_factor"] is not None:
            out["least_inner_radius"] = v["radius_factor"] * v["belt_width"]
            if inner < out["least_inner_radius"] * (1.0 - 1e-12):
                ctx.warn("curve_too_tight", "A curve is tighter than this belt can bend.")
    if v["speed"] is not None:
        out["power"] = out["effective_pull"] * v["speed"] / 60000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pull of a side flexing belt or chain through curves",
        version="1.0.0",
        summary="Pull of a side flexing belt or chain along a level conveyor of straights and curves, for the return and the carrying strand, with the pressure on the inner rail and the least inner radius.",
        keywords=(
            "side flexing chain",
            "radius belt",
            "curve conveyor pull",
            "inner radius",
            "corner track",
            "turn disc",
            "转弯网带",
            "转弯链",
            "侧弯链",
            "弯道拉力",
            "最小转弯半径",
        ),
        inputs=(
            Param(
                "sections",
                "Sections from the tail to the drive: a straight part has an angle of 0 and a length, a curve has an angle and a radius at the middle of the belt; enter 0 for the rest.",
                kind="table",
                fields=(
                    Param("length", "Length of a straight part.", unit="m", symbol="l", hard_min=0.0),
                    Param("angle", "Angle of a curve.", unit="deg", symbol="θ", hard_min=0.0, hard_max=360.0),
                    Param("radius", "Radius at the middle of the belt.", unit="mm", symbol="R", hard_min=0.0),
                ),
                min_rows=1,
                max_rows=50,
            ),
            Param("belt_width", "Width of the belt.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "belt_line_mass",
                "Mass of the belt or chain per length.",
                unit="kg/m",
                symbol="m_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("product_load", "Products per length.", unit="kg/m", symbol="q", hard_min=0.0),
            Param(
                "friction",
                "Friction factor below belt and products.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "curve_friction",
                "Friction factor at the inner edge.",
                symbol="μ_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "slack_pull",
                "Pull of the return strand where it leaves the drive.",
                unit="N",
                symbol="F_0",
                required=False,
                default=0.0,
                default_reason="slack belt",
                hard_min=0.0,
            ),
            Param(
                "speed", "Belt speed.", unit="m/min", symbol="v", required=False, hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "radius_factor",
                "Least inner radius over belt width, from the belt maker.",
                symbol="k_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("tail_pull", "Pull at the tail end.", "N", "F_t"),
            Output("drive_pull", "Pull at the drive.", "N", "F_d"),
            Output("effective_pull", "Effective pull at the drive shaft.", "N", "F_U"),
            Output("greatest_curve_pull", "Greatest pull at the end of a curve.", "N", "F_c"),
            Output("edge_force", "Greatest force per length on an inner rail.", "N/m", "p_c"),
            Output("total_angle", "Sum of all curves.", "deg", "Σθ"),
            Output("smallest_inner_radius", "Smallest radius at the inner edge.", "mm", "R_i"),
            Output("least_inner_radius", "Least radius for this belt.", "mm", "R_min"),
            Output("power", "Power at the drive shaft.", "kW", "P"),
        ),
        formulas=(
            "straight: F_2 = F_1 + μ·m·g·l",
            "curve: F_2 = F_1·e^(μ_c·θ) + (μ/μ_c)·m·g·R·(e^(μ_c·θ) − 1)",
            "p_c = F_2/R, R_i = R − b/2 ≥ k_r·b",
            "F_U = F_d − F_0",
        ),
        assumptions=(
            "The conveyor is level and driven at its end; the return strand runs through the same curves.",
            "The belt lies against the inner rail over the whole curve.",
            "Left out, the friction at the inner edge equals that below the belt.",
        ),
        limitations=(
            "Accumulated products and slopes are not covered.",
            "Belts for curves carry less pull in the curve than on the straight: compare the greatest pull at the end of a curve with the value for curves of the belt maker.",
            "The guide of Forbo gives least inner radii of 1.4 to 2 times the width for its series.",
        ),
        sources=(
            CURVE_PULL,
            MODULAR_CURVE,
            CHAIN_GUIDE,
        ),
        related=(
            "mechanical/Z-5201",
            "mechanical/Z-5207",
            "mechanical/Z-5310",
        ),
        formula=_formula,
    )
)
