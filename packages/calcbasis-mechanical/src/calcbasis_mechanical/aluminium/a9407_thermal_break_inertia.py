"""mechanical/A-9407 — profiles with a thermal break (mechanics)."""

from __future__ import annotations

from math import cosh, sqrt, tanh

from calcbasis import Calculation, Output, Source, register

from ._en1999 import need, passes, positive

CALC_ID = "mechanical/A-9407"


def _formula(v, ctx):
    one, two, arm = v["outer_area"], v["inner_area"], v["distance"]
    young, span = v["youngs_modulus"], v["span"]
    alone = v["outer_inertia"] + v["inner_inertia"]
    both = one * two / (one + two)
    full = alone + both * arm**2
    root = sqrt(v["shear_stiffness"] / young * (1.0 / both + arm**2 / alone))
    x = root * span / 2.0
    # 1/cosh and tanh written so that very stiff joints do not overflow
    sech = 1.0 / cosh(x) if x < 300.0 else 0.0
    bracket = x**2 / 2.0 - 1.0 + sech if x > 0.02 else 5.0 * x**4 / 24.0
    gain = (full / alone - 1.0) * 384.0 / 5.0 * bracket / (root * span) ** 4
    effective = full / (1.0 + gain)
    out = {
        "effective_inertia": effective,
        "composite_inertia": full,
        "separate_inertia": alone,
        "composite_share": (effective - alone) / (full - alone),
    }
    if v["line_load"] is not None:
        q = v["line_load"]
        factor = both * arm / full
        moment = q * span**2 / 8.0
        part = 1.0 - sech if x > 1.0e-3 else x**2 / 2.0
        axial = factor * (moment - q * part / root**2)
        rest = (moment - axial * arm) / alone
        out["deflection"] = 5.0 * q * span**4 / (384.0 * young * effective)
        out["shear_flow"] = factor * q * (span / 2.0 - tanh(x) / root)
        out["axial_force"] = axial / 1.0e3
        out["outer_stress"] = axial / one + rest * need(v, "outer_fibre", "The stress")
        out["inner_stress"] = axial / two + rest * need(v, "inner_fibre", "The stress")
        uses = []
        if v["design_strength"] is not None:
            uses.append(max(out["outer_stress"], out["inner_stress"]) / v["design_strength"])
        if v["shear_strength"] is not None:
            uses.append(out["shear_flow"] / v["shear_strength"])
        if v["deflection_limit"] is not None:
            uses.append(out["deflection"] / v["deflection_limit"])
        if uses:
            out["utilization"] = max(uses)
            passes(ctx, out["utilization"], "The profile")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium profile with thermal break: effective second moment of area",
        version="1.0.0",
        summary=(
            "Bending stiffness, stresses and shear flow of an aluminium window or curtain wall profile "
            "whose two shells are joined by plastic strips that give in shear."
        ),
        keywords=(
            "thermal break profile effective moment of inertia",
            "partial composite action polyamide strip aluminium",
            "insulated aluminum mullion shear stiffness",
            "隔热断桥型材 等效惯性矩",
            "铝合金 隔热条 部分组合 抗弯刚度",
        ),
        inputs=(
            positive("outer_area", "Area of the outer shell.", "mm**2", "A_1"),
            positive("outer_inertia", "Second moment of area of the outer shell about its own axis.", "mm**4", "I_1"),
            positive("inner_area", "Area of the inner shell.", "mm**2", "A_2"),
            positive("inner_inertia", "Second moment of area of the inner shell about its own axis.", "mm**4", "I_2"),
            positive("distance", "Distance of the centroids of the shells.", "mm", "a"),
            positive(
                "shear_stiffness",
                "Shear stiffness of the strips together: shear flow per slip, from tests or the maker.",
                "MPa",
                "c",
            ),
            positive("span", "Span between supports.", "mm", "L"),
            positive(
                "line_load",
                "Even load on the profile; needed for deflection and stresses.",
                "kN/m",
                "q",
                required=False,
            ),
            positive(
                "outer_fibre",
                "Distance from the centroid of the outer shell to its far face.",
                "mm",
                "e_1",
                required=False,
            ),
            positive(
                "inner_fibre",
                "Distance from the centroid of the inner shell to its far face.",
                "mm",
                "e_2",
                required=False,
            ),
            positive("design_strength", "Strength of the aluminium.", "MPa", "f", required=False),
            positive("shear_strength", "Shear flow the strips can carry.", "N/mm", "T_d", required=False),
            positive("deflection_limit", "Deflection limit.", "mm", "δ_lim", required=False),
            positive(
                "youngs_modulus",
                "Elastic modulus of the aluminium.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1 for all wrought alloys.",
            ),
        ),
        outputs=(
            Output("effective_inertia", "Second moment of area for the deflection.", "mm**4", "I_ef"),
            Output("composite_inertia", "The same with a rigid joint.", "mm**4", "I_c"),
            Output("separate_inertia", "The same without a joint.", "mm**4", "I_0"),
            Output("composite_share", "Share of the joint action that is reached.", "1", "η"),
            Output("deflection", "Deflection at midspan.", "mm", "δ"),
            Output("shear_flow", "Largest shear flow in the strips, at the ends.", "N/mm", "T"),
            Output("axial_force", "Force pair in the shells at midspan.", "kN", "N"),
            Output("outer_stress", "Largest stress in the outer shell.", "MPa", "σ_1"),
            Output("inner_stress", "Largest stress in the inner shell.", "MPa", "σ_2"),
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
        ),
        formulas=(
            "I_0 = I_1 + I_2, A_r = A_1·A_2/(A_1 + A_2), I_c = I_0 + A_r·a²",
            "α² = (c/E)·(1/A_r + a²/I_0)",
            "I_ef = I_c/(1 + (I_c/I_0 − 1)·(384/5)·(α²·L²/8 − 1 + 1/cosh(α·L/2))/(α·L)⁴)",
            "η = (I_ef − I_0)/(I_c − I_0)",
            "δ = 5·q·L⁴/(384·E·I_ef)",
            "T = (A_r·a/I_c)·q·(L/2 − tanh(α·L/2)/α)",
            "N = (A_r·a/I_c)·(q·L²/8 − q·(1 − 1/cosh(α·L/2))/α²)",
            "σ_1 = N/A_1 + (q·L²/8 − N·a)·e_1/I_0, σ_2 likewise",
            "U = max(σ_1/f, σ_2/f, T/T_d, δ/δ_lim)",
        ),
        assumptions=(
            "Simply supported beam under an even load, with the shells free to slip at the ends.",
            "The strips are elastic in shear and keep the distance of the shells.",
        ),
        limitations=(
            (
                "EN 14024 has its own formulas and tests for these profiles; this is the exact solution of the "
                "same model for an even load, not the text of that standard."
            ),
            (
                "The stiffness of plastic strips drops with heat and time. Use the value for the temperature "
                "and duration of the load."
            ),
            "The bow from different temperatures of the two shells is not included.",
        ),
        sources=(
            Source(
                title="Two beams with an elastic shear joint under an even load (own derivation)",
                license_status="own_derivation",
                note=(
                    "The slip equation of two beams with equal curvature (Newmark, Siess and Viest) solved for a "
                    "simply supported beam with an even load."
                ),
            ),
        ),
        related=(
            "mechanical/A-9401",
            "mechanical/A-9402",
            "mechanical/A-3704",
        ),
        formula=_formula,
    )
)
