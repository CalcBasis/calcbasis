"""mechanical/G-7010 — buckling resistance of cold-formed members, EN 1993-1-3 6.2 with EN 1993-1-1 6.3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2202_en_flexural_buckling import IMPERFECTION
from .g2202_en_flexural_buckling import reduction_factor as flexural_reduction
from .g3104_en_ltb_general import reduction_factor as ltb_reduction

CALC_ID = "mechanical/G-7010"
MODES = ("flexural", "torsional", "lateral_torsional")
SECTIONS = ("closed_built_up", "i_built_up", "channel_or_z", "other")
AXES = ("y", "z")
BASES = ("basic", "average")
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_3 = Source(
    title="EN 1993-1-3, Eurocode 3: Design of steel structures — Part 1-3: Supplementary rules for cold-formed "
    "members and sheeting",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.2 to 6.2.4 and table 6.3 (2006 edition with AC:2009)",
    note="Buckling curves of table 6.3: closed built-up sections b with f_yb, c with f_ya (f_ya only when "
    "A_eff = A_g); I-shaped built-up sections a about y-y and b about z-z; channels and Z sections b about any "
    "axis; angles, lipped angles, T-shaped and other sections c. Torsional and torsional-flexural buckling use "
    "the curve for the z-z axis (6.2.3(4)). Lateral-torsional buckling by EN 1993-1-1 6.3.2.2 with curve b "
    "(6.2.4), not for sections whose effective principal axes turn markedly from the gross ones. Method cited; "
    "text not reproduced. Checked against a public copy of EN 1993-1-3:2006 (PDF pages 58 to 61) on 2026-12-20.",
)
EN_1993_1_1 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.3.1.1 to 6.3.1.3 and 6.3.2.2 (2005 edition)",
    note="N_b,Rd = χ·A_eff·f_y/γM1 with λ̄ = √(A_eff·f_y/N_cr), Φ = 0.5[1 + α(λ̄ − 0.2) + λ̄²] and "
    "χ = 1/(Φ + √(Φ² − λ̄²)) ≤ 1; M_b,Rd = χ_LT·W_eff·f_y/γM1 with λ̄_LT = √(W_eff·f_y/M_cr) and the same "
    "form with α_LT. α = 0.21 (a), 0.34 (b), 0.49 (c). Same reading as G-2202 and G-3104.",
)


def curve(section: str, axis: str, mode: str, basis: str) -> str:
    """Buckling curve letter by table 6.3 and 6.2.3(4)."""
    if mode == "lateral_torsional":
        return "b"
    if section == "closed_built_up":
        return "c" if basis == "average" else "b"
    if section == "i_built_up":
        return "a" if (mode == "flexural" and axis == "y") else "b"
    if section == "channel_or_z":
        return "b"
    return "c"


def _formula(v, ctx):
    mode, section, axis, basis = v["mode"], v["section"], v["axis"], v["yield_basis"]
    for name, value, allowed in (("mode", mode, MODES), ("section", section, SECTIONS), ("axis", axis, AXES),
                                 ("yield_basis", basis, BASES)):  # fmt: skip
        if value not in allowed:
            raise CalcError("invalid_value", f"{name} = {value!r} is not one of {', '.join(allowed)}.", hint="")
    fy, g1 = v["yield_strength"], v["gamma_m1"]
    letter = curve(section, axis, mode, basis)
    alpha = IMPERFECTION[letter]
    out = {"imperfection_factor": alpha}
    if mode == "lateral_torsional":
        if v["effective_modulus"] is None or v["critical_moment"] is None:
            raise CalcError(
                "missing_input",
                "Lateral-torsional buckling needs effective_modulus and critical_moment.",
                hint="M_cr comes from G-3301 or a buckling analysis.",
            )
        resistance = v["effective_modulus"] * fy / 1e6
        lam = math.sqrt(resistance / v["critical_moment"])
        phi, chi = ltb_reduction(lam, alpha)
        out.update({"slenderness": lam, "phi": phi, "reduction_factor": chi,
                    "moment_resistance": chi * resistance / g1})  # fmt: skip
    else:
        if v["effective_area"] is None or v["critical_force"] is None:
            raise CalcError(
                "missing_input",
                "Flexural and torsional buckling need effective_area and critical_force.",
                hint="N_cr,T and N_cr,TF come from G-2204; the Euler load from G-2202.",
            )
        if basis == "average" and section != "closed_built_up":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: table 6.3 gives a curve for f_ya only for closed "
                "built-up sections. No result is returned.",
                hint="Use yield_basis = basic with f_yb.",
            )
        if basis == "average" and v["fully_effective"] != "yes":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: f_ya may be used only when A_eff = A_g. "
                "No result is returned.",
                hint="Use yield_basis = basic with f_yb, or confirm the section is fully effective.",
            )
        squash = v["effective_area"] * fy / 1000.0
        lam = math.sqrt(squash / v["critical_force"])
        phi, chi = flexural_reduction(lam, alpha)
        out.update({"slenderness": lam, "phi": phi, "reduction_factor": chi,
                    "compression_resistance": chi * squash / g1})  # fmt: skip
        if mode == "torsional" and section == "i_built_up":
            ctx.warn("check_flexural_too", "Also check flexural buckling about both axes.")
    if section == "other" and mode != "lateral_torsional":
        ctx.warn("curve_c_assumed", "Curve c is taken for sections not listed in table 6.3.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buckling resistance of cold-formed members (EN 1993-1-3 6.2)",
        version="1.0.0",
        summary=(
            "Flexural, torsional or torsional-flexural buckling resistance N_b,Rd of a cold-formed compression "
            "member, and the lateral-torsional buckling resistance M_b,Rd of a cold-formed beam, by EN 1993-1-3 "
            "6.2: the buckling curve is chosen from table 6.3 (curve b for lateral-torsional buckling) and χ "
            "follows EN 1993-1-1 6.3 from the effective area or modulus and the elastic critical force or moment."
        ),
        keywords=(
            "EN 1993-1-3",
            "cold-formed",
            "buckling resistance",
            "flexural buckling",
            "torsional-flexural buckling",
            "lateral-torsional buckling",
            "buckling curve",
            "table 6.3",
            "Nb,Rd",
            "Mb,Rd",
            "Eurocode 3",
            "欧标",
            "冷弯型钢",
            "冷弯薄壁",
            "屈曲承载力",
            "弯扭屈曲",
            "侧扭屈曲",
            "屈曲曲线",
        ),
        inputs=(
            Param(
                "mode",
                "flexural; torsional (torsional or torsional-flexural, curve for z-z); lateral_torsional.",
                kind="choice",
                choices=MODES,
            ),
            Param(
                "section",
                "closed_built_up (two channels forming a box); i_built_up (back-to-back channels); "
                "channel_or_z (single C or Z, lipped or not); other (angles, lipped angles, T and others).",
                kind="choice",
                choices=SECTIONS,
            ),
            Param(
                "axis",
                "Buckling axis for flexural buckling of an I-shaped built-up section.",
                kind="choice",
                choices=AXES,
                default="z",
                default_reason="the weaker axis",
            ),
            Param(
                "yield_basis",
                "basic: f_yb is used; average: f_ya is used (closed built-up sections with A_eff = A_g only).",
                kind="choice",
                choices=BASES,
                default="basic",
                default_reason="f_yb is the usual basis",
            ),
            Param(
                "fully_effective",
                "yes when A_eff = A_g; needed to use f_ya.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="cold-formed sections are seldom fully effective",
            ),
            Param(
                "yield_strength",
                "Yield strength used, f_yb or f_ya.",
                unit="MPa",
                symbol="f_y",
                soft_min=200.0,
                soft_max=550.0,
                range_reason="Steels for cold-formed members in EN 1993-1-3 table 3.1.",
                **_POS,
            ),
            Param(
                "effective_area",
                "Effective area A_eff at uniform stress f_yb (compression).",
                unit="mm**2",
                symbol="A_eff",
                required=False,
                **_POS,
            ),
            Param(
                "critical_force",
                "Elastic critical force N_cr for the mode (compression).",
                unit="kN",
                symbol="N_cr",
                required=False,
                **_POS,
            ),
            Param(
                "effective_modulus",
                "Effective section modulus W_eff for bending about y-y (lateral-torsional).",
                unit="mm**3",
                symbol="W_eff",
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
                default=1.0,
                default_reason="value recommended in EN 1993-1-3 2(3)",
                hard_min=1.0,
                soft_max=1.25,
            ),
        ),  # fmt: skip
        outputs=(
            Output("compression_resistance", "N_b,Rd.", "kN", "N_b,Rd"),
            Output("moment_resistance", "M_b,Rd.", "kN*m", "M_b,Rd"),
            Output("reduction_factor", "χ or χ_LT.", "1", "χ"),
            Output("slenderness", "λ̄ or λ̄_LT.", "1", "λ̄", intermediate=True),
            Output("phi", "Φ or Φ_LT.", "1", "Φ", intermediate=True),
            Output("imperfection_factor", "α of the curve from table 6.3.", "1", "α", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "Table 6.3: closed built-up b (f_yb) or c (f_ya); I built-up a (y-y), b (z-z)",
            "Table 6.3: C and Z b; angles, T and other c; torsional modes: curve for z-z",
            "Lateral-torsional buckling: curve b (6.2.4)",
            "α = 0.21 (a), 0.34 (b), 0.49 (c)",
            "λ̄ = √(A_eff·f_y/N_cr); Φ = 0.5[1 + α(λ̄ − 0.2) + λ̄²]",
            "χ = 1/(Φ + √(Φ² − λ̄²)) ≤ 1; N_b,Rd = χ·A_eff·f_y/γM1",
            "λ̄_LT = √(W_eff·f_y/M_cr); Φ_LT = 0.5[1 + α_LT(λ̄_LT − 0.2) + λ̄_LT²]",
            "χ_LT = 1/(Φ_LT + √(Φ_LT² − λ̄_LT²)) ≤ 1; M_b,Rd = χ_LT·W_eff·f_y/γM1",
        ),
        assumptions=(
            "N_cr and M_cr are worked out by the user, for N_cr,T and N_cr,TF with expressions (6.33) and (6.35) "
            "(G-2204) and torsional buckling length l_T = 1.0 or 0.7 L_T by 6.2.3(9).",
        ),
        limitations=(
            "Distortional buckling is assumed to be in A_eff and W_eff (section 5.5).",
            "Lateral-torsional buckling is not for sections whose effective principal axes turn markedly (6.2.4(2)).",
        ),
        sources=(EN_1993_1_3, EN_1993_1_1),
        related=(
            "mechanical/G-2202",
            "mechanical/G-2204",
            "mechanical/G-3104",
            "mechanical/G-3301",
            "mechanical/G-7011",
        ),
        formula=_formula,
    )
)
