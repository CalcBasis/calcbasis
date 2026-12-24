"""mechanical/R-6006 — Beam-column joint in an earthquake (EN 1998-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    ALPHA_CC,
    BAR_STRENGTH,
    CYLINDER,
    SCOPE_EN,
    check_range,
    en1998_1,
    en_tension,
)

CALC_ID = "mechanical/R-6006"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("en1992", f, fy, CALC_ID)
    inner, high = v["place"] == "interior", v["ductility"] == "high"
    top, bottom = v["top_steel"], v["bottom_steel"]
    across, along, beam = v["column_width"], v["column_depth"], v["beam_width"]
    core, between = v["column_bar_distance"], v["beam_bar_distance"]
    if core >= along:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: column_bar_distance must be below column_depth.",
            hint="It is the distance between the outer layers of the column bars.",
        )
    fcd, fyd = v["long_term_factor"] * f / 1.5, fy / 1.15
    hoop = fyd if v["hoop_strength"] is None else v["hoop_strength"] / 1.15
    axial = v["axial_force"] * 1e3 / (across * along * fcd)
    pull = 1.2 * (top + bottom if inner else top) * fyd
    demand = pull - v["column_shear"] * 1e3
    if demand <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column shear is larger than the force of the beam bars.",
            hint="Check the units: kN and mm**2.",
        )
    width = min(across, beam + 0.5 * along) if across > beam else min(beam, across + 0.5 * along)
    eta = 0.6 * (1.0 - f / 250.0)
    if axial >= eta:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the column is pressed so much that the joint has no strength left.",
            hint="Make the column larger.",
        )
    crush = (1.0 if inner else 0.8) * eta * fcd * math.sqrt(1.0 - axial / eta) * width * core
    tension = en_tension(f)
    average = demand / (width * core)
    first = max(average**2 / (tension + axial * fcd) - tension, 0.0) * width * between / hoop
    second = 1.2 * (top + bottom if inner else bottom) * fyd * (1.0 - 0.8 * axial) / hoop
    hoops = min(first, second)
    share = 1.2 if high else 1.0
    bond = 7.5 * tension * 1.5 / 0.7 / (share * fyd) * (1.0 + 0.8 * axial)
    if inner:
        bond /= 1.0 + 0.75 * (1.0 if high else 2.0 / 3.0) * v["compression_share"]
    result = {
        "joint_shear": demand / 1e3,
        "strut_limit": crush / 1e3,
        "strut_utilization": 100.0 * demand / crush,
        "hoop_area": hoops,
        "hoops_by_stress": first,
        "hoops_by_tie": second,
        "upright_bars": 2.0 / 3.0 * hoops * core / between,
        "largest_bar": bond * along,
        "joint_width": width,
        "axial_ratio": axial,
    }
    if demand > crush * (1.0 + 1e-9):
        ctx.warn(
            "joint_too_small", "The concrete of the joint would crush. Make the column larger or use stronger concrete."
        )
    if not high:
        ctx.warn(
            "check_not_required",
            "Class medium asks only for the ties of the column ends in the joint and for the limit of the beam bars. The shear results are for information.",
        )
    if v["bar_diameter"] is not None and v["bar_diameter"] > bond * along * (1.0 + 1e-9):
        ctx.warn("bar_too_thick", "The beam bars are too thick for this column and may slip.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam-column joint in an earthquake (EN 1998-1)",
        version="1.0.0",
        summary="Shear force in a joint, crushing of the concrete, hoops, upright bars and the thickest beam bar, to EN 1998-1, 5.5.2.3, 5.5.3.3 and 5.6.2.2.",
        keywords=(
            "beam-column joint",
            "joint shear",
            "ductility class high",
            "DCH",
            "joint hoops",
            "bond in joints",
            "EN 1998",
            "Eurocode 8",
            "欧标抗震",
            "梁柱节点",
            "节点箍筋",
        ),
        inputs=(
            Param(
                "place",
                "interior: beams on both sides in this direction. exterior: a beam on one side.",
                kind="choice",
                choices=("interior", "exterior"),
            ),
            Param(
                "ductility",
                "Ductility class of the building.",
                kind="choice",
                choices=("medium", "high"),
                default="high",
                default_reason="the class that asks for all of these checks",
            ),
            positive("top_steel", "Area of the top bars of the beam.", "mm**2", "A_1"),
            positive("bottom_steel", "Area of the bottom bars of the beam.", "mm**2", "A_2"),
            zero(
                "column_shear",
                "Shear force of the column above the joint in the earthquake.",
                "kN",
                "V_C",
                "the safe choice",
            ),
            zero(
                "axial_force",
                "Least axial compression of the column in the earthquake: above an interior joint, below an exterior one for the hoops.",
                "kN",
                "N_Ed",
                "the safe choice for hoops and bond, but not for crushing",
            ),
            positive("beam_width", "Width of the beam.", "mm", "b_w"),
            positive("column_width", "Side of the column across the beam.", "mm", "b_c"),
            positive("column_depth", "Side of the column along the beam.", "mm", "h_c"),
            positive(
                "column_bar_distance",
                "Distance between the outer layers of the column bars, along the beam.",
                "mm",
                "h_jc",
            ),
            positive("beam_bar_distance", "Distance between the top and the bottom bars of the beam.", "mm", "h_jw"),
            CYLINDER,
            BAR_STRENGTH,
            positive(
                "hoop_strength",
                "Characteristic yield strength of the hoops. Left out: as the bars.",
                "MPa",
                "f_ywk",
                False,
            ),
            Param(
                "compression_share",
                "Ratio of the compression bars that go through the joint over the largest allowed ratio of tension bars.",
                unit="1",
                symbol="ρ_r",
                default=1.0,
                default_reason="the safe choice",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive("bar_diameter", "Diameter of the thickest beam bar.", "mm", "d_b", False),
            ALPHA_CC,
        ),
        outputs=(
            Output("joint_shear", "Horizontal shear force in the joint.", "kN", "V_j"),
            Output("strut_limit", "Shear force at which the concrete crushes.", "kN", "V_max"),
            Output("strut_utilization", "Force over this limit.", "percent", "η_j"),
            Output("hoop_area", "Area of all hoop legs in the joint, the lesser of both rules.", "mm**2", "A_sh"),
            Output("hoops_by_stress", "Hoops by the limit on the tension in the concrete.", "mm**2", "A_h1"),
            Output("hoops_by_tie", "Hoops that hold the joint after it cracks.", "mm**2", "A_h2"),
            Output(
                "upright_bars", "Area of the upright bars between the corner bars, on each side face.", "mm**2", "A_sv"
            ),
            Output("largest_bar", "Thickest beam bar that this column can hold.", "mm", "d_max"),
            Output("joint_width", "Effective width of the joint.", "mm", "b_j"),
            Output("axial_ratio", "Axial force over the strength of the concrete section.", "1", "ν_d"),
        ),
        formulas=(
            "V_j = 1.2·(A_1 + A_2)·f_yd − V_C, exterior: 1.2·A_1·f_yd − V_C",
            "V_max = k·f_cd·√(1 − ν_d/k)·b_j·h_jc, exterior: 80 % of it, k = 0.6·(1 − f_ck/250), η_j = V_j/V_max",
            "ν_d = N_Ed/(b_c·h_c·f_cd)",
            "b_j = min(b_c, b_w + 0.5·h_c) for b_c > b_w, else min(b_w, b_c + 0.5·h_c)",
            "A_sh = min(A_h1, A_h2)",
            "A_h1 = {[V_j/(b_j·h_jc)]²/(f_ctd + ν_d·f_cd) − f_ctd}·b_j·h_jw/f_ywd",
            "A_h2 = 1.2·(A_1 + A_2)·(f_yd/f_ywd)·(1 − 0.8·ν_d), exterior: with A_2 alone",
            "A_sv = (2/3)·A_sh·h_jc/h_jw",
            "interior: d_max = h_c·7.5·f_ctm/(γ_Rd·f_yd)·(1 + 0.8·ν_d)/(1 + 0.75·k_D·ρ_r)",
            "exterior: d_max = h_c·7.5·f_ctm/(γ_Rd·f_yd)·(1 + 0.8·ν_d)",
            "γ_Rd = 1.2 and k_D = 1 for class high, 1.0 and 2/3 for class medium",
        ),
        assumptions=("The beam bars yield on both sides, with 20 % more than their design strength.",),
        limitations=(
            SCOPE_EN,
            "Amendment A1:2013 of EN 1998-1 was not read.",
            "Run it twice: with the least axial force for hoops and bond, and with the largest one for crushing.",
            "The joint also needs at least the ties of the column ends. They may stand twice as far apart, up to 150 mm, if beams at least 3/4 as wide as the column meet all four sides.",
            "At least one upright bar stands between the corner bars on each side.",
        ),
        sources=(
            en1998_1("5.5.2.3", "Shear force in the joint."),
            en1998_1("5.5.3.3, 5.4.3.3", "Crushing, hoops and upright bars."),
            en1998_1("5.6.2.2", "Largest diameter of beam bars."),
        ),
        related=(
            "mechanical/R-6002",
            "mechanical/R-6007",
            "mechanical/R-5502",
        ),
        formula=_formula,
    )
)
