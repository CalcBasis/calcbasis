"""mechanical/G-7403 — buckling curves of stainless steel members, EN 1993-1-4 5.4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7403"
GROUPS = ("austenitic_duplex", "ferritic")
# table 5.3 of amendment A2: (α, λ̄0) for austenitic and duplex, then for ferritic steel
COLUMN = {
    "cold_formed_angle_or_channel": ((0.76, 0.20), (0.76, 0.20)),
    "cold_formed_lipped_channel": ((0.49, 0.20), (0.49, 0.20)),
    "cold_formed_rectangular_hollow": ((0.49, 0.30), (0.49, 0.20)),
    "cold_formed_circular_hollow": ((0.49, 0.20), (0.49, 0.20)),
    "hot_finished_hollow": ((0.49, 0.20), (0.34, 0.20)),
    "rolled_or_welded_major": ((0.49, 0.20), (0.49, 0.20)),
    "rolled_or_welded_minor": ((0.76, 0.20), (0.76, 0.20)),
}
# 5.4.3.1: α_LT
BEAM = {"cold_formed_or_hollow": 0.34, "welded_open_or_other": 0.76}
MODES = ("compression", "lateral_torsional")
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_4 = Source(
    title="EN 1993-1-4, Eurocode 3: Design of steel structures — Part 1-4: Supplementary rules for stainless steels",
    publisher="CEN",
    license_status="method_cited",
    section="5.4.2.1, 5.4.3.1 and table 5.1, expressions (5.6) to (5.12) (2006 edition)",
    note="χ = 1/(φ + √(φ² − λ̄²)) ≤ 1, φ = 0.5(1 + α(λ̄ − λ̄0) + λ̄²), λ̄ = √(A·f_y/N_cr) or √(A_eff·f_y/N_cr) "
    "for class 4. Buckling may be ignored for λ̄ ≤ λ̄0 or N_Ed/N_cr ≤ λ̄0². "
    "Lateral-torsional: χ_LT = 1/(φ_LT + √(φ_LT² − λ̄_LT²)) ≤ 1, φ_LT = 0.5(1 + α_LT(λ̄_LT − 0.4) + λ̄_LT²), "
    "λ̄_LT = √(W_y·f_y/M_cr), α_LT = 0.34 for cold-formed and hollow sections, 0.76 for welded open sections "
    "and others without test data; ignored for λ̄_LT ≤ 0.4 or M_Ed/M_cr ≤ 0.16. Recommended γM1 = 1.1. "
    "The curves do not apply to hollow sections annealed after fabrication. Method cited; text not "
    "reproduced. Checked against a public copy of EN 1993-1-4:2006 (PDF pages 14, 20 and 21) on 2026-12-20.",
)
SCI_AD_460 = Source(
    title="SCI Advisory Desk note AD 460: Amendment A2 to EN 1993-1-4 (New Steel Construction, April 2021)",
    publisher="The Steel Construction Institute",
    license_status="method_cited",
    url="https://www.steelconstruction.info/images/1/1f/AD-460.pdf",
    section="Table 1, which is table 5.3 of EN 1993-1-4:2006+A2:2020",
    note="Imperfection factors and plateau slendernesses α/λ̄0 of the amendment of February 2021, which replaced the "
    "curves of 2006 because they were too optimistic for cold-formed hollow and open sections. Torsional and "
    "torsional-flexural buckling take the values of buckling about the minor axis. Read on 2026-12-27.",
)


def reduction(lam: float, alpha: float, lam0: float) -> tuple[float, float]:
    """(φ, χ) by (5.6) and (5.7), or (5.10) and (5.11) with λ̄0 = 0.4."""
    phi = 0.5 * (1.0 + alpha * (lam - lam0) + lam**2)
    return phi, min(1.0, 1.0 / (phi + math.sqrt(phi**2 - lam**2)))


def _formula(v, ctx):
    mode = v["mode"]
    g1, fy = v["gamma_m1"], v["yield_strength"]
    if mode == "compression":
        member = v["column_type"]
        if member not in COLUMN:
            raise CalcError("invalid_value", f"column_type must be one of {', '.join(COLUMN)}.", hint="")
        if v["area"] is None or v["critical_force"] is None:
            raise CalcError("missing_input", "Compression needs area and critical_force.",
                            hint="A_eff for class 4 sections; N_cr from the gross section.")  # fmt: skip
        curves = COLUMN[member]
        if v["steel_group"] is None and curves[0] != curves[1]:
            raise CalcError("missing_input", "This member has other curves for ferritic steel; enter steel_group.",
                            hint=f"One of {', '.join(GROUPS)}.")  # fmt: skip
        alpha, lam0 = curves[1 if v["steel_group"] == "ferritic" else 0]
        squash = v["area"] * fy / 1000.0
        lam = math.sqrt(squash / v["critical_force"])
        phi, chi = reduction(lam, alpha, lam0)
        out = {"compression_resistance": chi * squash / g1}
        limit = lam0
    elif mode == "lateral_torsional":
        member = v["beam_type"]
        if member not in BEAM:
            raise CalcError("invalid_value", f"beam_type must be one of {', '.join(BEAM)}.", hint="")
        if v["section_modulus"] is None or v["critical_moment"] is None:
            raise CalcError("missing_input", "Lateral-torsional buckling needs section_modulus and critical_moment.",
                            hint="W_y = W_pl, W_el or W_eff by the class of the section.")  # fmt: skip
        alpha, lam0 = BEAM[member], 0.4
        plastic = v["section_modulus"] * fy / 1e6
        lam = math.sqrt(plastic / v["critical_moment"])
        phi, chi = reduction(lam, alpha, lam0)
        out = {"moment_resistance": chi * plastic / g1}
        limit = 0.4
    else:
        raise CalcError("invalid_value", f"mode must be one of {', '.join(MODES)}.", hint="")
    if lam <= limit:
        ctx.warn("buckling_negligible", f"λ̄ = {lam:.3f} ≤ {limit:g}: buckling may be ignored (5.4.2.1(3), 5.4.3.1(2)).")
    out.update({"reduction_factor": chi, "slenderness": lam, "phi": phi, "imperfection_factor": alpha,
                "plateau_slenderness": lam0})  # fmt: skip
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buckling resistance of stainless steel members (EN 1993-1-4 with amendment A2)",
        version="2.0.0",
        summary=(
            "Flexural, torsional and torsional-flexural buckling resistance of a stainless steel compression "
            "member, or lateral-torsional buckling resistance of a stainless beam, with the buckling curves of "
            "EN 1993-1-4: α and λ̄0 from table 5.3 as replaced by amendment A2 of 2020, and α_LT = "
            "0.34 or 0.76 with plateau 0.4. Recommended γM1 = 1.1."
        ),
        keywords=(
            "EN 1993-1-4",
            "stainless steel",
            "buckling curve",
            "flexural buckling",
            "lateral-torsional buckling",
            "torsional-flexural buckling",
            "column",
            "table 5.3",
            "EN 1993-1-4 A2:2020",
            "ferritic",
            "duplex",
            "austenitic",
            "欧标",
            "不锈钢",
            "屈曲曲线",
            "稳定系数",
            "侧扭屈曲",
        ),
        inputs=(
            Param(
                "mode",
                "compression (flexural, torsional, torsional-flexural) or lateral_torsional.",
                kind="choice",
                choices=MODES,
            ),
            Param(
                "column_type",
                "Member type of table 5.3. Angles and channels without lips have their own curve. For torsional and "
                "torsional-flexural buckling of rolled or welded sections take rolled_or_welded_minor. Welded "
                "box sections count as rolled or welded.",
                kind="choice",
                choices=tuple(COLUMN),
                required=False,
            ),
            Param(
                "steel_group",
                "austenitic_duplex or ferritic. Needed for compression of cold-formed rectangular and of hot-finished "
                "hollow sections; the other curves are the same for both.",
                kind="choice",
                choices=GROUPS,
                required=False,
            ),
            Param(
                "beam_type",
                "cold_formed_or_hollow (α_LT = 0.34) or welded_open_or_other (0.76).",
                kind="choice",
                choices=tuple(BEAM),
                required=False,
            ),
            Param(
                "yield_strength",
                "0.2% proof strength f_y.",
                unit="MPa",
                symbol="f_y",
                soft_min=170.0,
                soft_max=650.0,
                range_reason="Table 2.1 of EN 1993-1-4 runs from about 180 to 480 MPa.",
                **_POS,
            ),
            Param(
                "area",
                "A, or A_eff for class 4 sections (compression).",
                unit="mm**2",
                symbol="A",
                required=False,
                **_POS,
            ),
            Param(
                "critical_force",
                "Elastic critical force N_cr of the mode, gross section (compression).",
                unit="kN",
                symbol="N_cr",
                required=False,
                **_POS,
            ),
            Param(
                "section_modulus",
                "W_y = W_pl, W_el or W_eff by the class (lateral-torsional).",
                unit="mm**3",
                symbol="W_y",
                required=False,
                **_POS,
            ),
            Param(
                "critical_moment",
                "Elastic critical moment M_cr (lateral-torsional).",
                unit="kN*m",
                symbol="M_cr",
                required=False,
                **_POS,
            ),
            Param(
                "gamma_m1",
                "Partial factor γM1.",
                symbol="γ_M1",
                default=1.1,
                default_reason="value recommended in EN 1993-1-4 table 5.1",
                hard_min=1.0,
                soft_max=1.3,
            ),
        ),  # fmt: skip
        outputs=(
            Output("compression_resistance", "N_b,Rd = χ·A·f_y/γM1.", "kN", "N_b,Rd"),
            Output("moment_resistance", "M_b,Rd = χ_LT·W_y·f_y/γM1.", "kN*m", "M_b,Rd"),
            Output("reduction_factor", "χ or χ_LT.", "1", "χ"),
            Output("slenderness", "λ̄ or λ̄_LT.", "1", "λ̄", intermediate=True),
            Output("phi", "φ or φ_LT.", "1", "φ", intermediate=True),
            Output("imperfection_factor", "α or α_LT.", "1", "α", intermediate=True),
            Output("plateau_slenderness", "λ̄0 (0.4 for lateral-torsional buckling).", "1", "λ̄_0", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "λ̄ = √(A·f_y/N_cr) (A_eff for class 4)   (5.8, 5.9)",
            "φ = 0.5(1 + α(λ̄ − λ̄0) + λ̄²); χ = 1/(φ + √(φ² − λ̄²)) ≤ 1   (5.6, 5.7)",
            "Table 5.3 (A2), α/λ̄0: cold-formed angles, channels 0.76/0.2; lipped 0.49/0.2",
            "Cold-formed RHS 0.49/0.3 (ferritic 0.49/0.2); CHS 0.49/0.2",
            "Hot-finished RHS and CHS 0.49/0.2 (ferritic 0.34/0.2)",
            "Rolled and welded: 0.49/0.2 (major axis), 0.76/0.2 (minor axis)",
            "Torsional, torsional-flexural: values of the minor axis",
            "φ_LT = 0.5(1 + α_LT(λ̄_LT − 0.4) + λ̄_LT²)   (5.11)",
            "λ̄_LT = √(W_y·f_y/M_cr)   (5.12)",
            "χ_LT = 1/(φ_LT + √(φ_LT² − λ̄_LT²)) ≤ 1   (5.10)",
            "α_LT = 0.34 (cold-formed, hollow), 0.76 (welded open and others)",
            "N_b,Rd = χ·A·f_y/γM1; M_b,Rd = χ_LT·W_y·f_y/γM1",
        ),
        assumptions=("N_cr and M_cr are computed by the user from the gross section.",),
        limitations=(
            "Not for hollow sections annealed after fabrication (5.4.2.1(2)).",
            "EN 1993-1-1 6.3.2.3 (rolled and equivalent welded sections) does not apply to stainless steel.",
            "The curves of the 2006 edition before amendment A2 are not offered. They gave higher resistances.",
            "A new edition, EN 1993-1-4:2025, has been published. It is not covered here.",
        ),
        sources=(EN_1993_1_4, SCI_AD_460),
        related=("mechanical/G-2204", "mechanical/G-7402", "mechanical/G-7404"),
        formula=_formula,
    )
)
