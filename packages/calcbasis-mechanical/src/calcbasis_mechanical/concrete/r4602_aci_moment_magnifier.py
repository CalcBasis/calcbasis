"""mechanical/R-4602 — Moment magnification of a slender column (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    COLUMN_SHAPE,
    column_shape,
)
from ._aci import (
    E_STEEL,
    FC,
    INCH,
    SCOPE_CODES,
    aci318,
    check_range,
    modulus,
)
from ._beam import (
    need_together,
)
from ._prestress import signed

CALC_ID = "mechanical/R-4602"


def _formula(v, ctx):
    f, h = v["concrete_strength"], v["height"]
    check_range("aci318_95", f, None, CALC_ID)
    area, inertia = column_shape(v, CALC_ID)
    force = v["axial_force"] * 1000.0
    free = v["clear_height"] * 1000.0
    radius = 0.25 * h if v["shape"] == "circular" else 0.30 * h
    small, large = v["small_moment"], v["large_moment"]
    sway = v["frame"] == "sway"
    if not sway and (v["small_sway_moment"] != 0.0 or v["large_sway_moment"] != 0.0):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a nonsway frame has no sway moments.",
            hint="Choose frame sway, or leave the sway moments out.",
        )
    if not sway and v["length_factor"] > 1.0 + 1e-9:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: length_factor is at most 1 in a nonsway frame.",
            hint="Choose frame sway for larger factors.",
        )
    if sway and v["length_factor"] < 1.0 - 1e-9:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: length_factor is at least 1 in a sway frame.",
            hint="Find it from the stiffness of the columns and beams.",
        )
    ec = modulus(f)
    lasting = 1.0 + v["sustained_ratio"]
    stiffness = 0.4 * ec * inertia / lasting
    if v["steel_inertia"] is not None:
        stiffness = (0.2 * ec * inertia + E_STEEL * v["steel_inertia"]) / lasting

    def critical(factor):
        return math.pi**2 * stiffness / (factor * free) ** 2

    slenderness = v["length_factor"] * free / radius
    if slenderness > 100.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the slenderness {slenderness:.4g} is above 100, where the code asks for a second-order analysis (10.11.5).",
            hint="Make the column thicker or shorter.",
        )
    result = {
        "slenderness": slenderness,
        "stiffness": stiffness / 1e9,
        "critical_force": critical(v["length_factor"]) / 1000.0,
    }
    braced = True
    if sway:
        limit = 22.0
        gain = 1.0
        if slenderness >= limit:
            index = v["stability_index"]
            sums = need_together(
                CALC_ID,
                "Give storey_load and storey_critical together.",
                storey_load=v["storey_load"],
                storey_critical=v["storey_critical"],
            )
            if (index is None) == (not sums):
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a slender column in a sway frame needs stability_index, or storey_load and storey_critical.",
                    hint="Give one of the two, not both.",
                )
            rest = 1.0 - index if index is not None else 1.0 - v["storey_load"] / (0.75 * v["storey_critical"])
            if rest <= 0.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the storey is not stable under these loads.",
                    hint="Make the columns stiffer.",
                )
            gain = 1.0 / rest
            if index is not None and gain > 1.5 * (1.0 + 1e-9):
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: this stability index gives a factor above 1.5, where 10.13.4.2 no longer applies.",
                    hint="Give storey_load and storey_critical instead.",
                )
            if gain > 2.5 * (1.0 + 1e-9):
                ctx.warn("nearly_unstable", "The sway factor is above 2.5. The storey is too flexible (10.13.6).")
        small += gain * v["small_sway_moment"]
        large += gain * v["large_sway_moment"]
        result["sway_factor"] = gain
        braced = force > 0.0 and free / radius > 35.0 / math.sqrt(force / (f * area))
    size = max(abs(small), abs(large))
    if abs(small) > abs(large) * (1.0 + 1e-12):
        small, large = large, small
    if large < 0.0:
        small, large = -small, -large
    ratio = small / large if large > 0.0 else 1.0
    result["end_moment"] = size
    needed = size
    if not sway:
        limit = 34.0 - 12.0 * max(ratio, -0.5)
        braced = slenderness > limit
    result["slenderness_limit"] = limit
    if braced:
        bent = 1.0 if v["side_load"] == "yes" else max(0.6 + 0.4 * ratio, 0.4)
        load = critical(1.0 if sway else v["length_factor"])
        if force >= 0.75 * load:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the axial force is above 0.75 of the critical load, so the column buckles.",
                hint="Make the column thicker or shorter.",
            )
        factor = max(bent / (1.0 - force / (0.75 * load)), 1.0)
        least = force * (0.6 * INCH + 0.03 * h) / 1e6
        needed = factor * max(size, least)
        result |= {"braced_factor": factor, "shape_factor": bent, "least_moment": least}
    result["design_moment"] = needed
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Moment magnification of a slender column (ACI 318-95)",
        version="1.0.0",
        summary="Design moment of a slender column in a nonsway or sway frame by moment magnification, with the slenderness limits and the critical load, to ACI 318-95, 10.11 to 10.13.",
        keywords=(
            "slender column",
            "moment magnification",
            "sway frame",
            "nonsway frame",
            "critical load",
            "second order",
            "P-delta",
            "stability index",
            "ACI 318",
            "长柱",
            "弯矩放大",
            "有侧移框架",
            "无侧移框架",
            "二阶效应",
            "稳定系数",
            "美标长柱",
        ),
        inputs=(
            Param(
                "frame",
                "nonsway: walls or bracing hold the storey, or its stability index is at most 0.05. sway: the columns hold it.",
                kind="choice",
                choices=("nonsway", "sway"),
            ),
            *COLUMN_SHAPE,
            positive("clear_height", "Clear height of the column.", "m", "l_u"),
            Param(
                "length_factor",
                "Effective length over clear height: at most 1 in a nonsway frame, at least 1 in a sway frame.",
                unit="1",
                symbol="k",
                default=1.0,
                default_reason="10.12.1 for nonsway frames",
                hard_min=0.5,
                hard_max=20.0,
            ),
            FC,
            not_negative("axial_force", "Factored axial compression.", "kN", "P_u"),
            signed(
                "small_moment",
                "Smaller end moment from loads that cause no sway. Positive when the column bends in one curve, negative in two curves.",
                "kN*m",
                "M_1",
            ),
            not_negative("large_moment", "Larger end moment from the same loads.", "kN*m", "M_2"),
            signed(
                "small_sway_moment",
                "Sway frame: sway moment at the end of small_moment, with the same sign rule.",
                "kN*m",
                "M_1s",
                0.0,
                "no sway",
            ),
            signed(
                "large_sway_moment",
                "Sway frame: sway moment at the end of large_moment.",
                "kN*m",
                "M_2s",
                0.0,
                "no sway",
            ),
            positive("stability_index", "Sway frame: index Q = ΣP_u·Δ_o/(V_u·l_c) of the storey.", "1", "Q", False),
            positive("storey_load", "Sway frame: sum of the factored axial forces of the storey.", "kN", "ΣP_u", False),
            positive(
                "storey_critical",
                "Sway frame: sum of the critical loads of the columns that hold the storey.",
                "kN",
                "ΣP_c",
                False,
            ),
            Param(
                "sustained_ratio",
                "Largest factored sustained axial force over the largest factored axial force. In a sway frame, the same for the storey shear.",
                unit="1",
                symbol="β_d",
                default=0.6,
                default_reason="common in buildings",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "steel_inertia",
                "Moment of inertia of the long bars about the middle of the section. Leave it out for the short formula.",
                "mm**4",
                "I_se",
                False,
            ),
            Param(
                "side_load",
                "Whether loads act on the column between its ends.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="end moments only",
            ),
        ),
        outputs=(
            Output("design_moment", "Design moment of the column.", "kN*m", "M_c"),
            Output(
                "braced_factor", "Factor for the bending of the column between its ends. Only when needed.", "1", "δ_ns"
            ),
            Output("sway_factor", "Factor of the sway moments. Sway frames only.", "1", "δ_s"),
            Output("end_moment", "Larger end moment, with the magnified sway moment.", "kN*m", "M_e"),
            Output("least_moment", "Least moment. Only when δ_ns is needed.", "kN*m", "M_min"),
            Output("slenderness", "Effective length over the radius of gyration.", "1", "λ"),
            Output("slenderness_limit", "Slenderness from which the effect counts.", "1", "λ_lim"),
            Output("critical_force", "Critical load with length_factor.", "kN", "P_c"),
            Output("stiffness", "Bending stiffness for the critical load.", "kN*m**2", "EI"),
            Output("shape_factor", "Factor for the shape of the moment diagram. Only when δ_ns is needed.", "1", "C_m"),
        ),
        formulas=(
            "λ = k·l_u/r, r = 0.30·h, or 0.25·h for a round column",
            "nonsway: λ_lim = 34 − 12·M_1/M_2, M_1/M_2 ≥ −0.5",
            "sway: λ_lim = 22, M_e = M_2 + δ_s·M_2s",
            "P_c = π²·EI/(k·l_u)²",
            "EI = 0.4·E_c·I_g/(1 + β_d), or (0.2·E_c·I_g + E_s·I_se)/(1 + β_d)",
            "M_c = δ_ns·max(M_e, M_min), M_min = P_u·(0.6 in + 0.03·h)",
            "δ_ns = C_m/(1 − P_u/(0.75·P_c)) ≥ 1",
            "C_m = 0.6 + 0.4·M_1/M_2 ≥ 0.4, 1 with side loads",
            "δ_s = 1/(1 − Q) ≤ 1.5, or 1/(1 − ΣP_u/(0.75·ΣP_c))",
            "sway frames need δ_ns, with k = 1, for l_u/r > 35/√(P_u/(f_ck·A_g))",
        ),
        assumptions=(
            "The moments come from a first-order frame analysis with the stiffness of 10.11.1.",
            "E_c = 57000·√f_ck in psi, for normal weight concrete.",
        ),
        limitations=(
            SCOPE_CODES,
            "For bending about one axis. For two axes, magnify each moment on its own (10.11.6).",
            "Also check the stability of the whole storey under gravity loads (10.13.6).",
            "The beams at the joint must carry the magnified moments too (10.13.7).",
        ),
        sources=(
            aci318("10.11", "Stiffness and slenderness."),
            aci318("10.12", "Nonsway frames."),
            aci318("10.13", "Sway frames."),
        ),
        related=(
            "mechanical/R-4601",
            "mechanical/R-4503",
            "mechanical/R-4101",
            "mechanical/R-4705",
        ),
        formula=_formula,
    )
)
