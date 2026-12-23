"""mechanical/G-7611 — live load distribution factors of I-girder bridges, AASHTO LRFD 4.6.2.2 in the FHWA handbook."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7611"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_FT, _IN4 = 304.8, 25.4**4
_PRESENCE = {1: 1.2, 2: 1.0, 3: 0.85}


def _formula(v, ctx):
    s, length, deck = v["girder_spacing"] / 1000.0 / 0.3048, v["span"] / 0.3048, v["deck_thickness"] / 25.4
    count, edge = int(v["girders"]), v["curb_distance"] / _FT
    if not (3.5 <= s <= 16.0 and 20.0 <= length <= 240.0 and 4.5 <= deck <= 12.0):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the formulas hold for S = 1.07 to 4.88 m, L = 6.1 to 73.2 m and t_s = 114 to 305 mm. "
            "No result is returned.",
            hint="Use a grid or finite element analysis, or the lever rule for a wide girder spacing.",
        )
    if not -1.0 <= edge <= 5.5:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the rule for the exterior girder holds for d_e = -0.305 to 1.676 m. No result is returned.",
            hint="Use a grid analysis for a longer overhang.",
        )
    outer = 0.5 * (count - 1) * s
    road = 2.0 * (outer + edge)
    lanes = 2 if 20.0 <= road <= 24.0 else int(road / 12.0 + 1e-9)
    if not 1 <= lanes <= 3:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the roadway holds {lanes} design lanes. The rules here cover 1 to 3. No result is returned.",
            hint="Use a grid analysis, with the multiple presence factors of the specification.",
        )
    parts = [v["steel_inertia"], v["steel_area"], v["deck_eccentricity"]]
    kg, term = None, 1.0
    if None not in parts:
        kg = v["modular_ratio"] * (parts[0] * 1e4 + parts[1] * parts[2] ** 2)
        term = (kg / _IN4 / (12.0 * length * deck**3)) ** 0.1
    elif parts != [None] * 3:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the stiffness term needs all three values of the steel girder. No result is returned.",
            hint="Enter steel_inertia, steel_area and deck_eccentricity, or leave all three out.",
        )
    one = 0.06 + (s / 14.0) ** 0.4 * (s / length) ** 0.3 * term
    more = 0.075 + (s / 9.5) ** 0.6 * (s / length) ** 0.2 * term
    shear_one, shear_more = 0.36 + s / 25.0, 0.2 + s / 12.0 - (s / 35.0) ** 2
    # lever rule: wheels of half a lane at 2 ft and 8 ft from the curb, hinge at the first interior girder
    lever = sum(0.5 * max(s + edge - gap, 0.0) / s for gap in (2.0, 8.0))
    squares = sum((outer - i * s) ** 2 for i in range(count))
    step = road / 2.0 if 20.0 <= road <= 24.0 else 12.0
    rigid, total = {}, 0.0
    for n in range(1, lanes + 1):
        total += outer + edge - 5.0 - (n - 1) * step
        rigid[n] = _PRESENCE[n] * (n / count + outer * total / squares)
    stiff = max(rigid.values())
    ext = {"moment": [1.2 * lever, stiff], "shear": [1.2 * lever, stiff]}
    e_m, e_v = 0.77 + edge / 9.1, 0.6 + edge / 10.0
    if lanes > 1:
        ext["moment"].append(e_m * more)
        ext["shear"].append(e_v * shear_more)
    fatigue = max(lever, rigid[1] / 1.2)
    return {
        "interior_moment": max(one, more) if lanes > 1 else one,
        "exterior_moment": max(ext["moment"]),
        "interior_shear": max(shear_one, shear_more) if lanes > 1 else shear_one,
        "exterior_shear": max(ext["shear"]),
        "interior_moment_fatigue": one / 1.2,
        "exterior_fatigue": fatigue,
        "interior_shear_fatigue": shear_one / 1.2,
        "deflection_factor": _PRESENCE[lanes] * lanes / count,
        "design_lanes": lanes,
        "one_lane_moment": one,
        "two_lane_moment": more,
        "lever_rule": lever,
        "rigid_section": stiff,
        "moment_correction": e_m,
        "shear_correction": e_v,
        "stiffness_term": term,
    } | ({"stiffness_parameter": kg / 1e4} if kg is not None else {})


register(
    Calculation(
        id=CALC_ID,
        name="Live load distribution factors of a steel I-girder bridge (AASHTO LRFD)",
        version="1.0.0",
        summary="Share of the design lanes that one girder carries in bending and shear: approximate formulas for the interior girder, and lever rule, correction factor and rigid cross-section for the exterior girder.",
        keywords=(
            "live load distribution factor steel girder bridge",
            "AASHTO 4.6.2.2 girder distribution factor",
            "lever rule exterior girder",
            "longitudinal stiffness parameter K_g",
            "钢梁桥 活载 横向分布系数",
            "杠杆原理法 外侧主梁 横向分布",
            "AASHTO 车道 横向分布系数",
        ),
        inputs=(
            Param("girder_spacing", "Spacing of the girders.", unit="mm", symbol="S", **_POS),
            Param("span", "Span. Near a pier, the mean of the two spans beside it.", unit="m", symbol="L", **_POS),
            Param(
                "deck_thickness",
                "Structural thickness of the concrete deck, without the wearing surface.",
                unit="mm",
                symbol="t_s",
                **_POS,
            ),
            Param(
                "girders",
                "Number of girders in the cross-section.",
                unit="1",
                symbol="N_b",
                whole=True,
                hard_min=4.0,
                hard_max=20.0,
            ),
            Param(
                "curb_distance",
                "Distance from the exterior girder to the face of the curb. Negative when the girder lies outside the curb.",
                unit="mm",
                symbol="d_e",
            ),
            Param(
                "steel_inertia",
                "Moment of inertia of the steel girder. Without it, the stiffness term is 1, as for a first design.",
                unit="cm^4",
                symbol="I",
                required=False,
                **_POS,
            ),
            Param("steel_area", "Area of the steel girder.", unit="mm^2", symbol="A", required=False, **_POS),
            Param(
                "deck_eccentricity",
                "Distance from the centroid of the steel girder to the middle of the deck.",
                unit="mm",
                symbol="e_g",
                required=False,
                **_POS,
            ),
            Param(
                "modular_ratio",
                "Modular ratio E/E_c.",
                unit="1",
                symbol="n",
                default=8.0,
                default_reason="Concrete of 28 MPa (4 ksi).",
                **_POS,
            ),
        ),
        outputs=(
            Output("interior_moment", "Factor for bending of an interior girder, in lanes.", "1", "g_m,int"),
            Output("exterior_moment", "Factor for bending of the exterior girder, in lanes.", "1", "g_m,ext"),
            Output("interior_shear", "Factor for shear of an interior girder, in lanes.", "1", "g_v,int"),
            Output("exterior_shear", "Factor for shear of the exterior girder, in lanes.", "1", "g_v,ext"),
            Output("interior_moment_fatigue", "Fatigue factor for bending of an interior girder.", "1", "g_mf,int"),
            Output("exterior_fatigue", "Fatigue factor for bending and shear of the exterior girder.", "1", "g_f,ext"),
            Output("interior_shear_fatigue", "Fatigue factor for shear of an interior girder.", "1", "g_vf,int"),
            Output("deflection_factor", "Factor for the live load deflection.", "1", "DF"),
            Output("design_lanes", "Number of design lanes.", "1", "N_L", intermediate=True),
            Output("one_lane_moment", "Interior bending factor for one lane.", "1", "g_1", intermediate=True),
            Output("two_lane_moment", "Interior bending factor for two or more lanes.", "1", "g_2", intermediate=True),
            Output(
                "lever_rule",
                "Exterior girder by the lever rule, without the presence factor.",
                "1",
                "R_1",
                intermediate=True,
            ),
            Output(
                "rigid_section",
                "Exterior girder with a rigid cross-section, with the presence factor.",
                "1",
                "R_s",
                intermediate=True,
            ),
            Output(
                "moment_correction",
                "Correction factor for bending of the exterior girder.",
                "1",
                "e_m",
                intermediate=True,
            ),
            Output(
                "shear_correction", "Correction factor for shear of the exterior girder.", "1", "e_v", intermediate=True
            ),
            Output("stiffness_term", "Stiffness term.", "1", "k_s", intermediate=True),
            Output("stiffness_parameter", "Longitudinal stiffness parameter.", "cm^4", "K_g", intermediate=True),
        ),
        formulas=(
            "S, L, d_e in ft, t_s in inches, K_g in in⁴",
            "k_s = [K_g/(12·L·t_s³)]^0.1, K_g = n·(I + A·e_g²)",
            "g_1 = 0.06 + (S/14)^0.4·(S/L)^0.3·k_s",
            "g_2 = 0.075 + (S/9.5)^0.6·(S/L)^0.2·k_s",
            "g_m,int = max(g_1, g_2)",
            "g_v,int = max[0.36 + S/25, 0.2 + S/12 − (S/35)²]",
            "e_m = 0.77 + d_e/9.1, e_v = 0.6 + d_e/10",
            "R_1 = 0.5·(S + d_e − 2)/S + 0.5·(S + d_e − 8)/S, terms ≥ 0",
            "R_s = max over N: m·[N/N_b + X_ext·Σe/Σx²]",
            "g_m,ext = max(1.2·R_1, e_m·g_2, R_s)",
            "g_v,ext = max(1.2·R_1, e_v·g_v2, R_s)",
            "Presence factor m = 1.2, 1.0, 0.85 for 1, 2, 3 lanes",
            "Fatigue: one lane, without m. DF = m·N_L/N_b",
        ),
        assumptions=(
            "All girders are parallel, equally spaced and of about the same stiffness.",
            "The deck is concrete. Cross-frames tie the girders together.",
            "The curbs lie symmetric to the girders. The first wheel stands 0.61 m (2 ft) from the curb.",
        ),
        limitations=(
            "Correction factors for skew are not included.",
            "Curved bridges and tub girders are not covered. For tub girders see mechanical/G-7612.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "i_girder",
                "7.2 (pages 27 to 38)",
                "The factors of the example are met: 0.807, 0.950, 1.082 and 0.950 lanes.",
            ),
        ),
        related=(
            "mechanical/G-7612",
            "mechanical/G-7613",
            "mechanical/G-7190",
        ),
        formula=_formula,
    )
)
