"""mechanical/A-5205 — combined loads on aluminium plate girders (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, bad, en1999, load, need, outside, passes, positive

CALC_ID = "mechanical/A-5205"


def _formula(v, ctx):
    moment, shear, force = v["moment"], v["shear"], v["axial_force"]
    plastic, flange = v["plastic_moment"], v["flange_moment"]
    if flange > plastic * (1.0 + EPS):
        raise bad(
            "The flanges alone cannot carry more than the whole section.", "Check flange_moment and plastic_moment."
        )
    out = {}
    if force > 0.0:
        ratio = force / need(v, "flange_squash", "An axial force")
        if ratio >= 1.0:
            raise outside(
                CALC_ID, "the axial force is not below the resistance of the two flanges.", "Use a stronger section."
            )
        plastic, flange = plastic * (1.0 - ratio**2), flange * (1.0 - ratio)
    uses = [moment / v["moment_resistance"]]
    if moment > flange:
        out["shear_bending"] = (moment + flange) / (2.0 * plastic) + shear / v["web_shear"] * (1.0 - flange / plastic)
        uses += [out["shear_bending"], shear / v["web_shear"]]
    else:
        uses.append(shear / (v["web_shear"] + v["flange_shear"]))
    if v["point_load"] > 0.0:
        patch = v["point_load"] / need(v, "point_resistance", "A point load")
        axial = force / need(v, "axial_resistance", "A point load with an axial force") if force > 0.0 else 0.0
        out["patch_bending"] = (patch + 0.8 * (moment / v["moment_resistance"] + axial)) / 1.4
        uses += [patch, out["patch_bending"]]
    use = max(uses)
    passes(ctx, use, "The girder")
    return {
        "utilization": use,
        "moment_ratio": uses[0],
        **out,
        "reduced_plastic_moment": plastic,
        "reduced_flange_moment": flange,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Combined shear, bending and point loads on aluminium plate girders (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Checks an aluminium plate girder by Eurocode 9 for shear together with bending and axial "
            "force, and for a point load on the flange together with bending."
        ),
        keywords=(
            "aluminium plate girder shear and bending interaction",
            "patch load with bending aluminum girder",
            "EN 1999 6.7.6 interaction plate girder",
            "铝合金 板梁 弯剪 共同作用",
            "欧标 铝板梁 集中力与弯矩 组合",
        ),
        inputs=(
            load("moment", "Design moment.", "kN*m", "M_Ed"),
            load("shear", "Design shear force.", "kN", "V_Ed"),
            load("axial_force", "Design axial force.", "kN", "N_Ed", default=0.0, default_reason="No axial force."),
            load(
                "point_load",
                "Design point load on the flange.",
                "kN",
                "F_Ed",
                default=0.0,
                default_reason="No point load.",
            ),
            positive("moment_resistance", "Moment resistance of the girder (A-5201).", "kN*m", "M_o,Rd"),
            positive(
                "flange_moment",
                (
                    "Design moment resistance of the flanges alone: smaller flange force times the distance between "
                    "the flange centres."
                ),
                "kN*m",
                "M_f,Rd",
            ),
            positive("plastic_moment", "Plastic design moment resistance of the section.", "kN*m", "M_pl,Rd"),
            positive("web_shear", "Shear resistance of the web (A-5203).", "kN", "V_w,Rd"),
            load(
                "flange_shear",
                "Part of the flanges in the shear resistance (A-5203).",
                "kN",
                "V_f,Rd",
                default=0.0,
                default_reason="Left out, on the safe side.",
            ),
            positive(
                "flange_squash",
                "With an axial force: area of both flanges times proof strength over γ_M1.",
                "kN",
                "N_f,Rd",
                required=False,
            ),
            positive(
                "point_resistance", "Resistance to the point load (A-3501 or A-5204).", "kN", "F_Rd", required=False
            ),
            positive("axial_resistance", "Resistance to the axial force.", "kN", "N_c,Rd", required=False),
        ),
        outputs=(
            Output("utilization", "Largest of the checks; at most 1.", "1", "U"),
            Output("moment_ratio", "Moment over moment resistance.", "1", "U_M"),
            Output("shear_bending", "Shear with bending.", "1", "U_MV"),
            Output("patch_bending", "Point load with bending.", "1", "U_F"),
            Output("reduced_plastic_moment", "Plastic moment with axial force.", "kN*m", "M_N"),
            Output("reduced_flange_moment", "Moment of the flanges with axial force.", "kN*m", "M_fN"),
        ),
        formulas=(
            "M_N = M_pl,Rd·(1 − (N_Ed/N_f,Rd)²), M_fN = M_f,Rd·(1 − N_Ed/N_f,Rd)",
            "M_Ed > M_fN: U_MV = (M_Ed + M_fN)/(2·M_N) + V_Ed/V_w,Rd·(1 − M_fN/M_N)",
            "M_Ed ≤ M_fN: V_Ed ≤ V_w,Rd + V_f,Rd",
            "U_F = (F_Ed/F_Rd + 0.8·(M_Ed/M_o,Rd + N_Ed/N_c,Rd))/1.4",
            "U = max(M_Ed/M_o,Rd; all others)",
        ),
        assumptions=("Resistances are design values.",),
        limitations=(
            EN_NOTE,
            (
                "If the axial force is so large that the whole web is in compression, the code asks for a check "
                "with M_f = 0; do that by hand."
            ),
            "Enter V_f,Rd worked out for this moment.",
        ),
        sources=(en1999("6.7.6", "Interaction."),),
        related=(
            "mechanical/A-5201",
            "mechanical/A-5203",
            "mechanical/A-5204",
        ),
        formula=_formula,
    )
)
