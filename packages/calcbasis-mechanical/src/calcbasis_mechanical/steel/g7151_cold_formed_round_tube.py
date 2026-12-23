"""mechanical/G-7151 — cold-formed round tube in compression and bending, AISI S100-16 E2.1, E3.1.1.1 and F2.3."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, available, basis_param, s100

CALC_ID = "mechanical/G-7151"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    d, t, fy = v["diameter"], v["thickness"], v["yield_strength"]
    if 2.0 * t >= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall is thicker than the radius. No result is returned.",
            hint="Check the diameter and the thickness.",
        )
    ratio = d / t * fy / E_STEEL
    if ratio > 0.441 * (1 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: D/t = {d / t:.1f} is above 0.441·E/F_y = {0.441 * E_STEEL / fy:.1f}. No result is returned.",
            hint="Use a thicker wall, or a shell buckling method.",
        )
    inner = d - 2.0 * t
    area = pi / 4.0 * (d**2 - inner**2)
    inertia = pi / 64.0 * (d**4 - inner**4)
    modulus = 2.0 * inertia / d
    slenderness = v["effective_length"] * 1e3 / sqrt(inertia / area)
    elastic = pi**2 * E_STEEL / slenderness**2
    lam = sqrt(fy / elastic)
    column = 0.658 ** (lam**2) * fy if lam <= 1.5 else 0.877 / lam**2 * fy
    base = min(0.037 / ratio + 0.667, 1.0) * area
    blend = min(fy / (2.0 * elastic), 1.0)
    effective = base + blend * (area - base)
    pn = effective * column / 1e3
    if ratio <= 0.0714:
        bend = 1.25 * fy
    elif ratio <= 0.318:
        bend = (0.970 + 0.020 / ratio) * fy
    else:
        bend = 0.328 / ratio * fy
    mn = modulus * bend / 1e6
    basis = v["design_basis"]
    pa, ma = available(pn, basis, (0.85, 1.80, 0.80)), available(mn, basis, (0.95, 1.67, 0.90))
    out = {
        "axial_strength": pa,
        "bending_strength": ma,
        "axial_nominal": pn,
        "bending_nominal": mn,
        "wall_parameter": ratio,
        "area": area,
        "section_modulus": modulus / 1e3,
        "slenderness": slenderness,
        "elastic_stress": elastic,
        "column_stress": column,
        "effective_area": effective,
        "bending_stress": bend,
    }
    force, moment = v["axial_force"], v["moment"]
    if force is not None or moment is not None:
        out["utilisation"] = (force or 0.0) / pa + (moment or 0.0) / ma
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The sum of the axial and the bending part is above 1.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel round tube in compression and bending (AISI S100)",
        version="1.0.0",
        summary=(
            "Axial and bending strength of a closed cylindrical cold-formed tube from its diameter, wall, yield stress and "
            "effective length, with local buckling of the wall, and the linear interaction of both."
        ),
        keywords=(
            "cold-formed round tube strength",
            "closed cylindrical tubular member AISI S100",
            "round HSS thin wall local buckling D/t",
            "CHS column bending cold-formed",
            "冷弯 圆管 轴压 受弯 承载力",
            "薄壁圆管 径厚比 局部屈曲 AISI S100",
            "美标 冷成型 圆钢管 稳定",
        ),
        inputs=(
            basis_param(),
            Param("diameter", "Outside diameter.", unit="mm", symbol="D", **_POS),
            Param("thickness", "Design wall thickness.", unit="mm", symbol="t", **_POS),
            Param("yield_strength", "Yield stress.", unit="MPa", symbol="F_y", **_POS),
            Param("effective_length", "Effective length for buckling, K·L.", unit="m", symbol="KL", **_POS),
            Param(
                "axial_force", "Compression, for the utilisation.", unit="kN", symbol="P", required=False, hard_min=0.0
            ),
            Param(
                "moment",
                "Greatest moment with second-order effects, for the utilisation.",
                unit="kN*m",
                symbol="M",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("axial_strength", "Available axial strength.", "kN", "P_a"),
            Output("bending_strength", "Available bending strength.", "kN*m", "M_a"),
            Output("utilisation", "Sum of axial and bending part.", "1", "η"),
            Output("axial_nominal", "Nominal axial strength.", "kN", "P_n"),
            Output("bending_nominal", "Nominal bending strength.", "kN*m", "M_n"),
            Output("wall_parameter", "Slenderness of the wall.", "1", "κ", intermediate=True),
            Output("area", "Area of the full section.", "mm^2", "A", intermediate=True),
            Output("section_modulus", "Elastic section modulus.", "cm^3", "S_f", intermediate=True),
            Output("slenderness", "Slenderness of the member.", "1", "KL/r", intermediate=True),
            Output("elastic_stress", "Elastic buckling stress.", "MPa", "F_cre", intermediate=True),
            Output("column_stress", "Global column stress.", "MPa", "F_n", intermediate=True),
            Output("effective_area", "Effective area.", "mm^2", "A_e", intermediate=True),
            Output("bending_stress", "Bending stress at the nominal strength.", "MPa", "F_nb", intermediate=True),
        ),
        formulas=(
            "κ = (D/t)·F_y/E ≤ 0.441, E = 203000 MPa",
            "F_cre = π²·E/(KL/r)², λ_c = √(F_y/F_cre)",
            "F_n = 0.658^(λ_c²)·F_y (λ_c ≤ 1.5), 0.877·F_y/λ_c² above",
            "A_o = (0.037/κ + 0.667)·A ≤ A, R = F_y/(2·F_cre) ≤ 1",
            "A_e = A_o + R·(A − A_o), P_n = A_e·F_n",
            "M_n = S_f·F_nb, F_nb = 1.25·F_y (κ ≤ 0.0714)",
            "F_nb = (0.970 + 0.020/κ)·F_y (κ ≤ 0.318), 0.328·F_y/κ above",
            "P_a: φ = 0.85 (LRFD), 0.80 (LSD), Ω = 1.80 (ASD)",
            "M_a: φ = 0.95 (LRFD), 0.90 (LSD), Ω = 1.67 (ASD)",
            "η = P/P_a + M/M_a",
        ),
        assumptions=(
            "The tube is round, of constant wall, without holes or dents.",
            "The moment is the greatest one of a second-order analysis, or amplified.",
        ),
        limitations=(
            "Wall slenderness up to κ = 0.441. Shear, torsion and joints need their own checks.",
            "Residual stresses and initial imperfections are those of tubes made by cold forming and welding.",
        ),
        sources=(s100("E2, E2.1, E3.1.1.1, F2.3, H1.2"),),
        related=("mechanical/G-7118", "mechanical/G-7119", "mechanical/G-7128"),
        formula=_formula,
    )
)
