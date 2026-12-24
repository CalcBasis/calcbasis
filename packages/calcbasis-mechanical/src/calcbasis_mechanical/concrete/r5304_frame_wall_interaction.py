"""mechanical/R-5304 — Frames and walls that carry lateral load together."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-5304"


def _formula(v, ctx):
    high = v["height"]
    wall, frame, link = v["wall_stiffness"], v["frame_stiffness"], v["beam_stiffness"]
    soft = frame + link
    k = math.sqrt(soft / wall)
    number = k * high
    base, shape = v["base_shear"], v["load_shape"]
    if number < 0.05:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the frames are too soft to help the walls.",
            hint="Give the whole load to the walls.",
        )

    def load(z):
        """Shear force of the load above height z and its first two derivatives."""
        if shape == "point":
            return base, 0.0, 0.0
        if shape == "uniform":
            return base * (1.0 - z / high), -base / high, 0.0
        return base * (1.0 - (z / high) ** 2), -2.0 * base * z / high**2, -2.0 * base / high**2

    def part(z):
        s, s1, s2 = load(z)
        return (s + s2 / k**2) / soft, s1 / soft

    end = math.exp(-number)
    low, slope = -part(0.0)[0], -part(high)[1] / k
    # slope of the building = part + a·exp(-k(H - z)) + c·exp(-k·z), zero at the base, no curvature at the top
    c = (low - slope * end) / (1.0 + end * end)
    a = slope + c * end

    def angle(z):
        value, first = part(z)
        up, down = math.exp(-k * (high - z)), math.exp(-k * z)
        return value + a * up + c * down, first + k * (a * up - c * down)

    # the largest slope: a coarse search, then halving on the curvature
    steps = 400
    best = max(range(steps + 1), key=lambda n: angle(n * high / steps)[0])
    under, over = max(best - 1, 0) * high / steps, min(best + 1, steps) * high / steps
    for _ in range(60):
        mid = (under + over) / 2.0
        if angle(mid)[1] > 0.0:
            under = mid
        else:
            over = mid
    place = (under + over) / 2.0
    largest = angle(place)[0]
    moment = wall * angle(0.0)[1]
    whole = {"point": base * high, "uniform": base * high / 2.0, "triangle": 2.0 * base * high / 3.0}[shape]
    result = {
        "stiffness_number": number,
        "wall_moment": moment,
        "wall_moment_share": 100.0 * moment / whole,
        "largest_frame_shear": frame * largest,
        "largest_frame_place": place,
        "frame_share": 100.0 * frame * largest / base,
        "sway": 1000.0 * (whole - moment) / soft,
        "largest_drift": 1000.0 * largest,
        "drift_ratio": 1.0 / largest,
        "top_wall_shear": load(high)[0] - frame * angle(high)[0],
    }
    if link > 0.0:
        result["beam_restraint"] = link * largest
    if v["level"] is not None:
        if v["level"] > high * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: level is above height.",
                hint="It is the height of the section above the base.",
            )
        now, bend = angle(min(v["level"], high))
        shear = load(min(v["level"], high))[0]
        result.update({"frame_shear": frame * now, "wall_shear": shear - frame * now, "wall_moment_level": wall * bend})
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Frames and walls that carry lateral load together",
        version="1.0.0",
        summary="Shear forces, wall moment and sway of a building in which walls and frames carry the lateral load together, with a floor that joins them in every storey (continuous medium method).",
        keywords=(
            "frame wall interaction",
            "dual system",
            "shear cantilever",
            "flexural cantilever",
            "storey drift",
            "lateral load",
            "框架剪力墙",
            "协同工作",
            "刚度特征值",
            "铰接体系",
            "刚接体系",
            "层间位移",
        ),
        inputs=(
            positive("base_shear", "Lateral load on the building, all of it.", "kN", "V_0"),
            Param(
                "load_shape",
                "uniform: even load, as from wind on a low building. triangle: load that grows evenly from zero at the base, as from an earthquake. point: one force at the top.",
                kind="choice",
                choices=("uniform", "triangle", "point"),
            ),
            positive("height", "Height of the building.", "m", "H"),
            positive("wall_stiffness", "Bending stiffness of all walls together, E·I.", "kN*m**2", "EI"),
            positive(
                "frame_stiffness",
                "Shear stiffness of all frames together: shear force for a storey slope of 1. It is the sum of the column stiffnesses times the storey height.",
                "kN",
                "C_f",
            ),
            zero(
                "beam_stiffness",
                "Restraint of the beams that are fixed to the walls, for a slope of 1, spread over the height.",
                "kN",
                "C_b",
                "pinned links between walls and frames",
            ),
            not_negative("level", "Height above the base at which you want the forces.", "m", "z", False),
        ),
        outputs=(
            Output(
                "stiffness_number",
                "Number for the frame against the wall. Small: the walls govern. Large: the frames govern.",
                "1",
                "λ",
            ),
            Output("wall_moment", "Moment of the walls at the base.", "kN*m", "M_w"),
            Output("wall_moment_share", "Part of the overturning moment that the walls take there.", "percent", "p_M"),
            Output("largest_frame_shear", "Largest shear force of the frames.", "kN", "V_fmax"),
            Output("largest_frame_place", "Height of this shear force and of the largest drift.", "m", "z_m"),
            Output("frame_share", "Largest shear force of the frames over the base shear.", "percent", "p_f"),
            Output("sway", "Sway at the top.", "mm", "Δ"),
            Output("largest_drift", "Largest storey drift per metre of height.", "mm/m", "θ_max"),
            Output("drift_ratio", "Height over the largest drift.", "1", "n_θ"),
            Output(
                "top_wall_shear",
                "Shear force of the walls at the top. Negative: the frames push the walls back.",
                "kN",
                "V_wt",
            ),
            Output(
                "beam_restraint",
                "Largest moment per metre of height from the beams that are fixed to the walls.",
                "kN*m/m",
                "m_b",
            ),
            Output("frame_shear", "Shear force of the frames at the level z.", "kN", "V_f"),
            Output("wall_shear", "Shear force of the walls there.", "kN", "V_w"),
            Output("wall_moment_level", "Moment of the walls there.", "kN*m", "M_z"),
        ),
        formulas=(
            "λ = H·√((C_f + C_b)/EI)",
            "EI·θ″ − (C_f + C_b)·θ = −V(z), θ(0) = 0, θ′(H) = 0",
            "V_f = C_f·θ, V_w = V − V_f, m_b = C_b·θ",
            "M_w = EI·θ′(0), M_z = EI·θ′(z)",
            "p_M = M_w/M_0, p_f = V_fmax/V_0",
            "Δ = (M_0 − M_w)/(C_f + C_b)",
            "n_θ = 1/θ_max",
            "V(z): V_0·(1 − z/H) uniform, V_0·(1 − z²/H²) triangle, V_0 point",
            "M_0 = V_0·H/2 uniform, 2·V_0·H/3 triangle, V_0·H point",
        ),
        assumptions=(
            "Stiff floors join walls and frames in every storey, and the building does not twist.",
            "The stiffness is the same over the whole height, and walls and frames are fixed at the base.",
        ),
        limitations=(
            "Elastic theory without a design code. Raise the shear force of the frames as the code asks, for example with R-5305.",
            "The shear deformation of the walls and the length change of the columns are left out.",
            "With beams that are fixed to the walls, the shear force of the walls includes the part from their restraint.",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-5302",
            "mechanical/R-5301",
            "mechanical/R-5305",
        ),
        formula=_formula,
    )
)
