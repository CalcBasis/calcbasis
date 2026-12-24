"""mechanical/R-5504 — Bearing wall and shear in the plane of a wall (ACI 318-95)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._aci import (
    FC,
    FY_TIE,
    INCH,
    SCOPE_CODES,
    SHEAR,
    aci318,
    check_range,
    root_stress,
    tie_yield,
)
from ._beam import (
    need_together,
)

CALC_ID = "mechanical/R-5504"
HOLDING = {"held_and_fixed": 0.8, "held_and_hinged": 1.0, "not_held": 2.0}


def _formula(v, ctx):
    f, t, length, high = v["concrete_strength"], v["thickness"], v["length"] * 1000.0, v["storey_height"] * 1000.0
    check_range("aci318_95", f, None, CALC_ID)
    gross = t * length
    force = v["axial_force"] * 1000.0
    if v["eccentricity"] > t / 6.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force lies outside the middle third of the thickness.",
            hint="Design the wall as a column for axial force and bending (14.4).",
        )
    k = HOLDING[v["ends"]]
    slender = 1.0 - (k * high / (32.0 * t)) ** 2
    if slender <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wall is too slender for the empirical method.",
            hint="Make the wall thicker, or design it as a slender column (14.4).",
        )
    axial = 0.70 * 0.55 * f * gross * slender
    least = max(min(high, length) / 25.0, 4.0 * INCH)
    result = {
        "axial_strength": axial / 1000.0,
        "axial_use": 100.0 * force / axial,
        "slenderness_factor": slender,
        "least_thickness": least,
    }
    if t < least * (1.0 - 1e-9):
        ctx.warn("too_thin", f"The empirical method needs a wall of at least {least:.4g} mm (14.5.3).")
    if force > axial * (1.0 + 1e-9):
        ctx.warn("axial_too_high", f"The axial force uses {result['axial_use']:.4g} % of the design strength.")
    strong = v["small_strong_bars"] == "yes"
    across, up = (0.0020, 0.0012) if strong else (0.0025, 0.0015)
    use = result["axial_use"]
    if v["shear_force"] is not None:
        shear = v["shear_force"] * 1000.0
        d = 0.8 * length
        root = root_stress(f)
        plain = 2.0 * root
        whole = high if v["wall_height"] is None else v["wall_height"] * 1000.0
        if v["moment"] is not None:
            press = force / gross
            plain = 3.3 * root + press / 4.0
            arm = v["moment"] * 1e6 / shear - length / 2.0
            if arm > 0.0:
                plain = min(plain, 0.6 * root + length * (1.25 * root + 0.2 * press) / arm)
        concrete = plain * t * d
        area, spacing = v["horizontal_area"], v["horizontal_spacing"]
        steel = 0.0
        given = 0.0
        if need_together(
            CALC_ID,
            "Give horizontal_area and horizontal_spacing together, or leave both out.",
            horizontal_area=area,
            horizontal_spacing=spacing,
        ):
            steel = area * tie_yield(v["tie_strength"]) * d / spacing
            given = area / (spacing * t)
        most = 10.0 * root * t * d
        total = SHEAR * min(concrete + steel, most)
        if concrete + steel > most * (1.0 + 1e-9):
            ctx.warn("size_governs", "The strength is limited by the size of the wall, 10·√f'c·h·d (11.10.3).")
        result |= {
            "shear_strength": total / 1000.0,
            "shear_use": 100.0 * shear / total,
            "concrete_part": SHEAR * concrete / 1000.0,
            "steel_part": SHEAR * steel / 1000.0,
            "critical_height": min(length, whole) / 2.0,
            "needed_horizontal": 1000.0 * max(shear / SHEAR - concrete, 0.0) / (tie_yield(v["tie_strength"]) * d),
        }
        use = max(use, result["shear_use"])
        if shear > total * (1.0 + 1e-9):
            ctx.warn("shear_too_high", f"The shear force uses {result['shear_use']:.4g} % of the design strength.")
        if shear >= SHEAR * concrete / 2.0 * (1.0 - 1e-9):
            across = 0.0025
            needed = max(result["needed_horizontal"] / 1000.0 / t, across)
            up = max(0.0025, 0.0025 + 0.5 * (2.5 - whole / length) * (max(given, needed) - 0.0025))
            up = min(up, max(needed, 0.0025))
            result["largest_spacing"] = min(length / 5.0, 3.0 * t, 18.0 * INCH)
            if spacing is not None and spacing > result["largest_spacing"] * (1.0 + 1e-9):
                ctx.warn("spacing_too_large", "The horizontal bars are too far apart (11.10.9.3).")
        if given < across * (1.0 - 1e-9):
            ctx.warn(
                "too_little_steel", f"The wall needs horizontal bars of at least {100.0 * across:.3g} % of the section."
            )
    result |= {"utilization": use, "least_horizontal": 100.0 * across, "least_vertical": 100.0 * up}
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bearing wall and shear in the plane of a wall (ACI 318-95)",
        version="1.0.0",
        summary="Axial strength of a wall by the empirical method, its shear strength in its own plane with horizontal bars, and the least wall steel, to ACI 318-95, 11.10, 14.3 and 14.5.",
        keywords=(
            "shear wall",
            "bearing wall",
            "empirical design method",
            "in-plane shear",
            "horizontal reinforcement",
            "wall reinforcement",
            "slender wall",
            "ACI 318",
            "剪力墙",
            "承重墙",
            "经验法",
            "墙体受剪",
            "水平分布筋",
            "美标剪力墙",
        ),
        inputs=(
            positive("length", "Horizontal length of the wall.", "m", "l_w"),
            positive("thickness", "Thickness of the wall.", "mm", "h"),
            positive("storey_height", "Clear height between the floors that hold the wall.", "m", "l_c"),
            positive(
                "wall_height", "Height of the whole wall from its base. Leave it out for one storey.", "m", "h_w", False
            ),
            Param(
                "ends",
                "held_and_fixed: held against sway, and one or both ends are fixed. held_and_hinged: held, ends free to turn. not_held: free to sway.",
                kind="choice",
                choices=("held_and_fixed", "held_and_hinged", "not_held"),
            ),
            FC,
            not_negative("axial_force", "Factored axial compression on the whole length.", "kN", "P_u"),
            zero(
                "eccentricity",
                "Distance of the axial force from the middle of the thickness.",
                "mm",
                "e",
                "axial force in the middle",
            ),
            positive("shear_force", "Factored shear force in the plane of the wall.", "kN", "V_u", False),
            positive(
                "moment",
                "Factored moment in the plane at the critical height, for the detailed shear formula. Leave it out for the short formula.",
                "kN*m",
                "M_u",
                False,
            ),
            positive("horizontal_area", "Area of the horizontal bars at one level, both faces.", "mm**2", "A_v", False),
            positive("horizontal_spacing", "Vertical distance between these levels.", "mm", "s_2", False),
            FY_TIE,
            Param(
                "small_strong_bars",
                "Whether the wall has deformed bars up to No. 5 (16 mm) of Grade 60 or stronger. The least steel is then smaller.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="usual bars of walls",
            ),
        ),
        outputs=(
            Output("utilization", "The larger one of the axial and the shear use.", "percent", "η"),
            Output("axial_strength", "Design axial strength.", "kN", "φP_nw"),
            Output("axial_use", "Axial force over this strength.", "percent", "η_P"),
            Output("slenderness_factor", "Factor of the slenderness.", "1", "k_s"),
            Output("least_thickness", "Smallest thickness for the empirical method.", "mm", "h_min"),
            Output("shear_strength", "Design shear strength. Only with shear_force.", "kN", "φV_n"),
            Output("shear_use", "Shear force over this strength.", "percent", "η_V"),
            Output("concrete_part", "Part of the concrete.", "kN", "φV_c"),
            Output("steel_part", "Part of the horizontal bars.", "kN", "φV_s"),
            Output(
                "needed_horizontal",
                "Horizontal bars that the shear force needs, per metre of height.",
                "mm**2/m",
                "a_h",
            ),
            Output("critical_height", "Height of the critical section above the base.", "mm", "z_c"),
            Output("largest_spacing", "Largest spacing of the horizontal bars. Only for V_u ≥ φV_c/2.", "mm", "s_max"),
            Output("least_horizontal", "Least horizontal steel over the section.", "percent", "ρ_h"),
            Output("least_vertical", "Least vertical steel over the section.", "percent", "ρ_n"),
        ),
        formulas=(
            "φP_nw = 0.70·0.55·f_ck·l_w·h·k_s, k_s = 1 − [k·l_c/(32·h)]²",
            "k = 0.8, 1.0 or 2.0, h_min = min(l_c, l_w)/25 ≥ 4 in, e ≤ h/6",
            "φV_n = φV_c + φV_s ≤ 0.85·10·√f_ck·h·d, d = 0.8·l_w, in psi",
            "short: φV_c = 0.85·2·√f_ck·h·d",
            "detailed: φV_c = 0.85·(3.3·√f_ck·h·d + P_u·d/(4·l_w))",
            "or if smaller 0.85·[0.6·√f_ck + l_w·(1.25·√f_ck + 0.2·P_u/(l_w·h))/(M_u/V_u − l_w/2)]·h·d",
            "φV_s = 0.85·A_v·f_yv·d/s_2, a_h = (V_u/0.85 − V_c)/(f_yv·d)",
            "z_c = min(l_w, h_w)/2, s_max = min(l_w/5, 3·h, 18 in)",
            "V_u < φV_c/2: ρ_h = 0.20 or 0.25 %, ρ_n = 0.12 or 0.15 %",
            "else ρ_h = 0.25 %, ρ_n = 0.25 % + 0.5·(2.5 − h_w/l_w)·(ρ − 0.25 %) ≥ 0.25 %, not above the needed ρ",
        ),
        assumptions=(
            "The axial force is spread evenly along the wall.",
            "The wall is a solid rectangle, tied to the floors at its top and bottom.",
        ),
        limitations=(
            SCOPE_CODES,
            "Bending of the wall in its plane is not checked. Use an axial force and moment calculation for it.",
            "Without earthquake. Special shear walls follow 21.6.",
            "A concentrated load spreads only over its bearing width plus 4·h (14.2.4).",
        ),
        sources=(
            aci318("11.10", "Shear in the plane of the wall."),
            aci318("14.3", "Least steel."),
            aci318("14.5", "Empirical design method."),
        ),
        related=(
            "mechanical/R-5506",
            "mechanical/R-5501",
            "mechanical/R-5003",
            "mechanical/R-4602",
        ),
        formula=_formula,
    )
)
