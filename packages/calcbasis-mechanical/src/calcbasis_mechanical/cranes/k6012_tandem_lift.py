"""mechanical/K-6012 — load shares of two cranes that lift one load."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6012"


def _formula(v, ctx):
    first, second = v["first_distance"], v["second_distance"]
    total = first + second
    weight = v["load_mass"] * GRAVITY
    turn = math.radians(v["tilt"])
    # Tilted, the centre of the load moves sideways against the line of the hooks.
    shift = v["centre_height"] * math.tan(turn)
    shares = {}
    for sign in (1.0, -1.0):
        shares[sign] = (weight * (second + sign * shift) / total, weight * (first - sign * shift) / total)
    level = (weight * second / total, weight * first / total)
    worst = [max(shares[1.0][k], shares[-1.0][k]) for k in (0, 1)]
    if min(min(pair) for pair in shares.values()) < 0.0:
        ctx.warn("load_turns_over", "At this tilt one crane carries nothing and the load turns over.")
    rigging = (v["first_rigging"] * GRAVITY, v["second_rigging"] * GRAVITY)
    hooks = [load + extra for load, extra in zip(worst, rigging, strict=True)]
    result = {
        "first_hook_load": hooks[0],
        "second_hook_load": hooks[1],
        "first_level": level[0] + rigging[0],
        "second_level": level[1] + rigging[1],
        "first_share": 100.0 * level[0] / weight,
        "second_share": 100.0 * level[1] / weight,
        "shift": abs(shift),
        "height_step": total * math.sin(abs(turn)),
    }
    uses = []
    for name, hook in zip(("first", "second"), hooks, strict=True):
        if v[f"{name}_rating"] is not None:
            use = 100.0 * hook / (v[f"{name}_rating"] * GRAVITY)
            result[f"{name}_use"] = use
            uses.append(use)
    if uses:
        result["largest_use"] = max(uses)
        if max(uses) > v["use_limit"] * (1.0 + 1e-9):
            ctx.warn("above_limit", "One crane carries more than the limit that you entered.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tandem lift: load shares of two cranes",
        version="1.0.0",
        summary="Hook loads of two cranes that lift one load together, level and with a tilt when one hook runs ahead, with the rigging and the use of both rated loads.",
        keywords=(
            "tandem lift load share",
            "two crane lift",
            "dual crane lift load distribution",
            "tandem crane lift tilt",
            "双机抬吊 载荷分配",
            "两台吊车 抬吊",
            "双机抬吊 倾斜",
        ),
        inputs=(
            positive("load_mass", "Mass of the load.", "t", "m"),
            positive("first_distance", "Level distance from the first hook to the centre of the load.", "m", "a"),
            positive("second_distance", "Level distance from the second hook to the centre of the load.", "m", "b"),
            Param(
                "tilt",
                "Largest tilt of the line between the lifting points, to either side.",
                unit="deg",
                symbol="δ",
                default=0.0,
                default_reason="both hooks at one height",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "centre_height",
                "Centre of the load above the line of the lifting points. Negative if it hangs below.",
                unit="m",
                symbol="e",
                default=0.0,
                default_reason="on the line of the lifting points",
            ),
            optional_zero(
                "first_rigging", "Hook block, slings and beam of the first crane.", "t", "m_1", "not counted"
            ),
            optional_zero(
                "second_rigging", "Hook block, slings and beam of the second crane.", "t", "m_2", "not counted"
            ),
            positive(
                "first_rating",
                "Rated load of the first crane at its largest radius in the lift.",
                "t",
                "C_1",
                required=False,
            ),
            positive(
                "second_rating",
                "Rated load of the second crane at its largest radius in the lift.",
                "t",
                "C_2",
                required=False,
            ),
            Param(
                "use_limit",
                "Largest share of the rated load that your rules allow in a lift with two cranes.",
                unit="percent",
                symbol="η_a",
                default=100.0,
                default_reason="full rated load, no reduction counted",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("first_hook_load", "Largest load of the first crane, with rigging and tilt.", "kN", "F_1"),
            Output("second_hook_load", "Largest load of the second crane, with rigging and tilt.", "kN", "F_2"),
            Output("first_level", "Load of the first crane, level.", "kN", "F_10"),
            Output("second_level", "Load of the second crane, level.", "kN", "F_20"),
            Output("first_share", "Share of the first crane, level, without rigging.", "percent", "s_1"),
            Output("second_share", "Share of the second crane, level, without rigging.", "percent", "s_2"),
            Output("shift", "Sideways move of the centre against the hooks.", "m", "Δ"),
            Output("height_step", "Height between the lifting points at this tilt.", "m", "h_s"),
            Output("first_use", "Use of the rated load of the first crane.", "percent", "η_1"),
            Output("second_use", "Use of the rated load of the second crane.", "percent", "η_2"),
            Output("largest_use", "Larger one of the two.", "percent", "η"),
        ),
        formulas=(
            "W = m·g, s_1 = b/(a + b), s_2 = a/(a + b)",
            "F_10 = W·s_1 + m_1·g, F_20 = W·s_2 + m_2·g",
            "Δ = |e|·tan δ, h_s = (a + b)·sin δ",
            "F_1 = W·(b + Δ)/(a + b) + m_1·g, F_2 = W·(a + Δ)/(a + b) + m_2·g",
            "η_1 = F_1/(C_1·g), η_2 = F_2/(C_2·g), η = max(η_1, η_2)",
        ),
        assumptions=(
            "All hoist ropes hang straight down. The tilt can go to either side, so each crane gets its worse case.",
            "The two distances count along the line of the lifting points.",
        ),
        limitations=(
            "Ropes that pull to the side change the shares and load the booms sideways. Keep them plumb.",
            "Many rules allow only a part of the rated load in such lifts. Enter their limit, or your own.",
            "Dynamic effects, wind on the load and an unsure mass or centre are not included.",
            "A lift with two cranes needs a written plan and one person in charge.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-9307", "mechanical/K-7003", "mechanical/K-6007"),
        formula=_formula,
    )
)
