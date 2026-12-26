"""mechanical/Z-5110 — belt over a knife edge: added pull, pressure and heat."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NOSE

CALC_ID = "mechanical/Z-5110"


def _formula(v, ctx):
    wrap = math.radians(v["wrap"])
    grow = math.exp(v["friction"] * wrap)
    noses = int(v["noses"])
    pull, rubbed, before = v["pull_before"], 0.0, 0.0
    for k in range(noses):
        before = pull + (v["run_between"] if k else 0.0)
        pull = before * grow
        rubbed += pull - before
    area = v["belt_width"] * v["nose_radius"]
    out = {
        "pull_after": pull,
        "added_pull": rubbed,
        "nose_load": math.hypot(pull - before, 2.0 * math.sqrt(pull * before) * math.sin(wrap / 2.0)),
        "greatest_pressure": pull / area,
        "heat": rubbed * v["speed"],
        "heat_density": 100.0 * (pull - before) * v["speed"] / (area * wrap),
        "pull_per_width": pull / v["belt_width"],
        "roller_pull": v["pull_before"] + (noses - 1) * v["run_between"],
    }
    if v["allowed_pull"] is not None and out["pull_per_width"] > v["allowed_pull"] * (1.0 + 1e-9):
        ctx.warn("pull_too_high", "The pull per width behind the nose is above the allowed one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Belt over a knife edge: added pull, pressure and heat",
        version="1.0.0",
        summary="Pull of a light belt after a fixed nose with a small radius, the force added to the drive for one or more noses, the pressure on the nose, its load, and the heat by friction.",
        keywords=(
            "knife edge",
            "nose bar",
            "small radius transfer",
            "belt friction heat",
            "刀口",
            "刀边",
            "小直径转向",
            "鼻杆",
            "摩擦发热",
        ),
        inputs=(
            Param(
                "pull_before",
                "Belt pull before the first nose.",
                unit="N",
                symbol="F_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("friction", "Friction factor between belt and nose.", symbol="μ", hard_min=0.0, hard_max=2.0),
            Param(
                "wrap",
                "Wrap on each nose.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "noses",
                "Number of equal noses one after the other.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one nose",
                hard_min=1.0,
                whole=True,
                hard_max=10.0,
            ),
            Param(
                "run_between",
                "Pull added by friction between two noses.",
                unit="N",
                symbol="F_r",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param("belt_width", "Width of the belt.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "nose_radius",
                "Radius of the nose to the inside of the belt.",
                unit="mm",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Belt speed.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "allowed_pull",
                "Allowed pull per width of the belt over a nose.",
                unit="N/mm",
                symbol="k_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pull_after", "Pull after the last nose.", "N", "F_2"),
            Output("added_pull", "Pull that the noses add.", "N", "ΔF"),
            Output("nose_load", "Load on the last nose.", "N", "F_N"),
            Output(
                "greatest_pressure", "Greatest pressure on a nose, where the belt leaves the last one.", "MPa", "p_max"
            ),
            Output("heat", "Heat of all noses.", "W", "P_h"),
            Output("heat_density", "Heat of the last nose per contact area.", "W/cm**2", "q"),
            Output("pull_per_width", "Pull per width after the last nose.", "N/mm", "k_2"),
            Output("roller_pull", "Pull behind if all noses turned without friction.", "N", "F_0"),
        ),
        formulas=(
            "F_after = F_before·exp(μ·β)",
            "p_max = F_2/(b·r), k_2 = F_2/b",
            "F_N = √(F_a² + F_2² − 2·F_a·F_2·cos β)",
            "P_h = v·Σ_i (F_after,i − F_before,i), q = 100·v·(F_2 − F_a)/(b·r·β)",
        ),
        assumptions=(
            "The belt slides over the whole wrap, and its stiffness adds no force.",
            "Friction stays the same around the nose.",
        ),
        limitations=(
            "The least radius for a belt is set by its maker.",
            "Friction falls or rises with heat: fast belts over fixed noses may melt their running side. A small turning roller avoids this.",
            "Stiff belts lift off sharp noses, which raises the pressure at the edges of the contact.",
        ),
        sources=(NOSE,),
        related=(
            "mechanical/Z-5101",
            "mechanical/Z-5105",
            "mechanical/M-6404",
        ),
        formula=_formula,
    )
)
