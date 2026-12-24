"""mechanical/A-9106 — sheeting as a shear diaphragm (EN 1999-1-4)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, GAMMA_1, PROOF, load, need, outside, passes, positive
from ._sheet_shell import SHEET_NOTE, en1999_4

CALC_ID = "mechanical/A-9106"


def _formula(v, ctx):
    share = v["opening_share"]
    if share > 0.15 * (1.0 + EPS):
        raise outside(
            CALC_ID, "the openings take more than 15 % of the area.", "Split the area into smaller full diaphragms."
        )
    if share > 0.03 * (1.0 + EPS):
        ctx.warn("openings", "Openings above 3 % of the area need a detailed calculation.")
    if v["seam_spacing"] > 500.0 * (1.0 + EPS):
        raise outside(CALC_ID, "the seam fasteners are more than 500 mm apart.", "Place them closer.")
    span, depth = v["span"], v["depth"]
    force = (
        v["load"] * span / 2.0 if v["load"] is not None else need(v, "shear_force", "Without a line load the diaphragm")
    )
    flow = force / depth
    out = {"shear_force": force, "shear_flow": flow}
    if v["load"] is not None:
        out["edge_force"] = v["load"] * span**2 / 8.0 / depth
    stress = flow / v["thickness"]
    allowed = 0.25 * v["proof_strength"] / v["gamma_m1"]
    seam = v["seam_resistance"] * 1.0e3 / v["seam_spacing"]
    edge = v["edge_resistance"] * 1.0e3 / v["edge_spacing"]
    base = min(seam, edge)
    out.update(shear_stress=stress, stress_limit=allowed, seam_flow=seam, edge_flow=edge, diaphragm_flow=base)
    checks = [flow / base, stress / allowed]
    for name, factor, label in (("purlin_flow", 1.4, "purlin_margin"), ("other_flow", 1.25, "other_margin")):
        if v[name] is not None:
            out[label] = v[name] / (factor * base)
            if out[label] < 1.0 - EPS:
                ctx.warn(
                    "brittle_failure",
                    "Another part fails too soon after the seams. It needs more reserve: " + label + " must reach 1.",
                )
    out["utilization"] = max(checks)
    passes(ctx, out["utilization"], "The diaphragm")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium sheeting as a wind bracing diaphragm (EN 1999-1-4)",
        version="1.0.0",
        summary=(
            "Shear flow, edge force and fastener check for aluminium roof or wall sheeting that braces a "
            "building, by the stressed skin rules of Eurocode 9 part 1-4."
        ),
        keywords=(
            "stressed skin diaphragm aluminium sheeting",
            "aluminum roof sheeting shear diaphragm bracing",
            "EN 1999-1-4 6.3 stressed skin design",
            "铝压型板 蒙皮效应 抗剪",
            "EN 1999-1-4 蒙皮作用 屋面板 支撑",
        ),
        inputs=(
            positive("span", "Length of the diaphragm between the frames or gables that hold it.", "m", "L"),
            positive("depth", "Depth of the diaphragm in the direction of the load.", "m", "b"),
            positive("load", "Even design load in the plane of the sheeting.", "kN/m", "q_Ed", required=False),
            positive(
                "shear_force",
                "Design shear force at the gable, if no even load is given.",
                "kN",
                "V_in",
                required=False,
            ),
            positive("thickness", "Design thickness of the sheet.", "mm", "t"),
            PROOF,
            GAMMA_1,
            positive("seam_resistance", "Design shear resistance of one seam fastener (A-9107).", "kN", "F_s"),
            positive("seam_spacing", "Distance of the seam fasteners.", "mm", "s_s"),
            positive(
                "edge_resistance",
                ("Design shear resistance of one fastener between sheet and edge member, along the corrugations."),
                "kN",
                "F_c",
            ),
            positive("edge_spacing", "Distance of these fasteners.", "mm", "s_c"),
            positive(
                "purlin_flow",
                ("Shear flow at which the fasteners on the purlins fail under shear and wind uplift together."),
                "kN/m",
                "v_p",
                required=False,
            ),
            positive(
                "other_flow",
                "Shear flow at which any other part fails, such as sheet buckling.",
                "kN/m",
                "v_o",
                required=False,
            ),
            load(
                "opening_share",
                "Area of small openings over the area of the diaphragm.",
                "1",
                "r_o",
                hard_max=1.0,
                default=0.0,
                default_reason="No openings.",
            ),
        ),
        outputs=(
            Output("shear_flow", "Shear force per length of the gable.", "kN/m", "v_Ed"),
            Output("diaphragm_flow", "Resistance of the diaphragm by its fasteners.", "kN/m", "v_Rd"),
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
            Output("shear_force", "Shear force at the gable.", "kN", "V_Ed"),
            Output("edge_force", "Force in the members along the edges.", "kN", "F_e"),
            Output("shear_stress", "Shear stress in the sheet.", "MPa", "τ_Ed"),
            Output("stress_limit", "Limit of this stress.", "MPa", "τ_lim"),
            Output("seam_flow", "Resistance of the seams.", "kN/m", "v_s"),
            Output("edge_flow", "Resistance of the fasteners at the edge.", "kN/m", "v_c"),
            Output(
                "purlin_margin", "Reserve of the purlin fasteners over the required reserve; at least 1.", "1", "r_p"
            ),
            Output("other_margin", "Reserve of the other parts over the required reserve; at least 1.", "1", "r_m"),
        ),
        formulas=(
            "V_Ed = q_Ed·L/2, v_Ed = V_Ed/b, F_e = q_Ed·L²/(8·b)",
            "τ_Ed = v_Ed/t ≤ τ_lim = 0.25·f_o/γ_M1",
            "v_s = F_s/s_s with s_s ≤ 500 mm, v_c = F_c/s_c",
            "v_Rd = min(v_s, v_c)",
            "r_p = v_p/(1.4·v_Rd) ≥ 1, r_m = v_o/(1.25·v_Rd) ≥ 1",
            "openings: up to 3 % free, up to 15 % with a detailed calculation",
            "U = max(v_Ed/v_Rd, τ_Ed/τ_lim)",
        ),
        assumptions=(
            (
                "The diaphragm acts as a deep beam between two stiff gables. Edge members take the bending and "
                "the sheet takes the shear."
            ),
            (
                "Both ends of the sheets are fastened through the troughs with screws, welds, bolts or rivets "
                "that cannot work loose."
            ),
        ),
        limitations=(
            SHEET_NOTE,
            (
                "Use the sheeting this way only for wind, snow and small short loads, in low buildings or in "
                "roofs and walls. It must not be removed later without a check."
            ),
            "The flexibility of the diaphragm is not calculated.",
            ("Bending of the sheeting under its normal load is checked first, for example with mechanical/A-9102."),
        ),
        sources=(en1999_4("6.3.1 to 6.3.4", "Conditions and limits of stressed skin design."),),
        related=(
            "mechanical/A-9102",
            "mechanical/A-9107",
            "mechanical/A-9105",
        ),
        formula=_formula,
    )
)
