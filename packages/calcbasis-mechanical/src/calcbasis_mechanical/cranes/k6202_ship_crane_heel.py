"""mechanical/K-6202 — loads on a ship crane from heel, trim and motion (BV NR526)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BUREAU, GRAVITY, STATICS, bureau, optional_zero, positive

CALC_ID = "mechanical/K-6202"


def _formula(v, ctx):
    heel, trim = v["heel"], v["trim"]
    lean = math.hypot(heel, trim)
    s = math.sin(math.radians(lean))
    up, hoist = v["vertical_factor"], v["hoist_factor"]
    own_up = 0.55 + 0.45 * up
    side = max(s * (0.75 + 0.25 * up), s + 0.30 * (up - 1.0))
    own_side = s + 0.15 * (up - 1.0)
    reach, turn = v["load_radius"], (math.pi / 30.0 * v["slewing_speed"]) ** 2
    brake = v["slewing_acceleration"] / GRAVITY
    hung = (v["load_mass"] + v["block_mass"]) * GRAVITY
    vertical = up * hoist * hung
    radial = (side + turn * reach / GRAVITY + (hoist - 1.0) * s) * hung
    tangent = (side + brake + (hoist - 1.0) * s) * hung
    down, out_, across = vertical, radial, tangent
    lever, tall = v["head_height"], vertical * reach
    radial_turn, across_turn, twist = radial * lever, tangent * lever, tangent * reach
    for r in v["parts"]:
        weight, x, z = r["mass"] * GRAVITY, r["radius"], r["height"]
        fz = own_up * weight
        fx = (own_side + turn * abs(x) / GRAVITY) * weight
        fy = (own_side + brake * abs(x) / reach) * weight
        down, out_, across, tall = down + fz, out_ + fx, across + fy, tall + fz * x
        radial_turn, across_turn, twist = radial_turn + fx * z, across_turn + fy * z, twist + fy * abs(x)
    duty = v["duty_factor"]
    return {
        "lean_angle": lean,
        "load_side_factor": side,
        "own_vertical_factor": own_up,
        "own_side_factor": own_side,
        "load_vertical": vertical,
        "load_radial": radial,
        "load_tangential": tangent,
        "vertical_force": duty * down,
        "radial_force": duty * out_,
        "tangential_force": duty * across,
        "moment_out": duty * (tall + radial_turn),
        "moment_in": duty * (tall - radial_turn),
        "moment_plane": duty * tall,
        "moment_side": duty * across_turn,
        "moment_resultant": duty * math.hypot(tall, across_turn),
        "slewing_moment": duty * twist,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Loads on a ship crane from heel and trim",
        version="1.0.0",
        summary="Vertical, radial and sideways forces of a crane on a ship that heels and trims, with ship motion, hoisting and slewing, and the moments at its foot, by Bureau Veritas rules NR526.",
        keywords=(
            "ship crane heel and trim loads",
            "deck crane moment at pedestal",
            "ship motion crane acceleration factors",
            "船用起重机 横倾 纵倾 载荷",
            "甲板起重机 底座 弯矩",
            "船舶横摇纵摇 起重机 载荷系数",
        ),
        inputs=(
            positive("load_mass", "Safe working load.", "t", "SWL"),
            optional_zero(
                "block_mass", "Hook block and other fixed parts at the hook.", "t", "m_0", "part of the load"
            ),
            positive("load_radius", "Radius of the load from the slewing axis.", "m", "x_0"),
            positive("head_height", "Height of the jib head above the section you check.", "m", "z_0"),
            Param(
                "parts",
                "Parts of the crane: jib, tower, machinery, counterweight.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    Param("mass", "Mass of the part.", unit="t", symbol="m_i", hard_min=0.0),
                    Param("radius", "Its centre from the slewing axis. Negative behind it.", unit="m", symbol="x_i"),
                    Param("height", "Its centre above the section you check.", unit="m", symbol="z_i", hard_min=0.0),
                ),
            ),
            Param(
                "heel",
                "Heel angle of the ship.",
                unit="deg",
                symbol="φ",
                default=5.0,
                default_reason="harbour value of NR526",
                hard_min=0.0,
                hard_max=30.0,
            ),
            Param(
                "trim",
                "Trim angle of the ship.",
                unit="deg",
                symbol="θ",
                default=2.0,
                default_reason="harbour value of NR526",
                hard_min=0.0,
                hard_max=30.0,
            ),
            Param(
                "vertical_factor",
                "Factor for vertical ship motion on the load.",
                symbol="α_CZ",
                default=1.0,
                default_reason="harbour conditions",
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param("hoist_factor", "Dynamic hoisting coefficient.", symbol="ψ_CZ", hard_min=1.0, hard_max=5.0),
            Param("duty_factor", "Duty coefficient.", symbol="ψ_0", hard_min=1.0, hard_max=2.0),
            optional_zero("slewing_speed", "Slewing speed.", "rpm", "N", "no slewing", hard_max=20.0),
            optional_zero(
                "slewing_acceleration",
                "Sideways acceleration of the jib head at start or stop.",
                "m/s**2",
                "γ_0",
                "no slewing",
            ),
        ),
        outputs=(
            Output("lean_angle", "Heel and trim together.", "deg", "λ"),
            Output("load_side_factor", "Side force of the load over its weight, from the ship.", "1", "α_CX"),
            Output("own_vertical_factor", "Vertical factor for the parts of the crane.", "1", "α_GZ"),
            Output("own_side_factor", "Side factor for the parts of the crane.", "1", "α_GX"),
            Output("load_vertical", "Vertical force of the load.", "kN", "S_Z0"),
            Output("load_radial", "Force of the load along the jib.", "kN", "S_X0"),
            Output("load_tangential", "Force of the load across the jib.", "kN", "S_Y0"),
            Output("vertical_force", "Vertical force of all, with the duty coefficient.", "kN", "Q"),
            Output("radial_force", "Force along the jib of all, with the duty coefficient.", "kN", "H_X"),
            Output("tangential_force", "Force across the jib of all, with the duty coefficient.", "kN", "H_Y"),
            Output("moment_out", "Case Ia: moment when the ship leans toward the load.", "kN*m", "M_Ia"),
            Output("moment_in", "Case Ib: moment when the ship leans away from the load.", "kN*m", "M_Ib"),
            Output("moment_plane", "Case II: moment in the plane of the jib.", "kN*m", "M_II"),
            Output("moment_side", "Case II: moment across the jib.", "kN*m", "M_s"),
            Output("moment_resultant", "Case II: both together.", "kN*m", "M_R"),
            Output("slewing_moment", "Case II: moment about the slewing axis.", "kN*m", "M_t"),
        ),
        formulas=(
            "λ = √(φ² + θ²), α_GZ = 0.55 + 0.45·α_CZ",
            "α_CX = max[sin λ·(0.75 + 0.25·α_CZ), sin λ + 0.30·(α_CZ − 1)], α_GX = sin λ + 0.15·(α_CZ − 1)",
            "ψ_X(x) = (π·N/30)²·x/g, ψ_Y(x) = γ_0·x/(x_0·g)",
            "F = (SWL + m_0)·g, S_Z0 = α_CZ·ψ_CZ·F, S_X0 = [α_CX + ψ_X(x_0) + (ψ_CZ − 1)·sin λ]·F, S_Y0 with ψ_Y(x_0)",
            "S_Zi = α_GZ·m_i·g, S_Xi = [α_GX + ψ_X(x_i)]·m_i·g, S_Yi = [α_GX + ψ_Y(x_i)]·m_i·g",
            "Q = ψ_0·Σ S_Z, H_X = ψ_0·Σ S_X, H_Y = ψ_0·Σ S_Y",
            "M_Ia = ψ_0·Σ (S_Z·x + S_X·z), M_Ib = ψ_0·Σ (S_Z·x − S_X·z)",
            "M_II = ψ_0·Σ S_Z·x, M_s = ψ_0·Σ S_Y·z, M_R = √(M_II² + M_s²), M_t = ψ_0·Σ S_Y·|x|",
        ),
        assumptions=(
            "The side force of the load acts at the jib head, because the rope pulls there.",
            "The side force of every part acts in the same direction, also behind the slewing axis. This is on the safe side.",
            "The formula for the side factor of the parts is the one for early design.",
        ),
        limitations=(
            BUREAU,
            "At sea enter heel, trim and the vertical factor from a motion study. The defaults are for harbour work.",
            "Wind is not included. The rules add it without the duty coefficient.",
            "The rules also ask for checks of the stowed crane at sea.",
        ),
        sources=(
            bureau(
                "chapter 2, section 2, [2.2], [3] and [4]",
                "Angles for harbour work, factors for ship motion, forces, and load cases Ia, Ib and II.",
            ),
            STATICS,
        ),
        related=("mechanical/K-6201", "mechanical/K-6205", "mechanical/K-6001", "mechanical/K-7003"),
        formula=_formula,
    )
)
