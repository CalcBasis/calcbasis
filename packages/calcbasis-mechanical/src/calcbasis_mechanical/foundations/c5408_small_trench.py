"""mechanical/C-5408 — Reinforced concrete cable or pipe trench (U-shaped channel)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, positive, statics, zero

CALC_ID = "mechanical/C-5408"
SCOPE = "Statics of one metre of trench. The section follows the short formula of GB 50007-2011, 8.2.12."
WATER = 9.80665  # kN/m3


def _formula(v, ctx):
    wide, deep, wall, floor = (
        v["inner_width"],
        v["inner_depth"],
        v["wall_thickness"] / 1000.0,
        v["floor_thickness"] / 1000.0,
    )
    gamma, level = v["unit_weight"], v["water_height"]
    tall = deep + floor / 2.0  # to the middle of the floor
    if level > deep + floor + v["top_depth"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the water stands above the ground.",
            hint="water_height counts from the underside of the floor.",
        )
    if level > 0.0 and gamma <= WATER:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: soil below water must weigh more than water.",
            hint="unit_weight is the total unit weight.",
        )
    k = v["earth_factor"]
    first = k * (v["surcharge"] + gamma * v["top_depth"])
    wet = min(max(level - floor / 2.0, 0.0), tall)  # water above the middle of the floor
    # below water the soil counts with K on the submerged weight, the water in full
    jump = WATER * (1.0 - k)
    prop = 0.0
    if v["top"] == "propped":
        # hinged at the cover, fixed in the floor
        prop = 3.0 * first * tall / 8.0 + k * gamma * tall**2 / 10.0
        prop += jump * (5.0 * tall * wet**4 - wet**5) / (40.0 * tall**3)
    base_moment = first * tall**2 / 2.0 + k * gamma * tall**3 / 6.0 + jump * wet**3 / 6.0 - prop * tall
    shear = first * tall + k * gamma * tall**2 / 2.0 + jump * wet**2 / 2.0 - prop

    def inside(y):
        under = max(y - (tall - wet), 0.0)
        return prop * y - first * y**2 / 2.0 - k * gamma * y**3 / 6.0 - jump * under**3 / 6.0

    field = 0.0
    if prop > 0.0:
        field = max(inside(tall * i / 400.0) for i in range(401))
    outer = wide + 2.0 * wall
    walls = 2.0 * wall * deep * v["concrete_weight"]
    own = walls + outer * floor * v["concrete_weight"]
    line = walls + v["cover_load"]
    span = wide + wall
    up = line / outer  # soil pressure that bends the floor
    middle = up * span**2 / 8.0
    result = {
        "wall_moment": base_moment,
        "wall_shear": shear,
        "wall_field_moment": field,
        "prop_force": prop,
        "floor_top_moment": middle,
        "floor_bottom_moment": max(base_moment, 0.0),
        "floor_net_moment": middle - base_moment,
        "soil_pressure": (own + v["cover_load"]) / outer,
    }
    if v["steel_strength"] is not None:
        for name, moment, thick in (
            ("wall_steel", base_moment, wall),
            ("field_steel", field, wall),
            ("floor_steel", max(middle, base_moment), floor),
        ):
            useful = 1000.0 * thick - v["bar_edge"]
            if useful <= 0.0:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: bar_edge is larger than the thickness.",
                    hint="bar_edge counts from the pulled face to the middle of the bars, in mm.",
                )
            result[name] = max(moment, 0.0) * 1e6 / (0.9 * v["steel_strength"] * useful)
    if level > 0.0:
        lift = WATER * outer * min(level, deep + floor)
        safety = (own + v["cover_weight"]) / lift
        result["flotation_safety"] = safety
        if safety < 1.05 * (1.0 - 1e-9):
            ctx.warn(
                "floats",
                f"The empty trench weighs {safety:.4g} times the uplift, below 1.05. Add weight or a toe on the floor.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced concrete cable or pipe trench (U-shaped channel)",
        version="1.0.0",
        summary="Moments, shear and bars of the walls and the floor of a small trench below ground, with or without a cover that props the walls, the soil pressure and the safety against floating.",
        keywords=(
            "管沟 沟壁 厚度",
            "walls of a pipe trench",
            "cable trench",
            "pipe trench",
            "utility trench",
            "U-shaped channel",
            "small channel",
            "trench wall",
            "cover slab",
            "flotation",
            "地沟",
            "电缆沟",
            "管沟",
            "沟壁",
            "沟底板",
            "盖板",
            "排水沟",
            "抗浮",
            "U形槽",
            "GB 50007",
        ),
        inputs=(
            positive("inner_width", "Clear width of the trench.", "m", "b"),
            positive("inner_depth", "Clear depth of the trench, from the top of the walls to the floor.", "m", "h"),
            positive("wall_thickness", "Thickness of the walls.", "mm", "t_w"),
            positive("floor_thickness", "Thickness of the floor.", "mm", "t_f"),
            Param(
                "top",
                "free when the walls stand alone, propped when a cover or beams hold their tops apart.",
                kind="choice",
                choices=("free", "propped"),
                default="free",
                default_reason="the walls must stand before the cover lies on them",
            ),
            zero("top_depth", "Depth of the top of the walls below the ground.", "m", "h_0", "walls up to the ground"),
            positive("unit_weight", "Total unit weight of the soil.", "kN/m**3", "γ"),
            Param(
                "earth_factor",
                "Earth pressure factor.",
                unit="1",
                symbol="K",
                hard_min=0.0,
                hard_max=1.0,
                default=0.5,
                default_reason="earth pressure at rest of common soil; the walls hardly move",
            ),
            zero("surcharge", "Even load on the ground beside the trench.", "kPa", "q", "no load beside the trench"),
            zero(
                "water_height", "Height of the ground water above the underside of the floor.", "m", "h_w", "dry ground"
            ),
            zero(
                "cover_load",
                "Load from the cover on both walls together, for one metre of trench.",
                "kN/m",
                "F_c",
                "no cover",
            ),
            zero(
                "cover_weight",
                "Part of it that always lies there, against floating.",
                "kN/m",
                "G_c",
                "left out, on the safe side",
            ),
            positive(
                "concrete_weight",
                "Unit weight of the reinforced concrete.",
                "kN/m**3",
                "γ_c",
                default=25.0,
                default_reason="usual value for reinforced concrete",
            ),
            positive("steel_strength", "Design strength of the bars.", "MPa", "f_y", False),
            positive(
                "bar_edge",
                "Distance from the pulled face to the middle of the bars.",
                "mm",
                "a_s",
                default=40.0,
                default_reason="cover of about 35 mm and thin bars",
            ),
        ),
        outputs=(
            Output("wall_moment", "Moment at the foot of the wall, tension at the outside.", "kN*m/m", "M_w"),
            Output("wall_shear", "Shear at the foot of the wall.", "kN/m", "V_w"),
            Output("wall_field_moment", "Moment in the height of a propped wall, tension inside.", "kN*m/m", "M_f"),
            Output("prop_force", "Force of the wall on the cover.", "kN/m", "R_c"),
            Output(
                "floor_top_moment",
                "Moment in the middle of the floor without earth beside the trench, tension at the top.",
                "kN*m/m",
                "M_t",
            ),
            Output("floor_bottom_moment", "Moment at the ends of the floor, tension at the bottom.", "kN*m/m", "M_b"),
            Output(
                "floor_net_moment",
                "Moment in the middle of the floor with the earth in place, positive with tension at the top.",
                "kN*m/m",
                "M_n",
            ),
            Output("soil_pressure", "Mean pressure on the soil.", "kPa", "p"),
            Output("wall_steel", "Upright bars at the outer face of the wall.", "mm**2/m", "A_w"),
            Output("field_steel", "Upright bars at the inner face of the wall.", "mm**2/m", "A_f"),
            Output(
                "floor_steel", "Cross bars in the floor, at the top and at the ends at the bottom.", "mm**2/m", "A_b"
            ),
            Output("flotation_safety", "Weight over uplift of the empty trench.", "1", "F_f"),
        ),
        formulas=(
            "M_w = p_0·H²/2 + K·γ·H³/6 + (1 − K)·γ_w·z_w³/6 − R_c·H, p_0 = K·(q + γ·h_0)",
            "R_c = 3·p_0·H/8 + K·γ·H²/10 + (1 − K)·γ_w·(5·H·z_w⁴ − z_w⁵)/(40·H³) (propped wall, fixed in the floor)",
            "M_t = (G_w + F_c)/(b + 2·t_w)·(b + t_w)²/8, M_n = M_t − M_w",
            "A = M/(0.9·f_y·(t − a_s))",
            "F_f = (G + G_c)/(γ_w·(b + 2·t_w)·h_w) ≥ 1.05",
        ),
        assumptions=(
            "H runs from the top of the wall to the middle of the floor, z_w is the water above the middle of the floor.",
            "The soil pressure below the floor is even.",
            "A propped wall is fixed in the floor and hinged at the cover.",
        ),
        limitations=(
            SCOPE,
            "Loads are design loads if the bars are to be read from the result. Check the least steel with C-1413 and the cracks with C-1414.",
            "Wheels beside or on the trench need their own loads (C-9407, C-1308).",
            "The trench is long and straight. Joints, corners and openings are not covered.",
        ),
        sources=(
            gb50007("5.4.3 and 8.2.12", "Safety factor against floating and the short formula for bars."),
            statics,
        ),
        related=(
            "mechanical/C-5401",
            "mechanical/C-5407",
            "mechanical/C-1413",
            "mechanical/C-1414",
        ),
        formula=_formula,
    )
)
