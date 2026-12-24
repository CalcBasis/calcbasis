"""mechanical/A-9105 — combined forces in aluminium sheeting (EN 1999-1-4)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, bad, choice, load, need, passes, positive
from ._sheet_shell import SHEET_NOTE, en1999_4

CALC_ID = "mechanical/A-9105"


def _formula(v, ctx):
    axial, moment, shear, force = v["axial_force"], v["moment"], v["shear_force"], v["support_force"]
    down, up = need(v, "moment_resistance_compression", "The check"), v["moment_resistance_tension"]
    pull = v["axial_kind"] == "tension"
    out, uses = {}, []
    n = axial / need(v, "axial_resistance", "An axial force") if axial else 0.0
    total = moment + (0.0 if pull else axial * v["centroid_shift"] / 1.0e3)
    out["total_moment"] = total
    small = min(down, up or down)
    if pull:
        first, second = up or down, down
    else:
        first, second = down, up or down
    out["axial_moment"] = n + total / first
    uses.append(out["axial_moment"])
    if second <= first * (1.0 + EPS):
        uses.append(total / second - n)
    if shear:
        ratio = shear / need(v, "shear_resistance", "A shear force")
        uses.append(ratio)
        if ratio > 0.5 * (1.0 + EPS):
            plastic, flange = (
                need(v, "plastic_moment", "A shear force above half the resistance"),
                need(v, "flange_moment", "A shear force above half the resistance"),
            )
            if flange > plastic * (1.0 + EPS):
                raise bad(
                    "The moment of the flanges is above that of the section.", "Check flange_moment and plastic_moment."
                )
            out["with_shear"] = n + total / small + (1.0 - flange / plastic) * (2.0 * ratio - 1.0) ** 2
            uses.append(out["with_shear"])
    if force:
        press = force / need(v, "support_resistance", "A support force")
        bend = total / down
        out["with_support_force"] = 0.94 * bend**2 + press**2
        uses += [press, bend, out["with_support_force"]]
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The sheeting")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Combined forces in aluminium sheeting (EN 1999-1-4)",
        version="1.0.0",
        summary=(
            "Checks moment together with axial force, shear or a support reaction in cold-formed aluminium "
            "sheeting by Eurocode 9 part 1-4."
        ),
        keywords=(
            "moment and support reaction aluminium sheeting",
            "combined bending web crippling aluminum sheet",
            "interaction EN 1999-1-4 6.1.8 6.1.11",
            "欧标 铝压型板 弯矩 支座反力 组合",
            "EN 1999-1-4 薄板 拉弯 压弯 弯剪",
        ),
        inputs=(
            load("moment", "Design moment.", "kN*m", "M_Ed"),
            positive(
                "moment_resistance_compression",
                "Moment resistance for the edge in compression (A-9102).",
                "kN*m",
                "M_c,Rd,com",
            ),
            positive(
                "moment_resistance_tension",
                "Moment resistance for the edge in tension, if it differs.",
                "kN*m",
                "M_c,Rd,ten",
                required=False,
            ),
            load("axial_force", "Design axial force.", "kN", "N_Ed", default=0.0, default_reason="No axial force."),
            choice(
                "axial_kind",
                "Direction of the axial force.",
                "compression",
                "tension",
                default="compression",
                default_reason="The more severe case.",
            ),
            positive("axial_resistance", "Resistance to this axial force (A-9102).", "kN", "N_Rd", required=False),
            Param(
                "centroid_shift",
                (
                    "Shift of the centroid from the full to the effective section under compression, if it adds to "
                    "the moment."
                ),
                unit="mm",
                symbol="e_N",
                hard_min=0.0,
                default=0.0,
                default_reason="No shift, as in a symmetric section.",
            ),
            load("shear_force", "Design shear force.", "kN", "V_Ed", default=0.0, default_reason="No shear."),
            positive("shear_resistance", "Shear resistance of the webs (A-9103).", "kN", "V_w,Rd", required=False),
            positive(
                "plastic_moment",
                "Plastic moment of the effective flanges with full webs.",
                "kN*m",
                "M_pl,Rd",
                required=False,
            ),
            positive(
                "flange_moment", "Plastic moment of the effective flanges alone.", "kN*m", "M_f,Rd", required=False
            ),
            load(
                "support_force",
                "Design support reaction or local load.",
                "kN",
                "F_Ed",
                default=0.0,
                default_reason="No local force.",
            ),
            positive(
                "support_resistance", "Resistance of the webs to this force (A-9104).", "kN", "R_w,Rd", required=False
            ),
        ),
        outputs=(
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("axial_moment", "Axial force with moment.", "1", "U_NM"),
            Output(
                "with_shear",
                "Moment and axial force with shear, if the shear is above half the resistance.",
                "1",
                "U_V",
            ),
            Output("with_support_force", "Moment with the support force.", "1", "U_F"),
            Output("total_moment", "Moment with the part from the shift.", "kN*m", "M_tot", intermediate=True),
        ),
        formulas=(
            "U_NM = N_Ed/N_Rd + M_tot/M_c,Rd, M_tot = M_Ed + N_Ed·e_N in compression",
            "weaker other edge: M_tot/M_c,Rd − N_Ed/N_Rd ≤ 1",
            "U_V = N_Ed/N_Rd + M_tot/M_c,Rd + (1 − M_f,Rd/M_pl,Rd)·(2·V_Ed/V_w,Rd − 1)²",
            "U_F = 0.94·(M_tot/M_c,Rd)² + (F_Ed/R_w,Rd)², with M_tot/M_c,Rd ≤ 1 and F_Ed/R_w,Rd ≤ 1",
        ),
        assumptions=("All forces and resistances refer to the same width of sheeting and to the same place.",),
        limitations=(
            SHEET_NOTE,
            "Buckling of the sheet over its length is not included.",
            "The moment may be taken at the edge of the support.",
        ),
        sources=(en1999_4("6.1.8 to 6.1.11", "Combined forces."),),
        related=(
            "mechanical/A-9102",
            "mechanical/A-9103",
            "mechanical/A-9104",
            "mechanical/A-9006",
        ),
        formula=_formula,
    )
)
