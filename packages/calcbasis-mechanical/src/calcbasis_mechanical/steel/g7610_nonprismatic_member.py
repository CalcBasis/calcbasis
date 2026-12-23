"""mechanical/G-7610 — tapered and stepped members with a known elastic buckling load factor, FHWA handbook volume 4."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aashto_girder import onset_stress
from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7610"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    gamma_a, gamma_b = v["axial_load_factor"], v["bending_load_factor"]
    rows = v["sections"]
    axial = [row["compression"] * 1000.0 / (row["form_factor"] * row["yield_strength"] * row["area"]) for row in rows]
    bending = [row["moment"] * 1000.0 / row["section_modulus"] / row["yield_strength"] for row in rows]
    out = {"utilisation": 0.0}
    ratio_a = ratio_b = 0.0
    if max(axial) > 0.0:
        if gamma_a is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: members with compression need axial_load_factor. No result is returned.",
                hint="Take it from an eigenvalue analysis: elastic buckling load over the factored load.",
            )
        rho = max(axial)
        scaled = rho * gamma_a
        ratio_a = rho * 0.658 ** (-1.0 / scaled) if scaled >= 0.44 else 1.0 / (0.877 * gamma_a)
        ratio_a /= v["compression_factor"]
        out |= {"axial_ratio": ratio_a, "axial_yield_ratio": rho, "axial_buckling_ratio": scaled}
    if max(bending) > 0.0:
        if gamma_b is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: members with bending need bending_load_factor. No result is returned.",
                hint="Take it from an analysis: elastic lateral torsional buckling moment over the factored moment.",
            )
        rho = max(bending)
        row = rows[bending.index(rho)]
        fy, rb = row["yield_strength"], v["load_shedding_factor"]
        rh = v["hybrid_factor"]
        scaled = rho * gamma_b
        onset = onset_stress(fy, v["web_yield_strength"] or fy) / fy
        top = rb * rh
        if scaled >= pi**2:
            strength = top
        elif scaled > onset:
            part = (pi / sqrt(scaled) - 1.0) / (pi / sqrt(onset) - 1.0)
            strength = min((1.0 - (1.0 - onset / rh) * part) * top, top)
        else:
            strength = rb * scaled
        ratio_b = rho / (v["bending_factor"] * strength)
        out |= {
            "bending_ratio": ratio_b,
            "bending_yield_ratio": rho,
            "bending_buckling_ratio": scaled,
            "bending_strength_ratio": strength,
        }
    if ratio_a == 0.0 and ratio_b == 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: all forces are zero. No result is returned.",
            hint="Enter the factored compression or moment at the sections.",
        )
    out["utilisation"] = ratio_a / 2.0 + ratio_b if ratio_a < 0.2 else ratio_a + 8.0 / 9.0 * ratio_b
    if ratio_b == 0.0:
        out["utilisation"] = ratio_a
    if out["utilisation"] > 1.0:
        ctx.warn("overstressed", "The member is above its design resistance.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tapered or stepped steel member by the buckling load factor method",
        version="1.0.0",
        summary="Check of a nonprismatic steel member in compression, bending or both, from its forces at several sections and the elastic buckling load factors of an eigenvalue analysis.",
        keywords=(
            "tapered column buckling load ratio method",
            "nonprismatic member eigenvalue analysis check",
            "web-tapered beam lateral torsional buckling",
            "stepped column varying axial force",
            "变截面 柱 稳定 屈曲荷载系数",
            "楔形构件 特征值屈曲 验算",
            "变截面梁 弹性屈曲 等效",
        ),
        inputs=(
            Param(
                "sections",
                "Sections along the unbraced length, with the factored forces.",
                kind="table",
                symbol="i",
                fields=(
                    Param("compression", "Factored compression.", unit="kN", symbol="P_u", hard_min=0.0),
                    Param("area", "Area.", unit="mm^2", symbol="A_g", **_POS),
                    Param(
                        "form_factor",
                        "Form factor for slender plates. 1 without slender plates.",
                        unit="1",
                        symbol="Q",
                        hard_max=1.0,
                        **_POS,
                    ),
                    Param("moment", "Factored moment, as a positive value.", unit="kN*m", symbol="M_u", hard_min=0.0),
                    Param(
                        "section_modulus",
                        "Section modulus for the compression flange.",
                        unit="cm^3",
                        symbol="S_xc",
                        **_POS,
                    ),
                    Param("yield_strength", "Yield strength.", unit="MPa", symbol="F_y", **_POS),
                ),
                min_rows=1,
                max_rows=30,
            ),
            Param(
                "axial_load_factor",
                "Elastic buckling load over the factored load, for compression.",
                unit="1",
                symbol="γ_e",
                required=False,
                **_POS,
            ),
            Param(
                "bending_load_factor",
                "Elastic lateral torsional buckling moment over the factored moment.",
                unit="1",
                symbol="γ_eLTB",
                required=False,
                **_POS,
            ),
            Param(
                "web_yield_strength",
                "Yield strength of the web. Without it, that of the section.",
                unit="MPa",
                symbol="F_yw",
                required=False,
                **_POS,
            ),
            Param(
                "load_shedding_factor",
                "Smallest web load-shedding factor along the member.",
                unit="1",
                symbol="R_b",
                default=1.0,
                default_reason="The web is not slender.",
                hard_max=1.0,
                **_POS,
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
                "compression_factor",
                "Resistance factor for compression.",
                unit="1",
                symbol="φ_c",
                default=0.9,
                default_reason="Value in the handbook.",
                hard_max=1.0,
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
            Output("utilisation", "Ratio of the member check.", "1", "U"),
            Output("axial_ratio", "Compression over the design resistance.", "1", "U_P"),
            Output("bending_ratio", "Moment over the design resistance.", "1", "U_M"),
            Output(
                "axial_yield_ratio", "Largest compression over the stub column strength.", "1", "ρ_o", intermediate=True
            ),
            Output(
                "axial_buckling_ratio",
                "Elastic buckling load over the stub column strength.",
                "1",
                "κ_a",
                intermediate=True,
            ),
            Output(
                "bending_yield_ratio", "Largest flange stress over the yield strength.", "1", "ρ_b", intermediate=True
            ),
            Output(
                "bending_buckling_ratio",
                "Elastic buckling stress over the yield strength.",
                "1",
                "κ_b",
                intermediate=True,
            ),
            Output(
                "bending_strength_ratio", "Nominal flange stress over the yield strength.", "1", "ν", intermediate=True
            ),
        ),
        formulas=(
            "ρ_o = max[P_u/(Q·F_y·A_g)], ρ_b = max[M_u/(S_xc·F_y)]",
            "κ_a = ρ_o·γ_e, κ_b = ρ_b·γ_eLTB",
            "κ_a ≥ 0.44: U_P = ρ_o·0.658^(−1/κ_a)/φ_c",
            "κ_a < 0.44: U_P = 1/(0.877·γ_e·φ_c)",
            "κ_b ≥ π²: ν = R_b·R_h",
            "κ_r < κ_b < π²: ν = {1 − (1 − κ_r/R_h)·(π/√κ_b − 1)/(π/√κ_r − 1)}·R_b·R_h",
            "κ_b ≤ κ_r: ν = R_b·κ_b, κ_r = min(0.7, F_yw/F_y) ≥ 0.5",
            "U_M = ρ_b/(φ_f·ν)",
            "U_P < 0.2: U = U_P/2 + U_M, otherwise U = U_P + 8/9·U_M",
        ),
        assumptions=(
            "The buckling load factors are for the same factored loads as the table, with the real shape of the member and of the load.",
            "Moments include second-order effects.",
            "The bending rule is the one for slender webs. It is on the safe side for compact webs.",
        ),
        limitations=(
            "Local buckling of the compression flange and yielding of the tension flange must be checked at each section, such as with mechanical/G-7184.",
            "The result is only as good as the eigenvalue analysis.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("behavior", "5.2.6, 5.3.6 and 5.6.2 (equations 5.2.6-1 to 5.2.6-4 and 5.3.6-1 to 5.3.6-10)"),),
        related=(
            "mechanical/G-7193",
            "mechanical/G-7199",
            "mechanical/G-7184",
        ),
        formula=_formula,
    )
)
