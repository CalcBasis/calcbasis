"""mechanical/G-7196 — longitudinal stiffener on the web of a bridge girder, AASHTO LRFD 6.10.11.3 and 6.10.1.9.2."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7196"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    d, tw, dc, ds = v["web_depth"], v["web_thickness"], v["web_compression_depth"], v["stiffener_position"]
    bl, ts, spacing = v["stiffener_width"], v["stiffener_thickness"], v["transverse_spacing"]
    fyc, e, rh = v["yield_strength"], v["elastic_modulus"], v["hybrid_factor"]
    fyw, fys = v["web_yield_strength"] or fyc, v["stiffener_yield_strength"] or fyc
    if dc >= d or ds >= dc:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the stiffener must lie in the compressed part of the web. No result is returned.",
            hint="Enter D_c below the web depth and the stiffener distance d_s below D_c.",
        )
    if d / tw > 300.0:
        ctx.warn("web_too_slender", "D/t_w is above 300, the limit with a longitudinal stiffener.")
    plain = 9.0 / (dc / d) ** 2
    if ds / dc >= 0.4:
        k = max(5.17 / (ds / d) ** 2, plain)
    else:
        k = 11.64 / ((dc - ds) / d) ** 2
    elastic = 0.9 * e * k / (d / tw) ** 2
    fcrw = min(elastic, rh * fyc, fyw / 0.7)
    strip = 18.0 * tw * min(fyw / fys, 1.0)
    plate, web = bl * ts, strip * tw
    arm = 0.5 * (bl + tw)
    area = plate + web
    inertia = ts * bl**3 / 12.0 + strip * tw**3 / 12.0 + plate * web / area * arm**2
    radius = sqrt(inertia / area)
    beta, z = 1.0, None
    if v["curve_radius"] is not None:
        z = 0.95 * spacing**2 / (v["curve_radius"] * 1000.0 * tw)
        if z > 10.0:
            ctx.warn("curvature_parameter", "The curvature parameter Z is above 10: the value 10 is used.")
            z = 10.0
        beta = 1.0 + z / (12.0 if v["stiffener_side"] == "inner" else 6.0)
    aspect = spacing / d
    needed = max(d * tw**3 * (2.4 * aspect**2 - 0.13) * beta, 0.0)
    root = 1.0 - 0.6 * fyc / (rh * fys)
    if root <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the stiffener steel is too weak for the flange steel. No result is returned.",
            hint="Use a stiffener with a yield strength near that of the compression flange.",
        )
    radius_needed = 0.16 * spacing * sqrt(fys / e) / sqrt(root)
    width_limit = 0.48 * ts * sqrt(e / fys)
    ratios = {"width": bl / width_limit, "inertia": needed / inertia, "radius": radius_needed / radius}
    out = {}
    if v["flange_stress"] is not None:
        stress = v["flange_stress"] * (1.0 - ds / dc)
        out["stiffener_stress"] = stress
        ratios["stress"] = stress / (v["bending_factor"] * rh * fys)
        out["web_buckling_ratio"] = v["flange_stress"] / fcrw
        if out["web_buckling_ratio"] > 1.0:
            ctx.warn(
                "web_bend_buckling",
                "The flange stress is above F_crw. This limit holds in construction and Service II.",
            )
    out |= {f"{name}_ratio": value for name, value in ratios.items()}
    out["utilisation"] = max(ratios.values())
    if out["utilisation"] > 1.0:
        ctx.warn("stiffener_too_small", "The stiffener does not meet all its rules.")
    if d / tw > 0.95 * sqrt(e * k / fyc):
        ctx.warn(
            "load_shedding", "The web still buckles before the flange yields: take R_b below 1 from mechanical/G-7185."
        )
    out |= {
        "web_buckling_stress": fcrw,
        "buckling_coefficient": k,
        "inertia": inertia / 1e4,
        "required_inertia": needed / 1e4,
        "radius_of_gyration": radius,
        "required_radius": radius_needed,
        "width_limit": width_limit,
        "curvature_factor": beta,
    }
    if z is not None:
        out["curvature_parameter"] = z
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Longitudinal web stiffener of a bridge girder (AASHTO LRFD)",
        version="1.0.0",
        summary="Bend-buckling resistance of a web with one longitudinal stiffener, and the size of the stiffener: width, inertia, radius of gyration and stress, for straight and curved girders.",
        keywords=(
            "longitudinal stiffener bridge girder web",
            "web bend-buckling coefficient with longitudinal stiffener",
            "AASHTO 6.10.11.3 stiffener inertia",
            "deep plate girder longitudinally stiffened web",
            "钢桥 主梁 纵向加劲肋",
            "腹板 纵向加劲肋 惯性矩 弯曲屈曲",
            "高腹板 钢板梁 水平加劲肋",
        ),
        inputs=(
            Param("web_depth", "Web depth.", unit="mm", symbol="D", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("web_compression_depth", "Depth of the web in compression.", unit="mm", symbol="D_c", **_POS),
            Param(
                "stiffener_position",
                "Distance from the compression flange to the stiffener. The best place is 0.4·D_c.",
                unit="mm",
                symbol="d_s",
                **_POS,
            ),
            Param(
                "stiffener_width",
                "Projecting width of the stiffener plate, on one side of the web.",
                unit="mm",
                symbol="b_l",
                **_POS,
            ),
            Param("stiffener_thickness", "Thickness of the stiffener plate.", unit="mm", symbol="t_s", **_POS),
            Param("transverse_spacing", "Distance between the transverse stiffeners.", unit="mm", symbol="d_o", **_POS),
            Param("yield_strength", "Yield strength of the compression flange.", unit="MPa", symbol="F_yc", **_POS),
            Param(
                "web_yield_strength",
                "Yield strength of the web. Without it, that of the flange.",
                unit="MPa",
                symbol="F_yw",
                required=False,
                **_POS,
            ),
            Param(
                "stiffener_yield_strength",
                "Yield strength of the stiffener. Without it, that of the flange.",
                unit="MPa",
                symbol="F_ys",
                required=False,
                **_POS,
            ),
            Param(
                "flange_stress",
                "Factored stress in the compression flange.",
                unit="MPa",
                symbol="f_bu",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "curve_radius",
                "Radius of the girder. For curved girders.",
                unit="m",
                symbol="R",
                required=False,
                **_POS,
            ),
            Param(
                "stiffener_side",
                "Side of the stiffener on a curved girder: outer (away from the centre of curvature) or inner.",
                kind="choice",
                choices=("outer", "inner"),
                default="outer",
                default_reason="The side with the larger inertia.",
            ),
            Param(
                "hybrid_factor",
                "Hybrid factor.",
                unit="1",
                symbol="R_h",
                default=1.0,
                default_reason="Same strength in web and flanges.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
            Param(
                "bending_factor",
                "Resistance factor for bending.",
                unit="1",
                symbol="φ_f",
                default=1.0,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("web_buckling_stress", "Bend-buckling resistance of the web.", "MPa", "F_crw"),
            Output("utilisation", "Largest ratio of the stiffener rules.", "1", "U"),
            Output("web_buckling_ratio", "Flange stress over the bend-buckling resistance.", "1", "U_w"),
            Output("width_ratio", "Width over its limit.", "1", "U_b"),
            Output("inertia_ratio", "Needed over present moment of inertia.", "1", "U_I"),
            Output("radius_ratio", "Needed over present radius of gyration.", "1", "U_r"),
            Output("stress_ratio", "Stress in the stiffener over its resistance.", "1", "U_s"),
            Output("stiffener_stress", "Bending stress at the stiffener.", "MPa", "f_s", intermediate=True),
            Output("buckling_coefficient", "Bend-buckling coefficient.", "1", "k", intermediate=True),
            Output(
                "inertia", "Moment of inertia of the stiffener with its web strip.", "cm^4", "I_l", intermediate=True
            ),
            Output("required_inertia", "Needed moment of inertia.", "cm^4", "I_l,req", intermediate=True),
            Output(
                "radius_of_gyration",
                "Radius of gyration of the stiffener with its web strip.",
                "mm",
                "r",
                intermediate=True,
            ),
            Output("required_radius", "Needed radius of gyration.", "mm", "r_req", intermediate=True),
            Output("width_limit", "Largest width of the stiffener.", "mm", "b_l,max", intermediate=True),
            Output("curvature_factor", "Factor for curved girders.", "1", "β", intermediate=True),
            Output("curvature_parameter", "Curvature parameter.", "1", "Z", intermediate=True),
        ),
        formulas=(
            "F_crw = 0.9·E·k/(D/t_w)² ≤ R_h·F_yc and F_yw/0.7",
            "d_s/D_c ≥ 0.4: k = 5.17/(d_s/D)² ≥ 9/(D_c/D)²",
            "d_s/D_c < 0.4: k = 11.64/((D_c − d_s)/D)²",
            "f_s = f_bu·(1 − d_s/D_c) ≤ φ_f·R_h·F_ys",
            "b_l ≤ 0.48·t_s·√(E/F_ys)",
            "I_l ≥ D·t_w³·[2.4·(d_o/D)² − 0.13]·β",
            "r ≥ 0.16·d_o·√(F_ys/E)/√(1 − 0.6·F_yc/(R_h·F_ys))",
            "I_l, r: plate b_l × t_s with a web strip 18·t_w·min(F_yw/F_ys, 1)",
            "Straight: β = 1. Curved: Z = 0.95·d_o²/(R·t_w) ≤ 10",
            "Outer side: β = Z/6 + 1. Inner side: β = Z/12 + 1",
        ),
        assumptions=(
            "There is one flat stiffener on one side of the web.",
            "The stress varies in a straight line over the web.",
            "Transverse stiffeners hold the longitudinal one at the spacing d_o.",
        ),
        limitations=(
            "Girders with axial force are not covered.",
            "The transverse stiffeners need more inertia when there is a longitudinal stiffener. That rule is not included here.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("behavior", "5.3.2 and 5.3.10.2 to 5.3.10.3 (equations 5.3.10-2 to 5.3.10-10)"),),
        related=(
            "mechanical/G-7184",
            "mechanical/G-7185",
            "mechanical/G-7186",
        ),
        formula=_formula,
    )
)
