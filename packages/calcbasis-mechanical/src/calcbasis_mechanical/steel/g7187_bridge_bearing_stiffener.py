"""mechanical/G-7187 — bearing stiffeners of a plate girder, AASHTO LRFD 6.10.11.2."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7187"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    d, tw, bt, tp, clip = v["web_depth"], v["web_thickness"], v["stiffener_width"], v["stiffener_thickness"], v["clip"]
    fys, e = v["yield_strength"], v["elastic_modulus"]
    pairs, spacing = int(v["pair_count"]), v["pair_spacing"]
    if clip >= bt:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: clip is not smaller than stiffener_width. No result is returned.",
            hint="Enter the part of the width that is cut off at the flange weld.",
        )
    if (pairs > 1) != (spacing is not None):
        raise CalcError(
            "missing_input" if pairs > 1 else "invalid_value",
            f"{CALC_ID}: pair_spacing goes with two or more pairs. No result is returned.",
            hint="Enter the distance between the centres of the pairs, or leave it out for one pair.",
        )
    max_width = 0.48 * tp * sqrt(e / fys)
    a_pn = 2.0 * pairs * (bt - clip) * tp
    bearing = v["bearing_factor"] * 1.4 * a_pn * fys / 1000.0
    strip = 18.0 * tw + (pairs - 1) * (spacing or 0.0)
    area = 2.0 * pairs * bt * tp + strip * tw
    inertia = pairs * tp * (2.0 * bt + tw) ** 3 / 12.0
    radius = sqrt(inertia / area)
    slenderness = 0.75 * d / radius
    pe = pi**2 * e / slenderness**2 * area
    po = fys * area
    pn = 0.658 ** (po / pe) * po if pe >= 0.44 * po else 0.877 * pe
    axial = v["compression_factor"] * pn / 1000.0
    design = min(bearing, axial)
    out = {
        "design_resistance": design,
        "bearing_resistance": bearing,
        "column_resistance": axial,
        "maximum_width": max_width,
        "bearing_area": a_pn,
        "column_area": area,
        "radius_of_gyration": radius,
        "slenderness": slenderness,
        "euler_load": pe / 1000.0,
        "yield_load": po / 1000.0,
    }
    if bt > max_width:
        ctx.warn("stiffener_too_wide", "The plate is wider than 0.48·t_p·√(E/F_ys): local buckling is not excluded.")
    if v["reaction"] is not None:
        out["utilisation"] = max(v["reaction"] / design, bt / max_width)
        if v["reaction"] > design:
            ctx.warn("overstressed", "The reaction is above the design resistance.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bearing stiffeners of a bridge girder (AASHTO LRFD)",
        version="1.0.0",
        summary="Bearing stiffeners at the support of a steel plate girder: plate width, bearing on the flange, and the stiffeners with a strip of web as a column.",
        keywords=(
            "AASHTO 6.10.11.2 bearing stiffener",
            "bridge girder bearing stiffener column resistance",
            "bearing stiffener milled to bear plate girder",
            "abutment stiffener steel bridge reaction",
            "桥梁钢板梁 支承加劲肋 AASHTO",
            "支座加劲肋 端面承压 柱稳定",
            "钢桥 支座反力 加劲肋",
        ),
        inputs=(
            Param("web_depth", "Web depth.", unit="mm", symbol="D", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("stiffener_width", "Width of one plate.", unit="mm", symbol="b_t", **_POS),
            Param("stiffener_thickness", "Thickness of the plates.", unit="mm", symbol="t_p", **_POS),
            Param("clip", "Width cut off at the flange-to-web weld.", unit="mm", symbol="c", hard_min=0.0),
            Param("yield_strength", "Yield strength of the stiffeners.", unit="MPa", symbol="F_ys", **_POS),
            Param(
                "pair_count",
                "Pairs of plates, one plate on each side of the web.",
                unit="1",
                symbol="n",
                default=1.0,
                default_reason="One pair.",
                whole=True,
                hard_min=1.0,
                hard_max=4.0,
            ),
            Param(
                "pair_spacing",
                "Distance between the centres of the pairs.",
                unit="mm",
                symbol="s",
                required=False,
                **_POS,
            ),
            Param("reaction", "Factored reaction.", unit="kN", symbol="R_u", required=False, **_POS),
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
                "bearing_factor",
                "Resistance factor for bearing on milled surfaces.",
                unit="1",
                symbol="φ_b",
                default=1.0,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "compression_factor",
                "Resistance factor for compression.",
                unit="1",
                symbol="φ_c",
                default=0.95,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("design_resistance", "Smaller of the two resistances.", "kN", "R_r"),
            Output("utilisation", "Largest of the checks, with the plate width.", "1", "U"),
            Output("bearing_resistance", "Design resistance in bearing on the flange.", "kN", "φ_b·R_sb"),
            Output("column_resistance", "Design resistance as a column.", "kN", "φ_c·P_n"),
            Output("maximum_width", "Largest allowed width of a plate.", "mm", "b_t,max"),
            Output("bearing_area", "Bearing area of the plates.", "mm^2", "A_pn", intermediate=True),
            Output("column_area", "Area of the column with the web strip.", "mm^2", "A_s", intermediate=True),
            Output("radius_of_gyration", "Radius of gyration about the web plane.", "mm", "r_s", intermediate=True),
            Output("slenderness", "Slenderness of the column.", "1", "Kl/r_s", intermediate=True),
            Output("euler_load", "Elastic buckling load.", "kN", "P_e", intermediate=True),
            Output("yield_load", "Yield load.", "kN", "P_o", intermediate=True),
        ),
        formulas=(
            "b_t ≤ 0.48·t_p·√(E/F_ys)",
            "R_sb = 1.4·A_pn·F_ys, A_pn = 2·n·(b_t − c)·t_p",
            "A_s = 2·n·b_t·t_p + t_w·[18·t_w + (n − 1)·s]",
            "I_s = n·t_p·(2·b_t + t_w)³/12, r_s = √(I_s/A_s), K·l = 0.75·D",
            "P_e = π²·E·A_s/(K·l/r_s)², P_o = F_ys·A_s",
            "P_e ≥ 0.44·P_o: P_n = 0.658^(P_o/P_e)·P_o, otherwise P_n = 0.877·P_e",
            "R_r = min(φ_b·R_sb, φ_c·P_n)",
        ),
        assumptions=(
            "Plates in pairs, welded to the web over the full depth and milled to bear on the flange.",
            "The web strip reaches 9·t_w beyond the outer plates. Its inertia is left out, on the safe side.",
            "The web is at least as strong as the stiffeners.",
        ),
        limitations=(
            "The weld between stiffener and web is not checked.",
            "At inner supports of hybrid girders with a weaker web the standard may exclude the web strip.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa("i_girder", "10.6.1 (AASHTO LRFD 6.10.11.2)"),
            fhwa("two_span", "column resistance, equations 6.9.4.1.1-1 and -2"),
        ),
        related=(
            "mechanical/G-7186",
            "mechanical/G-7126",
            "mechanical/G-5305",
        ),
        formula=_formula,
    )
)
