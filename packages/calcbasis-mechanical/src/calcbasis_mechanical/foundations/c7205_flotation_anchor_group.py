"""mechanical/C-7205 — Group of anchors against floating (JGJ 476)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj476, positive, zero

CALC_ID = "mechanical/C-7205"
SCOPE = "Follows JGJ 476-2019. Regional codes may set other values."


def _formula(v, ctx):
    size = v["anchor_diameter"] / 1000.0
    share = 0.8 if v["ground"] == "rock" else 1.0
    bond_length = sum(r["thickness"] for r in v["layers"])
    single = share * math.pi * size * sum(r["factor"] * r["bond"] * r["thickness"] for r in v["layers"])
    a, b, idle = v["spacing_x"], v["spacing_y"], v["idle_length"]
    total = bond_length + idle
    radius = (a + b) / 4.0
    angle = max(v["friction_angle"], 30.0)
    if v["friction_angle"] < 30.0 or v["friction_angle"] > 45.0:
        ctx.warn("angle_limits", "The code takes an angle of 30 to 45 degrees. A smaller one counts as 30.")
    angle = min(angle, 45.0)
    cone = radius / math.tan(math.radians(angle))
    if cone > bond_length * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the cones of neighbours do not meet. They would be {cone:.4g} m high, more than the bond length.",
            hint="The anchors stand too far apart for this group check. Each anchor lifts its own cone.",
        )
    volume = a * b * (total - cone) + math.pi * radius**2 * cone / 3.0
    weight = v["buoyant_weight"] * volume
    tension = v["ground_tension"] * math.pi * radius**2
    block = weight + tension
    strength = min(single, block)
    if min(a, b) < max(8.0 * size, 1.5) * (1.0 - 1e-9):
        ctx.warn("anchors_too_close", "The anchors must stand at least 8 diameters and 1.5 m apart (7.5.3).")
    if block < single:
        ctx.warn("block_decides", "The block of ground between the anchors decides, not the bond.")
    result = {
        "strength": strength,
        "characteristic_strength": strength / 2.0,
        "single_strength": single,
        "block_strength": block,
        "block_weight": weight,
        "tension_part": tension,
        "cone_height": cone,
        "cone_radius": radius,
        "anchor_length": total,
    }
    if v["load"] is not None:
        result["utilization"] = use = 200.0 * v["load"] / strength
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The pull is {use:.4g} % of the characteristic strength.")
    if v["water_pressure"] is not None:
        result["flotation_safety"] = safe = (v["dead_load"] * a * b + weight) / (v["water_pressure"] * a * b)
        if safe < 1.0:
            ctx.warn(
                "floats", "The basement with the ground between the anchors is lighter than the water it displaces."
            )
    elif v["dead_load"] > 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: dead_load needs water_pressure.",
            hint="Give the water pressure below the slab for the check of the whole basement.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Group of anchors against floating (JGJ 476)",
        version="1.0.0",
        summary="Uplift strength of anchors below a basement, from the bond of each anchor and from the block of ground that a group would lift, to JGJ 476-2019, 7.5.5, with a check of the whole basement.",
        keywords=(
            "anti-flotation anchor",
            "anchor group",
            "group effect",
            "uplift",
            "block failure",
            "cone failure",
            "basement flotation",
            "群锚效应",
            "抗浮锚杆",
            "整体破坏",
            "非整体破坏",
            "抗拔承载力",
            "抗浮稳定",
            "锚杆间距",
            "JGJ 476",
        ),
        inputs=(
            Param("ground", "What the anchors stand in.", kind="choice", choices=("rock", "soil")),
            positive("anchor_diameter", "Diameter of the grouted body.", "mm", "d"),
            Param(
                "layers",
                "Layers of ground along the bond length, from the top down.",
                kind="table",
                min_rows=1,
                max_rows=50,
                fields=(
                    Param("thickness", "Bond length in this layer.", unit="m", symbol="l_i", hard_min=0.0),
                    Param(
                        "bond",
                        "Characteristic bond strength between the grout and the layer.",
                        unit="kPa",
                        symbol="q_i",
                        hard_min=0.0,
                    ),
                    Param(
                        "factor",
                        "Uplift factor of the layer: 0.8 to 1.0 in soil, the smaller value in wet soil. For rock give 1.",
                        unit="1",
                        symbol="λ_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            positive("spacing_x", "Distance between the anchors along x.", "m", "a"),
            positive("spacing_y", "Distance between the anchors along y.", "m", "b"),
            zero(
                "idle_length",
                "Length of the anchor above the bond length, in the disturbed ground. The code gives 0.5 to 1.0 m.",
                "m",
                "L_f",
                "no such length",
            ),
            positive(
                "friction_angle",
                "Friction angle of the ground near the tips. It is half the angle of the cone.",
                "deg",
                "φ",
                default=30.0,
                hard_max=60.0,
                default_reason="smallest value of the code",
            ),
            positive("buoyant_weight", "Buoyant unit weight of the ground between the anchors.", "kN/m**3", "γ_b"),
            zero(
                "ground_tension",
                "Mean ultimate tensile strength of the ground on the cone.",
                "kPa",
                "f_tk",
                "broken rock and soil have none",
            ),
            positive("load", "Pull of one anchor, for a check.", "kN", "N_t", False),
            positive(
                "water_pressure",
                "Water pressure below the slab, for the check of the whole basement.",
                "kPa",
                "p_w",
                False,
            ),
            zero("dead_load", "Weight of the building over the area of the slab.", "kPa", "g", "left out"),
        ),
        outputs=(
            Output("strength", "Ultimate uplift strength of one anchor in the group.", "kN", "R_t"),
            Output("characteristic_strength", "Characteristic strength.", "kN", "N_ka"),
            Output("utilization", "Pull over the characteristic strength.", "percent", "η"),
            Output("single_strength", "Strength from the bond.", "kN", "R_1"),
            Output("block_strength", "Strength from the block of ground.", "kN", "R_2"),
            Output("block_weight", "Buoyant weight of the block of one anchor.", "kN", "W_w"),
            Output("tension_part", "Part of the tension on the cone.", "kN", "R_mc"),
            Output("flotation_safety", "Weight of building and ground over the uplift of the water.", "1", "K_w"),
            Output("cone_height", "Height of the cone.", "m", "h_m"),
            Output("cone_radius", "Radius of the cone.", "m", "r"),
            Output("anchor_length", "Length of the anchor.", "m", "H"),
        ),
        formulas=(
            "rock: R_1 = 0.8·π·d·Σ λ_i·q_i·l_i, λ_i = 1; soil: R_1 = π·d·Σ λ_i·q_i·l_i",
            "r = (a + b)/4, h_m = r/tan(φ), φ from 30° to 45°, H = Σ l_i + L_f",
            "W_w = γ_b·(a·b·(H − h_m) + π·r²·h_m/3)",
            "R_mc = f_tk·π·r²",
            "R_2 = W_w + R_mc, R_t = min(R_1, R_2)",
            "N_ka = R_t/2, η = N_t/N_ka",
            "K_w = (g·a·b + W_w)/(p_w·a·b)",
        ),
        assumptions=(
            "The readable copy of the standard leaves out the picture with formula 7.5.5-3. The block here follows its text: a straight prism above and a cone below, both with buoyant weight, and tension on the cone.",
            "The tension acts at right angles to the cone. Its upward part is f_tk times the area of the circle, by balance of forces.",
            "The buoyant weight of the ground does not include the grout.",
        ),
        limitations=(
            SCOPE,
            "For buildings of uplift grade A the strength must come from tests on site (7.5.5).",
            "The standard asks for K_w of 1.00 to 1.10 for the whole building, by grade and stage (3.0.3). Read the value there.",
            "At the edge of the group the block is larger or smaller. This check is for an inner anchor.",
        ),
        sources=(
            jgj476(
                "7.5.3, 7.5.5, 7.5.7, 3.0.3",
                "Strength of single anchors and of the block, spacing, and safety against floating.",
            ),
        ),
        related=(
            "mechanical/C-7204",
            "mechanical/C-2412",
            "mechanical/C-6507",
            "mechanical/C-7201",
        ),
        formula=_formula,
    )
)
