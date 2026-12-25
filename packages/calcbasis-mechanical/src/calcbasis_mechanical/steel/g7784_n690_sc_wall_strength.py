"""mechanical/G-7784 — strengths of a steel-plate composite wall, ANSI/AISC N690-24 section N9.3."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

MODULI = {"carbon_or_duplex": (200000.0, 77200.0), "austenitic": (193000.0, 74500.0)}


def _core(v):
    core = v["wall_thickness"] - 2.0 * v["faceplate_thickness"]
    if core <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the faceplates fill the wall. No result is returned.",
            hint="Check the two thicknesses.",
        )
    share = 2.0 * v["faceplate_thickness"] / v["wall_thickness"]
    if not 0.015 - 1e-12 <= share <= 0.10 + 1e-12:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the steel is {share:.3f} of the wall thickness. Appendix N9 covers 0.015 to 0.10. No result is returned.",
            hint="Change the faceplate or the wall thickness.",
        )
    return core, share


CALC_ID = "mechanical/G-7784"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    core, share = _core(v)
    wall, plate, fy, fc = v["wall_thickness"], v["faceplate_thickness"], v["yield_strength"], v["concrete_strength"]
    steel, shear = MODULI[v["faceplate_steel"]]
    concrete = 0.043 * v["concrete_density"] ** 1.5 * sqrt(fc)
    asd = v["design_method"] == "ASD"

    def available(value, phi, omega):
        return value / omega if asd else phi * value

    # per millimetre of wall width, N/mm = kN/m
    area, net = 2.0 * plate, 2.0 * plate * v["net_area_ratio"]
    yielding, rupture = fy * area, v["tensile_strength"] * net
    out = {
        "tension_strength": min(available(yielding, 0.90, 1.67), available(rupture, 0.75, 2.00)),
        "tension_nominal": min(yielding, rupture),
    }
    if rupture <= yielding:
        ctx.warn(
            "rupture_before_yielding",
            "The holes let the faceplate break before it yields. The standard does not allow this.",
        )
    squash = fy * net + 0.85 * fc * core
    stiffness = steel * plate * (wall - plate) ** 2 / 2.0 + 0.60 * concrete * core**3 / 12.0
    elastic = pi**2 * stiffness / (v["effective_length"] * 1e3) ** 2
    ratio = squash / elastic
    column = squash * 0.658**ratio if ratio <= 2.25 else 0.877 * elastic
    out |= {
        "compression_strength": available(column, 0.75, 2.00),
        "compression_nominal": column,
        "squash_load": squash,
        "euler_load": elastic,
    }
    moment = fy * plate * wall
    out |= {"bending_strength": available(moment, 0.90, 1.67) / 1e3, "bending_nominal": moment / 1e3}
    ks = shear * area
    ksc = 0.7 * (concrete * core) * (steel * area) / (4.0 * steel * area + concrete * core)
    inplane = min((ks + ksc) / sqrt(3.0 * ks**2 + ksc**2), 1.0) * yielding
    out |= {"inplane_shear_strength": available(inplane, 0.90, 1.67), "inplane_shear_nominal": inplane}
    alone = 0.166 * sqrt(fc) * core
    long, wide, tie = v["tie_spacing_along"], v["tie_spacing_across"], v["tie_strength"] * 1e3
    ductile = v["tie_type"] == "yielding"
    if max(long, wide) > wall:
        ctx.warn("ties_too_far", "The ties are more than one wall thickness apart. The standard does not allow this.")
    if max(long, wide) <= wall / 2.0 * (1.0 + 1e-9):
        ties = (1.0 if ductile else 0.5) * core / long * tie / wide
        cross, soft = alone + ties, ductile
    else:
        ties = tie / wide
        cross, soft = max(alone, ties), ductile and ties >= alone
        ctx.warn(
            "ties_far_apart", "The ties are more than half a wall thickness apart. Concrete and ties cannot be added."
        )
    out |= {
        "cross_shear_strength": available(cross, 0.90, 1.67) if soft else available(cross, 0.75, 2.00),
        "cross_shear_nominal": cross,
        "concrete_shear": alone,
        "tie_shear": ties,
    }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel-plate composite wall: strength in tension, compression, bending and shear (AISC N690-24)",
        version="1.0.0",
        summary="Available strengths per metre of a steel-plate composite (SC) wall in a nuclear facility: tension, compression, out-of-plane bending, in-plane shear and out-of-plane shear, each for one kind of force alone.",
        keywords=(
            "AISC N690",
            "nuclear facility steel structure",
            "核设施 钢结构 AISC N690",
            "steel-plate composite wall",
            "SC wall",
            "钢板混凝土 SC 墙",
            "SC wall in-plane shear strength",
            "SC wall out-of-plane shear strength",
            "SC wall flexural strength",
            "steel-plate composite compressive strength",
            "tie bar shear contribution",
            "SC 墙 面内抗剪",
            "SC 墙 面外抗剪",
            "钢板混凝土墙 抗弯",
            "钢板混凝土墙 抗压 承载力",
        ),
        inputs=(
            Param(
                "wall_thickness", "Total thickness of the wall, with both faceplates.", unit="mm", symbol="t_sc", **_POS
            ),
            Param(
                "faceplate_thickness",
                "Thickness of one faceplate.",
                unit="mm",
                symbol="t_p",
                hard_min=6.0,
                hard_max=38.0,
            ),
            Param(
                "faceplate_steel",
                "carbon_or_duplex: E = 200,000 MPa. austenitic: austenitic stainless steel, E = 193,000 MPa.",
                kind="choice",
                choices=("carbon_or_duplex", "austenitic"),
                default="carbon_or_duplex",
                default_reason="Carbon steel faceplates.",
            ),
            Param(
                "yield_strength",
                "Specified minimum yield stress of the faceplates.",
                unit="MPa",
                symbol="F_y",
                hard_min=345.0,
                hard_max=550.0,
            ),
            Param(
                "tensile_strength",
                "Specified minimum tensile strength of the faceplates.",
                unit="MPa",
                symbol="F_u",
                **_POS,
            ),
            Param(
                "net_area_ratio",
                "Net over gross area of the faceplates.",
                unit="1",
                symbol="A_n/A_g",
                default=1.0,
                default_reason="No holes.",
                hard_max=1.0,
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
                symbol="w_c",
                hard_min=1500.0,
                hard_max=2500.0,
            ),
            Param(
                "effective_length",
                "Effective length of the wall for buckling out of its plane.",
                unit="m",
                symbol="L_c",
                **_POS,
            ),
            Param(
                "tie_type", "yielding or nonyielding, from G-7782.", kind="choice", choices=("yielding", "nonyielding")
            ),
            Param(
                "tie_strength",
                "Nominal tensile strength of one tie: its yield strength for yielding ties, otherwise the rupture strength of the tie or its joint.",
                unit="kN",
                symbol="F_t",
                **_POS,
            ),
            Param(
                "tie_spacing_along",
                "Spacing of the ties in the direction of the out-of-plane shear.",
                unit="mm",
                symbol="s_tl",
                **_POS,
            ),
            Param("tie_spacing_across", "Spacing of the ties across this direction.", unit="mm", symbol="s_tt", **_POS),
            Param(
                "design_method",
                "LRFD or ASD. The forces must be of this method.",
                kind="choice",
                choices=("LRFD", "ASD"),
                default="LRFD",
                default_reason="Common in new designs.",
            ),
        ),
        outputs=(
            Output("tension_strength", "Available tensile strength per metre.", "kN/m", "T_c"),
            Output("compression_strength", "Available compressive strength per metre.", "kN/m", "P_c"),
            Output("bending_strength", "Available bending strength per metre, out of plane.", "kN*m/m", "M_c"),
            Output("inplane_shear_strength", "Available in-plane shear strength per metre.", "kN/m", "V_ci"),
            Output("cross_shear_strength", "Available out-of-plane shear strength per metre.", "kN/m", "V_co"),
            Output("tension_nominal", "Nominal tensile strength.", "kN/m", "T_n"),
            Output("compression_nominal", "Nominal compressive strength.", "kN/m", "P_n"),
            Output("squash_load", "Nominal strength without buckling.", "kN/m", "P_no"),
            Output("bending_nominal", "Nominal bending strength.", "kN*m/m", "M_n"),
            Output("inplane_shear_nominal", "Nominal in-plane shear strength.", "kN/m", "V_ni"),
            Output("cross_shear_nominal", "Nominal out-of-plane shear strength.", "kN/m", "V_no"),
            Output("concrete_shear", "Part of the concrete in it.", "kN/m", "V_conc"),
            Output("tie_shear", "Part of the ties in it.", "kN/m", "V_s"),
            Output("euler_load", "Elastic buckling load per metre.", "kN/m", "P_e", intermediate=True),
        ),
        formulas=(
            "A_s = 2·t_p, A_sn = A_s·(A_n/A_g), t_c = t_sc − 2·t_p",
            "T_n = min(F_y·A_s, F_u·A_sn), φ = 0.90 and 0.75, Ω = 1.67 and 2.00",
            "P_no = F_y·A_sn + 0.85·f'_c·t_c, P_e = π²·(E_s·I_s + 0.60·E_c·I_c)/L_c²",
            "P_n = 0.658^(P_no/P_e)·P_no for P_no/P_e ≤ 2.25, else 0.877·P_e, φ = 0.75, Ω = 2.00",
            "M_n = F_y·t_p·t_sc, φ = 0.90, Ω = 1.67",
            "V_ni = (K_s + K_sc)/√(3·K_s² + K_sc²)·F_y·A_s ≤ F_y·A_s, φ = 0.90, Ω = 1.67",
            "K_s = G_s·A_s, K_sc = 0.7·(E_c·A_c)·(E_s·A_s)/(4·E_s·A_s + E_c·A_c)",
            "V_conc = 0.166·√f'_c·t_c, ties up to t_sc/2 apart: V_no = V_conc + V_s",
            "V_s = ξ·(t_c/s_tl)·F_t/s_tt, ξ = 1.0 (yielding), 0.5 (nonyielding)",
            "ties further apart: V_no = max(V_conc, F_t/s_tt)",
            "out of plane: φ = 0.90, Ω = 1.67 with yielding ties, 0.75 and 2.00 otherwise",
        ),
        assumptions=(
            "Both faceplates have the same thickness and the same steel, and the wall has two faceplates with ties through the concrete.",
            "Values per metre of wall are for a strip 1 m wide.",
            "A_c = t_c, I_s = t_p·(t_sc − t_p)²/2 and I_c = t_c³/12 per unit width. E_c = 0.043·w_c^1.5·√f'_c.",
            "The faceplates keep the slenderness limit of G-7782 and yield before they buckle.",
        ),
        limitations=(
            "Appendix N9 covers walls with two faceplates in safety-related nuclear structures. Other composite walls have other rules, see mechanical/G-7763.",
            "Forces that act together need G-7785.",
            "The strength of the ties needs a test or a check of their welds to the faceplates.",
            "The connections must be stronger than the wall, or carry twice the seismic force.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC N690-24, Specification for Safety-Related Steel Structures for Nuclear Facilities, October 4, 2024",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections N9.3.1 to N9.3.5, equations A-N9-16 to A-N9-25",
                note="Tension, compression, bending, in-plane and out-of-plane shear. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="ANSI/AISC 360-22, Specification for Structural Steel Buildings (August 1, 2022, as revised in January 2025)",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections D2 and I2.1b",
                note="Tension of the faceplates; column curve and factors of filled members. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7785",
            "mechanical/G-7782",
            "mechanical/G-7763",
        ),
        formula=_formula,
    )
)
