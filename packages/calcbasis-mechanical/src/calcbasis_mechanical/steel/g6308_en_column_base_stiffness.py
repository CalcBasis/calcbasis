"""mechanical/G-6308 — rotational stiffness of an exposed column base, EN 1993-1-8 6.3.4 and table 6.12."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6308"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
PSI_BASE_PLATE = 2.7  # table 6.8, base plate connections

EN_1993 = Source(
    title="EN 1993-1-8:2005, Eurocode 3: Design of steel structures, part 1-8: Design of joints",
    publisher="CEN",
    license_status="method_cited",
    section="6.3.1(4) to (6), table 6.8, table 6.10, table 6.11 (k13, k15, k16), 6.3.4 and table 6.12",
    note="k13 = E_c·√(b_eff·l_eff)/(1.275E); k15 = 0.85·l_eff·t_p³/m³ with prying, 0.425·l_eff·t_p³/m³ without; "
    "k16 = 1.6A_s/L_b with prying, 2.0A_s/L_b without; prying forces may develop if L_b ≤ 8.8m³A_s/(l_eff·t_p³); "
    "L_b = 8d + grout + plate + washer + half the nut height; A_s is the tensile stress area of the bolt or of the "
    "anchor bolt (1.5). Table 6.12: S_j = E·z²/(μ·Σ1/k)·e/(e + e_k), "
    "e = M_Ed/N_Ed, with the lever arm and e_k for each of the four patterns of tension and compression. "
    "μ = 1 for M_j,Ed ≤ 2/3·M_j,Rd, else (1.5M_j,Ed/M_j,Rd)^ψ with ψ = 2.7 for base plates. Method cited; text not "
    "reproduced. Checked against the text of EN 1993-1-8:2005 (BS EN copy with the corrigenda) on 2026-12-20.",
)

EN_1993_1 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, part 1-1: General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="3.2.6(1)",
    note="Modulus of elasticity E = 210000 N/mm². Checked against the text of EN 1993-1-1:2005.",
)

OWN = Source(
    title="CalcBasis note: symmetric base plate and the tensile area of an anchor bolt row",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Both sides of the base are taken as equal (one z_T, z_C, k_T and k_C), so the four rows of table 6.12 "
    "reduce to: tension with |e| > z_T or compression with |e| > z_C (one side in tension, the other in "
    "compression), and the two cases with both sides in tension or both in compression, where e_k = 0.",
)


def _formula(v, ctx):
    e_s, e_c = v["elastic_modulus"], v["concrete_modulus"]
    beff, leff_c = v["compression_width"], v["compression_length"]
    leff, tp, m = v["tension_length"], v["plate_thickness"], v["bolt_distance"]
    a_s, d = v["anchor_area"], v["anchor_diameter"]
    zt, zc = v["tension_lever_arm"], v["compression_lever_arm"]
    n, mom = v["axial_force"], abs(v["moment"])

    lb = 8.0 * d + v["grout_thickness"] + tp + v["washer_thickness"] + 0.5 * v["nut_height"]
    lb_star = 8.8 * m**3 * a_s / (leff * tp**3)
    prying = lb <= lb_star
    k13 = e_c * math.sqrt(beff * leff_c) / (1.275 * e_s)
    k15 = (0.85 if prying else 0.425) * leff * tp**3 / m**3
    k16 = (1.6 if prying else 2.0) * a_s / lb
    kt = 1.0 / (1.0 / k15 + 1.0 / k16)
    kc = k13

    mrd = v.get("moment_resistance")
    if mrd is None:
        mu = 1.0
    else:
        ratio = mom / mrd
        if ratio > 1.0:
            raise CalcError(
                "invalid_value",
                "The design moment exceeds the moment resistance of the column base.",
                hint="S_j by 6.3.4 applies only for M_j,Ed below M_j,Rd; check the resistance first.",
            )
        mu = 1.0 if ratio <= 2.0 / 3.0 else (1.5 * ratio) ** PSI_BASE_PLATE

    ek_mixed = (zc * kc - zt * kt) / (kt + kc)
    if n == 0.0:
        pattern, z, flex, ek, ecc, factor = 1, zt + zc, 1.0 / kt + 1.0 / kc, ek_mixed, math.inf, 1.0
    else:
        ecc = mom * 1000.0 / abs(n)  # mm
        if n > 0.0 and ecc <= zt:
            pattern, z, flex, ek, factor = 2, 2.0 * zt, 2.0 / kt, 0.0, 1.0
        elif n < 0.0 and ecc <= zc:
            pattern, z, flex, ek, factor = 3, 2.0 * zc, 2.0 / kc, 0.0, 1.0
        else:
            pattern, z, flex, ek = 1, zt + zc, 1.0 / kt + 1.0 / kc, ek_mixed
            factor = ecc / (ecc + ek) if n > 0.0 else ecc / (ecc - ek)

    s_ini = e_s * z**2 / flex * factor
    if pattern == 2:
        ctx.warn(
            "both_sides_tension",
            "Both anchor rows are in tension; the base plate resists little moment in this state.",
        )
    if mrd is None:
        ctx.warn(
            "initial_stiffness_only",
            "No moment resistance given, so μ = 1 and S_j is the initial stiffness S_j,ini.",
        )
    return {
        "anchor_length": lb,
        "prying_limit": lb_star,
        "prying": 1 if prying else 0,
        "concrete_coefficient": k13,
        "plate_coefficient": k15,
        "anchor_coefficient": k16,
        "tension_coefficient": kt,
        "pattern": pattern,
        "lever_arm": z,
        "eccentricity": ecc if math.isfinite(ecc) else 1.0e12,
        "eccentricity_shift": ek,
        "stiffness_ratio": mu,
        "initial_stiffness": s_ini / 1.0e6,
        "rotational_stiffness": s_ini / mu / 1.0e6,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rotational stiffness of an exposed column base plate (EN 1993-1-8 6.3.4)",
        version="1.1.0",
        summary=(
            "Rotational stiffness of an exposed steel column base under axial force and bending by the component "
            "method of EN 1993-1-8 6.3.4 and table 6.12. The stiffness coefficients of the concrete in compression "
            "(k13), the base plate in bending (k15) and the anchor bolts (k16) come from table 6.11, with the check "
            "for prying; the stiffness ratio μ reduces the initial stiffness when the moment exceeds two thirds of "
            "the resistance."
        ),
        keywords=(
            "EN 1993-1-8 6.3.4",
            "column base stiffness",
            "base plate rotational stiffness",
            "component method",
            "k13 k15 k16",
            "Sj,ini",
            "exposed column base",
            "欧标",
            "外露式柱脚",
            "柱脚转动刚度",
            "组件法",
            "底板刚度",
        ),
        inputs=(
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the steel.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="EN 1993-1-1 3.2.6(1).",
                **_POS,
            ),
            Param("concrete_modulus", "Modulus of elasticity E_c of the concrete.", unit="MPa", symbol="E_c", **_POS),
            Param(
                "compression_width",
                "Effective width b_eff of the T-stub flange in compression (6.2.5(3)).",
                unit="mm",
                symbol="b_eff",
                **_POS,
            ),
            Param(
                "compression_length",
                "Effective length l_eff of the T-stub flange in compression (6.2.5(3)).",
                unit="mm",
                symbol="l_eff,c",
                **_POS,
            ),
            Param(
                "tension_length",
                "Effective length l_eff of the T-stub flange of the base plate in tension (6.2.6.11).",
                unit="mm",
                symbol="l_eff",
                **_POS,
            ),
            Param("plate_thickness", "Thickness t_p of the base plate.", unit="mm", symbol="t_p", **_POS),
            Param(
                "bolt_distance",
                "Distance m from the anchor bolt to the weld or flange, figure 6.8.",
                unit="mm",
                symbol="m",
                **_POS,
            ),
            Param(
                "anchor_area",
                "Tensile stress area A_s of one anchor bolt (EN 1993-1-8 1.5); k16 of table 6.11 is the coefficient of "
                "the bolt row.",
                unit="mm**2",
                symbol="A_s",
                **_POS,
            ),
            Param(
                "anchor_diameter",
                "Nominal diameter d of the anchor bolts.",
                unit="mm",
                symbol="d",
                **_POS,
                metric_thread=True,
            ),
            Param(
                "grout_thickness",
                "Thickness of the grout layer.",
                unit="mm",
                symbol="t_g",
                hard_min=0.0,
                default=0.0,
                default_reason="No grout.",
            ),
            Param(
                "washer_thickness",
                "Thickness of the washer.",
                unit="mm",
                symbol="t_w",
                hard_min=0.0,
                default=0.0,
                default_reason="No washer.",
            ),
            Param("nut_height", "Height of the nut.", unit="mm", symbol="h_n", hard_min=0.0),
            Param(
                "tension_lever_arm",
                "Distance z_T from the column axis to the anchor bolt row on each side (6.2.8.1).",
                unit="mm",
                symbol="z_T",
                **_POS,
            ),
            Param(
                "compression_lever_arm",
                "Distance z_C from the column axis to the centre of the compression flange on each side (6.2.8.1).",
                unit="mm",
                symbol="z_C",
                **_POS,
            ),
            Param(
                "axial_force",
                "Design axial force N_Ed, tension positive.",
                unit="kN",
                symbol="N_Ed",
            ),
            Param("moment", "Design bending moment M_Ed (its sign does not matter here).", unit="kN*m", symbol="M_Ed"),
            Param(
                "moment_resistance",
                "Design moment resistance M_j,Rd of the base at the same N/M ratio, for μ. Leave out for S_j,ini.",
                unit="kN*m",
                symbol="M_j,Rd",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("anchor_length", "Anchor bolt elongation length L_b.", "mm", "L_b"),
            Output(
                "prying_limit", "L_b* = 8.8m³A_s/(l_eff·t_p³); prying forces may develop if L_b ≤ L_b*.", "mm", "L_b*"
            ),
            Output("prying", "1 if prying forces may develop, 0 if not.", "1"),
            Output("concrete_coefficient", "k13, concrete in compression including grout.", "mm", "k_13"),
            Output("plate_coefficient", "k15, base plate in bending under tension.", "mm", "k_15"),
            Output("anchor_coefficient", "k16, anchor bolts in tension.", "mm", "k_16"),
            Output("tension_coefficient", "k_T = 1/(1/k15 + 1/k16).", "mm", "k_T"),
            Output(
                "pattern",
                "1 = one side in tension and the other in compression, 2 = both in tension, 3 = both in compression.",
                "1",
            ),
            Output("lever_arm", "Lever arm z of table 6.12.", "mm", "z"),
            Output("eccentricity", "e = |M_Ed/N_Ed| (10¹² when N_Ed = 0).", "mm", "e"),
            Output("eccentricity_shift", "e_k of table 6.12.", "mm", "e_k"),
            Output("stiffness_ratio", "μ = S_j,ini/S_j.", "1", "μ"),
            Output("initial_stiffness", "Initial rotational stiffness S_j,ini (μ = 1).", "kN*m", "S_j,ini"),
            Output("rotational_stiffness", "Rotational stiffness S_j = S_j,ini/μ.", "kN*m", "S_j"),
        ),
        formulas=(
            "L_b = 8d + t_g + t_p + t_w + h_n/2; prying if L_b ≤ 8.8m³A_s/(l_eff·t_p³)",
            "k13 = E_c·√(b_eff·l_eff,c)/(1.275E); k15 = (0.85 or 0.425)·l_eff·t_p³/m³",
            "k16 = (1.6 or 2.0)·A_s/L_b; k_T = 1/(1/k15 + 1/k16); k_C = k13",
            "z = z_T + z_C; e_k = (z_C·k_C − z_T·k_T)/(k_T + k_C)",
            "S_j,ini = E·z²/(1/k_T + 1/k_C)·e/(e ± e_k)",
            "both tension: z = 2z_T, S_j,ini = E·z²·k_T/2",
            "both compression: z = 2z_C, S_j,ini = E·z²·k_C/2",
            "μ = 1 or (1.5M_Ed/M_j,Rd)^2.7; S_j = S_j,ini/μ",
        ),
        assumptions=(
            "The base is symmetric: the same anchor row, plate and compression zone on both sides.",
            "In e/(e ± e_k) the plus sign applies when N_Ed is tension and the minus sign when it is compression "
            "(table 6.12 with e = M_Ed/N_Ed signed).",
            "b_eff, l_eff of the T-stubs and m come from 6.2.5, 6.2.6 and figure 6.8; they are inputs here.",
        ),
        limitations=(
            "One anchor row on each side; for two or more rows, k13, k15 and k16 are needed for each row (table 6.10).",
            "S_j by 6.3.4 is valid only for M_j,Ed below M_j,Rd (6.3.1(5)).",
            "The resistance of the base is a separate check.",
        ),
        sources=(EN_1993, EN_1993_1, OWN),
        related=("mechanical/G-6501", "mechanical/G-6502"),
        formula=_formula,
    )
)
