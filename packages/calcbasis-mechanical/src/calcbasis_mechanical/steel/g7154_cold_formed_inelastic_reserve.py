"""mechanical/G-7154 — bending strength with inelastic reserve by the Direct Strength Method, AISI S100-16."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import available, basis_param, s100

CALC_ID = "mechanical/G-7154"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _no_reserve(text: str) -> CalcError:
    return CalcError(
        "out_of_scope",
        f"{CALC_ID}: {text}, so there is no strength above first yield. No result is returned.",
        hint="Use mechanical/G-7106 for the strength without inelastic reserve.",
    )


def _formula(v, ctx):
    fy = v["yield_strength"]
    first = v["section_modulus"] * fy / 1e3
    plastic = v["plastic_modulus"] * fy / 1e3
    if plastic < first:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plastic modulus is below the elastic one. No result is returned.",
            hint="Check the two section moduli.",
        )
    gain = plastic - first
    out = {"yield_moment": first, "plastic_moment": plastic}
    lateral = v["lateral_buckling_moment"]
    if lateral is None:
        overall = plastic
        ctx.warn("braced", "No lateral-torsional buckling moment is given: the beam counts as fully braced.")
    else:
        if lateral <= 2.78 * first:
            raise _no_reserve(f"M_cre = {lateral:.3g} kN·m is not above 2.78·M_y = {2.78 * first:.3g} kN·m")
        overall = min(plastic - gain * (sqrt(first / lateral) - 0.23) / 0.37, plastic)
    slender = sqrt(first / v["local_buckling_moment"])
    if slender > 0.776:
        raise _no_reserve(f"the local slenderness λ_l = {slender:.3f} is above 0.776")
    strain = min(sqrt(0.776 / slender), 3.0)
    local = first + (1.0 - 1.0 / strain**2) * gain
    out |= {
        "overall_moment": overall,
        "local_slenderness": slender,
        "local_strain_ratio": strain,
        "local_moment": local,
    }
    nominal = min(overall, local)
    if v["distortional_buckling_moment"] is not None:
        slender_d = sqrt(first / v["distortional_buckling_moment"])
        if slender_d > 0.673:
            raise _no_reserve(f"the distortional slenderness λ_d = {slender_d:.3f} is above 0.673")
        strain_d = min(sqrt(0.673 / slender_d), 3.0)
        distortional = first + (1.0 - 1.0 / strain_d**2) * gain
        out |= {
            "distortional_slenderness": slender_d,
            "distortional_strain_ratio": strain_d,
            "distortional_moment": distortional,
        }
        nominal = min(nominal, distortional)
    else:
        ctx.warn(
            "no_distortional", "No distortional buckling moment is given: right only without edge-stiffened flanges."
        )
    strength = available(nominal, v["design_basis"], (0.90, 1.67, 0.90))
    out |= {"nominal_strength": nominal, "bending_strength": strength, "reserve": nominal / first}
    if v["moment"] is not None:
        out["utilisation"] = v["moment"] / strength
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The moment is above the available strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel beam: bending strength above first yield, inelastic reserve (AISI S100 DSM)",
        version="1.0.0",
        summary=(
            "Bending strength of a stocky cold-formed beam between the yield moment and the plastic moment, from its elastic "
            "local, distortional and lateral-torsional buckling moments, by the Direct Strength Method."
        ),
        keywords=(
            "inelastic reserve strength cold-formed steel beam",
            "Direct Strength Method inelastic bending",
            "plastic moment light gauge steel section",
            "strength above yield moment AISI S100 F2.4.2 F3.2.3",
            "冷弯型钢 受弯 非弹性储备 直接强度法",
            "冷弯型钢 塑性弯矩 屈服后 承载力 AISI S100",
            "薄壁梁 塑性储备 抗弯 美标",
        ),
        inputs=(
            basis_param(),
            Param(
                "section_modulus", "Elastic modulus at the fibre that yields first.", unit="cm^3", symbol="S_f", **_POS
            ),
            Param("plastic_modulus", "Plastic section modulus.", unit="cm^3", symbol="Z_f", **_POS),
            Param("yield_strength", "Yield stress.", unit="MPa", symbol="F_y", **_POS),
            Param("local_buckling_moment", "Elastic local buckling moment.", unit="kN*m", symbol="M_crl", **_POS),
            Param(
                "distortional_buckling_moment",
                "Elastic distortional buckling moment, for flanges with edge stiffeners.",
                unit="kN*m",
                symbol="M_crd",
                required=False,
                **_POS,
            ),
            Param(
                "lateral_buckling_moment",
                "Elastic lateral-torsional buckling moment. Left out: fully braced.",
                unit="kN*m",
                symbol="M_cre",
                required=False,
                **_POS,
            ),
            Param("moment", "Moment, for the utilisation.", unit="kN*m", symbol="M", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("bending_strength", "Available bending strength.", "kN*m", "M_a"),
            Output("nominal_strength", "Nominal bending strength.", "kN*m", "M_n"),
            Output("reserve", "Nominal strength over yield moment.", "1", "M_n/M_y"),
            Output("utilisation", "Moment over strength.", "1", "η"),
            Output("yield_moment", "Moment at first yield.", "kN*m", "M_y", intermediate=True),
            Output("plastic_moment", "Plastic moment.", "kN*m", "M_p", intermediate=True),
            Output("overall_moment", "Strength for lateral-torsional buckling.", "kN*m", "M_ne", intermediate=True),
            Output("local_slenderness", "Local slenderness.", "1", "λ_l", intermediate=True),
            Output("local_strain_ratio", "Strain over yield strain, local.", "1", "C_yl", intermediate=True),
            Output("local_moment", "Strength for local buckling.", "kN*m", "M_nl", intermediate=True),
            Output("distortional_slenderness", "Distortional slenderness.", "1", "λ_d", intermediate=True),
            Output(
                "distortional_strain_ratio", "Strain over yield strain, distortional.", "1", "C_yd", intermediate=True
            ),
            Output("distortional_moment", "Strength for distortional buckling.", "kN*m", "M_nd", intermediate=True),
        ),
        formulas=(
            "M_y = S_f·F_y, M_p = Z_f·F_y",
            "M_ne = M_p − (M_p − M_y)·(√(M_y/M_cre) − 0.23)/0.37 ≤ M_p, M_cre > 2.78·M_y",
            "M_nl = M_y + (1 − 1/C_yl²)·(M_p − M_y), C_yl = √(0.776/λ_l) ≤ 3",
            "M_nd = M_y + (1 − 1/C_yd²)·(M_p − M_y), C_yd = √(0.673/λ_d) ≤ 3",
            "λ_l = √(M_y/M_crl) ≤ 0.776, λ_d = √(M_y/M_crd) ≤ 0.673",
            "M_n = min(M_ne, M_nl, M_nd), M_a = 0.90·M_n (LRFD, LSD), M_n/1.67 (ASD)",
        ),
        assumptions=(
            "Where the tension side yields first, the moment at which the compression side yields is taken as M_y. That is safe.",
            "The buckling moments are elastic ones of the full section, for example from a finite strip analysis.",
        ),
        limitations=(
            "Members without holes. Shear and web crippling with bending need their own checks.",
            "The higher yield stress from cold work is not to be used together with the reserve without a separate check.",
        ),
        sources=(s100("F2.4.2, F3, F3.2.3, F4.3"),),
        related=("mechanical/G-7106", "mechanical/G-7119", "mechanical/G-7124"),
        formula=_formula,
    )
)
