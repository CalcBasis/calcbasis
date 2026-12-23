"""mechanical/G-7640 — tee bracing member bolted through its flange in compression, after the FHWA superstructure manual 6.6.3.5.3."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7640"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    e, fy = v["elastic_modulus"], v["yield_strength"]
    area, d, tw, bf, tf = (v[n] for n in ("area", "depth", "stem_thickness", "flange_width", "flange_thickness"))
    ix, iy, j = v["inertia_x"] * 1e4, v["inertia_y"] * 1e4, v["torsion_constant"] * 1e4
    ybar, length = v["centroid"], v["length"] * 1000.0
    if not tf / 2.0 < ybar < d or tf >= d or tw >= bf:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the dimensions do not make a tee. No result is returned.",
            hint="The centroid is measured from the outer face of the flange and lies within the depth.",
        )
    root = sqrt(e / fy)
    flange, stem = bf / (2.0 * tf), d / tw
    if flange > 0.56 * root:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the flange is slender in compression. No result is returned.",
            hint="Use a tee with a thicker flange. Rolled tees meet this limit.",
        )
    if stem <= 0.75 * root:
        q = 1.0
    elif stem <= 1.03 * root:
        q = 1.908 - 1.22 * stem / root
    else:
        q = 0.69 * root**2 / stem**2
    # compression
    rx, ry = sqrt(ix / area), sqrt(iy / area)
    slender_x, slender_y = v["k_x"] * length / rx, v["k_y"] * length / ry
    shear_centre = ybar - tf / 2.0
    polar = shear_centre**2 + (ix + iy) / area
    h = 1.0 - shear_centre**2 / polar
    pex = pi**2 * e * area / slender_x**2
    pey = pi**2 * e * area / slender_y**2
    pez = 0.385 * e * j / polar
    both = pey + pez
    pft = both / (2.0 * h) * (1.0 - sqrt(1.0 - 4.0 * pey * pez * h / both**2))
    pe, po = min(pex, pft), q * fy * area
    pn = 0.658 ** (po / pe) * po if pe >= 0.44 * po else 0.877 * pe
    pr = v["phi_c"] * pn
    # second-order moment; equal eccentricity at both ends, so C_m = 1
    pu = v["axial_force"] * 1000.0
    if pu >= pex:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the force is above the elastic buckling load of the member. No result is returned.",
            hint="Use a larger tee or a shorter unbraced length.",
        )
    first = pu * (ybar + v["connection_offset"])
    magnifier = 1.0 / (1.0 - pu / pex)
    mu = magnifier * first
    # bending, flange in compression
    s_stem, s_flange = ix / (d - ybar), ix / ybar
    tip = mu / s_stem - pu / area
    gross = bf * tf + tw * (d - tf)
    if bf * tf >= gross / 2.0:
        y = gross / (2.0 * bf)
        zx = bf * (y**2 + (tf - y) ** 2) / 2.0 + tw * (d - tf) * ((d + tf) / 2.0 - y)
    else:
        y = tf + (gross / 2.0 - bf * tf) / tw
        zx = bf * tf * (y - tf / 2.0) + tw * ((y - tf) ** 2 + (d - y) ** 2) / 2.0
    yield_moment = fy * s_stem
    cap = 1.6 * yield_moment if tip >= 0.0 else yield_moment
    plastic = min(fy * zx, cap)
    b = (2.3 if tip >= 0.0 else -2.3) * d / length * sqrt(iy / j)
    lateral = pi * sqrt(e * iy * 0.385 * e * j) / length * (b + sqrt(1.0 + b**2))
    mn = min(plastic, lateral)
    if flange > 0.38 * root:
        full = min(fy * zx, 1.6 * yield_moment)
        mn = min(mn, full - (full - 0.7 * fy * s_flange) * (flange / root - 0.38) / 0.62)
    mr = v["phi_f"] * mn
    axial, bend = pu / pr, mu / mr
    ratio = axial + 8.0 / 9.0 * bend if axial >= 0.2 else axial / 2.0 + bend
    slender = max(slender_x, slender_y)
    if slender > v["slenderness_limit"]:
        ctx.warn("too_slender", "The slenderness is above the limit for a compression member.")
    if ratio > 1.0:
        ctx.warn("overstressed", "The member does not carry the force with its eccentricity. Use a larger tee.")
    if tip < 0.0:
        ctx.warn("stem_compression", "The tip of the stem is in compression, so the lower bending limits govern.")
    return {
        "interaction_ratio": ratio,
        "axial_resistance": pr / 1000.0,
        "moment_resistance": mr / 1.0e6,
        "design_moment": mu / 1.0e6,
        "slenderness": slender,
        "first_order_moment": first / 1.0e6,
        "moment_magnifier": magnifier,
        "flexural_buckling_load": pex / 1000.0,
        "flexural_torsional_load": pft / 1000.0,
        "slender_factor": q,
        "plastic_modulus": zx / 1000.0,
        "lateral_buckling_moment": lateral / 1.0e6,
        "stem_stress": tip,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tee bracing member bolted through its flange: eccentric compression (AASHTO LRFD)",
        version="1.0.0",
        summary="Compression resistance of a structural tee with flexural and flexural-torsional buckling, bending from the eccentric flange connection with second-order effects, and the interaction check, for bridge cross-frames and lateral bracing.",
        keywords=(
            "structural tee bracing member eccentric compression bridge",
            "WT lateral bracing tub girder top flange",
            "tee section beam-column flange connected",
            "cross-frame tee member design AASHTO",
            "T形钢 撑杆 偏心受压 钢桥",
            "槽形梁 上平联 T形 杆件",
            "横联 T形杆件 翼缘连接 压弯",
        ),
        inputs=(
            Param("axial_force", "Factored compression in the member.", unit="kN", symbol="P_u", **_POS),
            Param("length", "Length of the member between its connections.", unit="m", symbol="L", **_POS),
            Param("area", "Area of the tee.", unit="mm^2", symbol="A", **_POS),
            Param("depth", "Full depth of the tee.", unit="mm", symbol="d", **_POS),
            Param("stem_thickness", "Thickness of the stem.", unit="mm", symbol="t_w", **_POS),
            Param("flange_width", "Width of the flange.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Thickness of the flange.", unit="mm", symbol="t_f", **_POS),
            Param(
                "centroid",
                "Distance from the outer face of the flange to the centroid.",
                unit="mm",
                symbol="y_c",
                **_POS,
            ),
            Param(
                "inertia_x",
                "Moment of inertia about the axis parallel to the flange.",
                unit="cm^4",
                symbol="I_x",
                **_POS,
            ),
            Param("inertia_y", "Moment of inertia about the axis in the stem.", unit="cm^4", symbol="I_y", **_POS),
            Param("torsion_constant", "Torsion constant.", unit="cm^4", symbol="J", **_POS),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "connection_offset",
                "Distance from the outer face of the flange to the middle of the plate that it is bolted to.",
                unit="mm",
                symbol="e_c",
                hard_min=0.0,
            ),
            Param(
                "k_x",
                "Effective length factor for buckling in the plane of the stem.",
                unit="1",
                symbol="K_x",
                default=1.0,
                default_reason="Used in the manual when only the connected flanges give restraint.",
                **_POS,
            ),
            Param(
                "k_y",
                "Effective length factor for buckling out of the plane of the stem.",
                unit="1",
                symbol="K_y",
                default=0.75,
                default_reason="AASHTO LRFD value for bolted or welded connections at both ends.",
                **_POS,
            ),
            Param(
                "slenderness_limit",
                "Largest slenderness.",
                unit="1",
                symbol="λ_max",
                default=120.0,
                default_reason="AASHTO LRFD limit for primary members in compression.",
                **_POS,
            ),
            Param(
                "phi_c",
                "Resistance factor for compression.",
                unit="1",
                symbol="φ_c",
                default=0.95,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "phi_f",
                "Resistance factor for bending.",
                unit="1",
                symbol="φ_f",
                default=1.0,
                default_reason="AASHTO LRFD value used in the examples.",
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
        ),
        outputs=(
            Output(
                "interaction_ratio",
                "Use of the member under compression and bending. It must not be above 1.",
                "1",
                "η",
            ),
            Output("axial_resistance", "Factored compression resistance.", "kN", "P_r"),
            Output("moment_resistance", "Factored bending resistance.", "kN*m", "M_r"),
            Output("design_moment", "Moment from the eccentricity with second-order effects.", "kN*m", "M_u"),
            Output("slenderness", "Largest slenderness.", "1", "λ_s"),
            Output("first_order_moment", "Moment from the eccentricity.", "kN*m", "M_1", intermediate=True),
            Output("moment_magnifier", "Factor for second-order effects.", "1", "δ_b", intermediate=True),
            Output(
                "flexural_buckling_load",
                "Elastic buckling load in the plane of the stem.",
                "kN",
                "P_ex",
                intermediate=True,
            ),
            Output(
                "flexural_torsional_load", "Elastic flexural-torsional buckling load.", "kN", "P_ft", intermediate=True
            ),
            Output("slender_factor", "Reduction factor for a slender stem.", "1", "Q", intermediate=True),
            Output("plastic_modulus", "Plastic section modulus without the fillets.", "cm^3", "Z_x", intermediate=True),
            Output("lateral_buckling_moment", "Lateral torsional buckling moment.", "kN*m", "M_lt", intermediate=True),
            Output(
                "stem_stress", "Stress at the tip of the stem, tension positive.", "MPa", "f_tip", intermediate=True
            ),
        ),
        formulas=(
            "P_ex = π²·E·A/(K_x·L/r_x)², P_ey = π²·E·A/(K_y·L/r_y)²",
            "P_ez = 0.385·E·J/r_o²",
            "P_ft = (P_ey + P_ez)/(2·H)·[1 − √(1 − 4·P_ey·P_ez·H/(P_ey + P_ez)²)]",
            "P_n = 0.658^(P_o/P_e)·P_o if P_e ≥ 0.44·P_o, else 0.877·P_e; P_o = Q·F_y·A",
            "M_u = P_u·(y_c + e_c)/(1 − P_u/P_ex)",
            "Yielding: M_n = F_y·Z_x ≤ 1.6·M_y (stem in tension) or M_y (stem in compression)",
            "M_lt = π·√(E·I_y·G·J)/L·[B + √(1 + B²)], B = ±2.3·(d/L)·√(I_y/J)",
            "P_u/P_r ≥ 0.2: η = P_u/P_r + 8·M_u/(9·M_r); else η = P_u/(2·P_r) + M_u/M_r",
        ),
        assumptions=(
            "The force has the same eccentricity at both ends, so the moment is uniform.",
            "The flange is bolted and the centroid lies on the stem side of the plate.",
            "Warping stiffness is taken as zero, as usual for tees.",
        ),
        limitations=(
            "Only compression. For tension use a net section check with shear lag.",
            "Bending from the own weight of the member and forces from the overhang brackets are not included.",
            "A tee with a slender flange is refused.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "6.6.3.5.3 (pages 6.727 to 6.741) and 6.6.3.4.2.4.3",
                "The example of a WT7x37 gives 325 kip, 500 kip-in and a ratio of 0.82.",
            ),
        ),
        related=(
            "mechanical/G-3008",
            "mechanical/G-7636",
        ),
        formula=_formula,
    )
)
