"""mechanical/J-3705 — forces in a round masonry dome."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import missing, wrong

CALC_ID = "mechanical/J-3705"


def _forces(v, angle: float) -> tuple[float, float]:
    """Meridian and ring force in kN/m at an angle in radians."""
    size, start = v["radius"], math.radians(v["opening_angle"])
    down, plan = v["weight"] * size, v["snow"] * size
    across, begin = math.sin(angle) ** 2, math.sin(start) ** 2
    # cos a - cos b in this form keeps its digits near the top
    drop = 2.0 * math.sin((angle + start) / 2.0) * math.sin((angle - start) / 2.0)
    along = (down * drop + plan * (across - begin) / 2.0 + v["lantern"] * math.sin(start)) / across
    return along, down * math.cos(angle) + plan * math.cos(angle) ** 2 - along


def _neutral(v, foot: float) -> float | None:
    low, high = max(math.radians(v["opening_angle"]), 1e-4), foot
    if _forces(v, low)[1] <= 0.0 or _forces(v, high)[1] >= 0.0:
        return None
    for _ in range(80):
        middle = 0.5 * (low + high)
        if _forces(v, middle)[1] > 0.0:
            low = middle
        else:
            high = middle
    return math.degrees(0.5 * (low + high))


def _formula(v, ctx):
    foot = v["foot_angle"] if v["foot_angle"] is not None else v["angle"]
    if v["angle"] < v["opening_angle"] or v["angle"] > foot:
        raise wrong(
            CALC_ID, "the level is not between the opening and the foot.", "Check angle, opening_angle and foot_angle."
        )
    if v["lantern"] > 0.0 and v["opening_angle"] <= 0.0:
        raise missing(CALC_ID, "a lantern needs the angle of its opening.", "Give opening_angle.")
    along, around = _forces(v, math.radians(v["angle"]))
    out = {
        "meridian_force": along,
        "hoop_force": around,
        "meridian_stress": along / v["thickness"],
        "hoop_stress": around / v["thickness"],
    }
    end = math.radians(foot)
    at_foot, ring = _forces(v, end)[0], v["radius"] * math.sin(end)
    out["thrust"] = at_foot * math.cos(end)
    out["ring_tension"] = out["thrust"] * ring
    out["total_load"] = 2.0 * math.pi * ring * at_foot * math.sin(end)
    neutral = _neutral(v, end)
    if neutral is not None:
        out["neutral_angle"] = neutral
    if around < 0.0:
        ctx.warn(
            "rings_pull",
            "The ring pulls at this level. Masonry cracks there along the meridians unless a tie or bars carry the pull.",
        )
    if v["thickness"] > 0.1 * v["radius"] * 1000.0:
        ctx.warn(
            "thick_shell", "The shell is thicker than a tenth of its radius. Membrane forces are only a first guide."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Forces in a round masonry dome",
        version="1.0.0",
        summary="Forces along the meridians and the rings of a round dome under its weight, snow and a lantern, the angle where the rings begin to pull, and the tie ring that the foot needs.",
        keywords=(
            "dome",
            "cupola",
            "membrane theory",
            "hoop tension",
            "lantern",
            "tie ring",
            "砖石穹顶",
            "穹顶",
            "薄膜内力",
            "环向拉力",
            "拉环",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "radius",
                "Radius of the sphere, to the middle of the shell.",
                unit="m",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the shell.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "angle",
                "Angle from the top to the level that you look at.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "weight",
                "Weight of the shell for each square metre of its surface.",
                unit="kPa",
                symbol="g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "snow",
                "Snow or other load for each square metre of plan.",
                unit="kPa",
                symbol="p",
                required=False,
                default=0.0,
                default_reason="no snow",
                hard_min=0.0,
            ),
            Param(
                "opening_angle",
                "Angle from the top to the edge of the opening for the lantern. 0: closed dome.",
                unit="deg",
                symbol="θ_0",
                required=False,
                default=0.0,
                default_reason="closed dome",
                hard_min=0.0,
                hard_max=80.0,
            ),
            Param(
                "lantern",
                "Weight of the lantern for each metre of the edge of the opening.",
                unit="kN/m",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="no lantern",
                hard_min=0.0,
            ),
            Param(
                "foot_angle",
                "Angle from the top to the foot of the dome.",
                unit="deg",
                symbol="θ_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("meridian_force", "Force along the meridian, compression positive.", "kN/m", "N_θ"),
            Output("hoop_force", "Force along the ring, compression positive. Below 0 the ring pulls.", "kN/m", "N_φ"),
            Output("meridian_stress", "Stress along the meridian, compression positive.", "MPa", "σ_θ"),
            Output("hoop_stress", "Stress along the ring, compression positive.", "MPa", "σ_φ"),
            Output(
                "neutral_angle",
                "Angle where the ring force passes from push to pull, if it does above the foot.",
                "deg",
                "θ_n",
            ),
            Output("thrust", "Level push of the shell at the foot, outward.", "kN/m", "H"),
            Output("ring_tension", "Pull in a tie ring at the foot.", "kN", "T"),
            Output("total_load", "Load that the foot carries.", "kN", "W"),
        ),
        formulas=(
            "N_θ = (g·R·(cos θ_0 - cos θ) + p·R·(sin²θ - sin²θ_0)/2 + P·sin θ_0)/sin²θ",
            "N_φ = g·R·cos θ + p·R·cos²θ - N_θ",
            "H = N_θ·cos θ_f, T = H·R·sin θ_f at the foot",
        ),
        assumptions=(
            "Part of a sphere with even thickness. All loads are the same around the axis.",
            "The shell carries by forces in its own surface only, without bending.",
            "A tie ring at the foot takes the whole level push.",
        ),
        limitations=(
            "Only statics, no code check. Compare the stresses with the design strength of the masonry.",
            "Without ties an old dome cracks along the meridians below the neutral angle and then stands as a row of arches. Its push on the walls is then a little different; see mechanical/J-3701 for arches.",
            "Wind, uneven snow and movements of the supports are not covered.",
        ),
        sources=(
            Source(
                title="Structural mechanics, derived here",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Membrane forces of a sphere",
                note="Balance of the cap above the level gives the meridian force, balance across the shell gives the ring force.",
            ),
        ),
        related=(
            "mechanical/J-3701",
            "mechanical/J-3702",
            "mechanical/J-3704",
        ),
        formula=_formula,
    )
)
