"""mechanical/G-7787 — missile impact on a steel-plate composite wall, ANSI/AISC N690-24 section N10.3.2."""

from __future__ import annotations

from math import pi, sqrt, tan

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7787"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

NOSES = {"flat": 0.72, "blunt": 0.84, "spherical": 1.00, "sharp": 1.14}


def _formula(v, ctx):
    core, wide, speed = v["concrete_thickness"], v["missile_diameter"], v["impact_velocity"]
    weight = v["missile_mass"] * 9.81
    nose, soft = NOSES[v["nose_shape"]], 0.60 if v["missile_type"] == "deformable" else 1.00
    kp = 14.95 / sqrt(v["concrete_strength"])
    drive = kp * nose * weight * (speed / wide) ** 1.8
    depth = 0.511 * sqrt(drive * wide)
    if depth > 2.0 * wide:
        depth = 0.0652 * drive + wide
    kpsc = 2.073 - 0.661 * kp + 0.688 * soft * wide / core + 0.835 * depth / core
    if kpsc <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the formula gives no penetration depth for this wall. No result is returned.",
            hint="The method is made for hard missiles and usual concrete. Use test data.",
        )
    inside = kpsc * depth
    ratio = core / (soft * wide)
    push = kp * weight * nose
    if ratio <= 2.65:
        limit = 3.724 * wide * (wide / (push * kpsc**2) * (2.2 - sqrt(4.84 - 1.2 * ratio)) ** 2) ** (5.0 / 9.0)
    elif ratio < 3.27:
        limit = 2.10 * wide * (wide / (push * kpsc**2) * (ratio / 1.29 - 0.53) ** 2) ** (5.0 / 9.0)
    else:
        rest = ratio / 1.29 - (0.53 + kpsc)
        if rest <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the formula gives no perforation velocity for this wall. No result is returned.",
                hint="Use test data for this missile.",
            )
        limit = 4.56 * wide * (wide / (push * kpsc) * rest) ** (5.0 / 9.0)
    out = {
        "penetration_depth": inside,
        "concrete_penetration": depth,
        "perforation_velocity": limit,
        "depth_factor": kpsc,
    }
    plug = 0.0
    if inside < core:
        angle = 45.0 / (core / wide) ** (1.0 / 3.0)
        first = wide / 2.0 if v["contact_radius"] is None else v["contact_radius"]
        second = first + (core - inside) * tan(angle * pi / 180.0)
        plug = pi / 3.0 * v["concrete_density"] / 1e9 * (core - inside) * (first**2 + first * second + second**2)
        out |= {"cone_angle": angle, "plug_mass": plug}
    plate, fy = v["faceplate_thickness"], v["yield_strength"]
    if speed <= limit:
        ctx.warn(
            "concrete_stops_missile",
            "The concrete alone stops this missile. The rear faceplate needs no thickness for perforation.",
        )
        rest, need = 0.0, 0.0
    else:
        rest = sqrt((speed**2 - limit**2) / (1.0 + plug / v["missile_mass"]))
        stress = 5.1 * fy + 696.0 if plate >= 6.0 else 3.9 * fy + 441.0
        need = 458.0 * rest**2 / (wide**2 * stress) * (v["missile_mass"] + plug)
        out["resisting_stress"] = stress
        if need < 6.0 <= plate:
            ctx.warn(
                "below_six_millimetres",
                "The needed thickness is below 6 mm, where the standard uses a lower stress. Enter a thinner plate to check it.",
            )
    out |= {"residual_velocity": rest, "needed_thickness": need, "use": need / plate}
    if need > plate:
        ctx.warn(
            "perforation", "The missile goes through the rear faceplate. Use a thicker faceplate or thicker concrete."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Missile impact on a steel-plate composite wall: rear faceplate thickness (AISC N690-24)",
        version="1.0.0",
        summary="Checks whether a missile, such as a tornado-borne pipe, goes through a steel-plate composite (SC) wall: penetration into the concrete, speed that the concrete stops, speed behind the concrete and least thickness of the rear faceplate.",
        keywords=(
            "AISC N690",
            "nuclear facility steel structure",
            "核设施 钢结构 AISC N690",
            "steel-plate composite wall",
            "SC wall",
            "钢板混凝土 SC 墙",
            "tornado missile perforation SC wall",
            "missile impact steel plate composite",
            "perforation velocity NDRC",
            "rear faceplate thickness missile",
            "concrete plug missile impact",
            "SC 墙 飞射物 贯穿",
            "龙卷风飞射物 钢板混凝土",
            "飞射物 侵彻深度 NDRC",
            "贯穿速度 混凝土",
        ),
        inputs=(
            Param("missile_mass", "Mass of the missile.", unit="kg", symbol="m_p", **_POS),
            Param("missile_diameter", "Effective diameter of the missile.", unit="mm", symbol="d", **_POS),
            Param("impact_velocity", "Speed at impact.", unit="m/s", symbol="V_i", **_POS),
            Param(
                "nose_shape",
                "Shape of the front of the missile.",
                kind="choice",
                choices=("flat", "blunt", "spherical", "sharp"),
            ),
            Param(
                "missile_type",
                "rigid: the missile keeps its shape. deformable: it crushes at impact.",
                kind="choice",
                choices=("rigid", "deformable"),
                default="rigid",
                default_reason="Safe side.",
            ),
            Param(
                "concrete_thickness",
                "Thickness of the concrete between the faceplates.",
                unit="mm",
                symbol="t_c",
                **_POS,
            ),
            Param(
                "concrete_strength",
                "Specified compressive strength of the concrete.",
                unit="MPa",
                symbol="f'_c",
                hard_min=28.0,
                hard_max=70.0,
            ),
            Param(
                "concrete_density",
                "Density of the concrete.",
                unit="kg/m^3",
                symbol="ρ_c",
                hard_min=1500.0,
                hard_max=2500.0,
            ),
            Param(
                "faceplate_thickness",
                "Thickness of the rear faceplate.",
                unit="mm",
                symbol="t_p",
                hard_max=38.0,
                **_POS,
            ),
            Param(
                "yield_strength",
                "Specified minimum yield stress of the rear faceplate.",
                unit="MPa",
                symbol="F_y",
                **_POS,
            ),
            Param(
                "contact_radius",
                "Effective radius of the missile at the tip of the concrete cone. Leave out for half the diameter.",
                unit="mm",
                symbol="r_1",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("needed_thickness", "Least thickness of the rear faceplate.", "mm", "t_p,min"),
            Output("use", "Least over entered thickness.", "1", "U"),
            Output("perforation_velocity", "Speed up to which the concrete stops the missile.", "m/s", "V_p"),
            Output("residual_velocity", "Speed of missile and concrete plug at the rear faceplate.", "m/s", "V_r"),
            Output("penetration_depth", "Penetration depth in the composite wall.", "mm", "x_sc"),
            Output(
                "concrete_penetration",
                "Penetration depth in plain reinforced concrete.",
                "mm",
                "x_c",
                intermediate=True,
            ),
            Output("depth_factor", "Factor from plain to composite wall.", "1", "K_psc", intermediate=True),
            Output("cone_angle", "Angle of the concrete cone.", "deg", "θ", intermediate=True),
            Output("plug_mass", "Mass of the concrete plug.", "kg", "m_cf", intermediate=True),
            Output("resisting_stress", "Radial stress in the rear faceplate.", "MPa", "σ_r", intermediate=True),
        ),
        formulas=(
            "K_p = 14.95/√f'_c, W_p = 9.81·m_p",
            "x_c = 0.511·√(K_p·N·W_p·d·(V_i/d)^1.8) for x_c/d ≤ 2",
            "x_c = 0.0652·K_p·N·W_p·(V_i/d)^1.8 + d above",
            "K_psc = 2.073 − 0.661·K_p + 0.688·α_p·d/t_c + 0.835·x_c/t_c, x_sc = K_psc·x_c",
            "q = t_c/(α_p·d), B = d/(K_p·W_p·N·K_psc)",
            "q ≤ 2.65: V_p = 3.724·d·(B/K_psc·(2.2 − √(4.84 − 1.2·q))²)^(5/9)",
            "q < 3.27: V_p = 2.10·d·(B/K_psc·(q/1.29 − 0.53)²)^(5/9)",
            "q ≥ 3.27: V_p = 4.56·d·(B·(q/1.29 − 0.53 − K_psc))^(5/9)",
            "θ = 45°/(t_c/d)^(1/3), r_2 = r_1 + (t_c − x_sc)·tan θ",
            "m_cf = π/3·ρ_c·(t_c − x_sc)·(r_1² + r_1·r_2 + r_2²), 0 for x_sc ≥ t_c",
            "V_r = √((V_i² − V_p²)/(1 + m_cf/m_p))",
            "t_p,min = 458·V_r²·(m_p + m_cf)/(d²·σ_r)",
            "σ_r = 5.1·F_y + 696 for t_p ≥ 6 mm, 3.9·F_y + 441 below (MPa)",
        ),
        assumptions=(
            "Use mm, kg, m/s and MPa in the numeric formulas. N = 0.72 flat, 0.84 blunt, 1.00 spherical, 1.14 sharp nose.",
            "α_p = 1.00 for rigid and 0.60 for deformable missiles.",
            "The smaller root is used in the formula for thin walls, because the penetration depth stays below the wall thickness.",
            "The front faceplate is not counted.",
        ),
        limitations=(
            "Appendix N9 covers walls with two faceplates in safety-related nuclear structures. Other composite walls have other rules, see mechanical/G-7763.",
            "The method was made for missiles that hardly deform. For large soft missiles, such as aircraft engines, use test data or a special method.",
            "This is only the local effect. The bending response of the wall needs its own check with the limits of G-7786.",
            "The missile hits at a right angle, away from edges and openings.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC N690-24, Specification for Safety-Related Steel Structures for Nuclear Facilities, October 4, 2024",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section N10.3.2, equations A-N10-2 to A-N10-12, with commentary",
                note="Penetration depth, perforation velocity, residual velocity, concrete plug and rear faceplate. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Choice of the smaller root, for which the three velocity formulas join.",
            ),
        ),
        related=(
            "mechanical/G-7786",
            "mechanical/G-7782",
            "mechanical/G-7784",
        ),
        formula=_formula,
    )
)
