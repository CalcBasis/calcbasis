"""mechanical/J-3706 — gravity masonry dam or pier: resultant, edge stresses, sliding."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import scope_error

CALC_ID = "mechanical/J-3706"


_WATER = 9.81  # kN/m³


def _formula(v, ctx):
    top, base, high, long = v["top_width"], v["base_width"], v["height"], v["length"]
    wedge = base - top
    if wedge < 0.0:
        raise scope_error(CALC_ID, "the block is wider at the top than at the base.", "Check top_width and base_width.")
    if v["water_depth"] > high:
        raise scope_error(
            CALC_ID, "the water is higher than the block.", "Water that flows over the top is not covered."
        )
    # weights with their distance from the upright face
    parts = [
        (v["density"] * high * long * top, top / 2.0),
        (v["density"] * high * long * wedge / 2.0, top + wedge / 3.0),
        (v["top_load"], v["top_load_place"]),
    ]
    lift = v["uplift"] * _WATER * v["water_depth"] * base * long / 2.0  # acts at base/3 from the upright face
    push = _WATER * v["water_depth"] ** 2 * long / 2.0
    down = sum(force for force, _ in parts) - lift
    level = push + v["side_force"]
    tipping = push * v["water_depth"] / 3.0 + v["side_force"] * v["side_force_height"]
    holding = sum(force * (base - place) for force, place in parts)
    tips = tipping + lift * base * 2.0 / 3.0
    if down <= 0.0 or holding <= tips:
        raise scope_error(CALC_ID, "the block tips over or floats.", "Make it wider or heavier.")
    eccentricity = base / 2.0 - (holding - tips) / down
    out = {
        "eccentricity": eccentricity,
        "vertical_force": down,
        "level_force": level,
        "self_weight": parts[0][0] + parts[1][0],
        "open_joint": 0.0,
    }
    side = abs(eccentricity)
    if side <= base / 6.0 * (1.0 + 1e-9):
        mean = down / (base * long) / 1000.0
        near, far = mean * (1.0 + 6.0 * side / base), max(mean * (1.0 - 6.0 * side / base), 0.0)
    else:
        closed = 3.0 * (base / 2.0 - side)
        near, far = 2.0 * down / (closed * long) / 1000.0, 0.0
        out["open_joint"] = base - closed
        ctx.warn(
            "joint_opens",
            "The resultant leaves the middle third, so a part of the base opens. In a dam the uplift then grows; count it again.",
        )
    out["toe_stress"], out["heel_stress"] = (near, far) if eccentricity >= 0.0 else (far, near)
    if tips > 0.0:
        out["tipping_safety"] = holding / tips
    if level > 0.0:
        out["sliding_safety"] = v["friction"] * down / level
        if out["sliding_safety"] < 1.0:
            ctx.warn("slides", "The friction is smaller than the level force.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gravity masonry dam or pier: resultant, edge stresses, sliding",
        version="1.0.0",
        summary="Where the resultant of weight, water, uplift and other loads meets the base of a stone or brick block, the stress at both edges, and the safety against tipping and sliding.",
        keywords=(
            "gravity dam",
            "bridge pier",
            "stone masonry",
            "uplift",
            "overturning",
            "sliding",
            "middle third",
            "重力坝",
            "石砌桥墩",
            "扬压力",
            "合力偏心距",
            "抗滑",
            "抗倾覆",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param("top_width", "Width at the top.", unit="m", symbol="b_t", hard_min=0.0),
            Param(
                "base_width",
                "Width at the base. The upstream face is upright.",
                unit="m",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("height", "Height.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "length",
                "Length of the block across the section.",
                unit="m",
                symbol="L",
                required=False,
                default=1.0,
                default_reason="a strip of 1 m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Weight of the masonry for each cubic metre.",
                unit="kN/m**3",
                symbol="γ_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water_depth",
                "Depth of the water at the upright face, from the base.",
                unit="m",
                symbol="h_w",
                required=False,
                default=0.0,
                default_reason="no water",
                hard_min=0.0,
            ),
            Param(
                "uplift",
                "Share of the water pressure that acts below the base at the upright face, falling to 0 at the other edge.",
                symbol="k_u",
                required=False,
                default=1.0,
                default_reason="full uplift without drains",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "top_load",
                "Vertical load on the top.",
                unit="kN",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="no load",
                hard_min=0.0,
            ),
            Param(
                "top_load_place",
                "From the upright face to the load on the top.",
                unit="m",
                symbol="a_P",
                required=False,
                default=0.0,
                default_reason="only used with a load",
                hard_min=0.0,
            ),
            Param(
                "side_force",
                "Other level force, pushing away from the upright face.",
                unit="kN",
                symbol="F",
                required=False,
                default=0.0,
                default_reason="no other force",
                hard_min=0.0,
            ),
            Param(
                "side_force_height",
                "Height of that force above the base.",
                unit="m",
                symbol="h_F",
                required=False,
                default=0.0,
                default_reason="only used with a force",
                hard_min=0.0,
            ),
            Param(
                "friction",
                "Friction coefficient of the base.",
                symbol="μ",
                required=False,
                default=0.65,
                default_reason="masonry on rough rock, a guess to be checked",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("toe_stress", "Stress at the edge away from the water, compression positive.", "MPa", "σ_toe"),
            Output(
                "heel_stress",
                "Stress at the upright face, compression positive. Never below 0: a joint does not pull.",
                "MPa",
                "σ_heel",
            ),
            Output(
                "eccentricity", "From the middle of the base to the resultant, positive away from the water.", "m", "e"
            ),
            Output("open_joint", "Part of the base where the joint opens.", "m", "b_o"),
            Output("vertical_force", "Vertical force on the base, less uplift.", "kN", "V"),
            Output("level_force", "Level force.", "kN", "H"),
            Output(
                "tipping_safety",
                "Moments that hold over moments that tip, about the edge away from the water. Uplift counts as tipping.",
                "1",
                "K_t",
            ),
            Output("sliding_safety", "Friction over level force.", "1", "K_s"),
            Output("self_weight", "Weight of the block.", "kN", "G"),
        ),
        formulas=(
            "G = γ_m·h·L·(b_t + b)/2, U = k_u·γ_w·h_w·b·L/2, E = γ_w·h_w²·L/2",
            "σ = V/(b·L)·(1 ± 6·e/b) for e ≤ b/6",
            "σ_toe = 2·V/(3·L·(b/2 - e)) for e > b/6",
            "K_s = μ·V/H",
        ),
        assumptions=(
            "The upright face is on the side of the water and the other face slopes evenly. For a pier with two upright faces give the same width twice.",
            "Uplift falls on a straight line to 0 at the other edge. Weight of water 9.81 kN/m³.",
            "The base presses on straight lines and cannot pull.",
        ),
        limitations=(
            "Only statics, no code check: the safety factors and allowed stresses come from the code for dams, bridges or walls that applies.",
            "Not counted: waves, silt, ice, earthquake, water on the other side and flow over the top. Add them as a level force where they matter.",
            "The stress is the vertical one on the base. Along the sloping face the main stress is a little higher.",
        ),
        sources=(
            Source(
                title="Structural mechanics, derived here",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Block on its base",
                note="Balance of forces and moments, straight-line pressure and a triangle of pressure where the joint opens.",
            ),
        ),
        related=(
            "mechanical/J-2204",
            "mechanical/C-9401",
            "mechanical/J-2301",
        ),
        formula=_formula,
    )
)
