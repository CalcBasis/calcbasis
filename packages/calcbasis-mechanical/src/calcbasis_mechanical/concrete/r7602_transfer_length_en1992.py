"""mechanical/R-7602 — Transfer and anchorage length of pre-tensioned tendons (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    CYLINDER,
    SCOPE_EN,
    check_range,
    en1992,
    en_tension,
)

CALC_ID = "mechanical/R-7602"
# bond factors at release and at failure, and the shape factor of the tendon
TENDON = {"seven_wire_strand": (3.2, 1.2, 0.19), "indented_wire": (2.7, 1.4, 0.25)}


def _formula(v, ctx):
    f, young = v["concrete_strength"], v["release_strength"]
    check_range("en1992", f, None, CALC_ID)
    check_range("en1992", young, None, CALC_ID)
    if young > f * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the strength at release is above that at 28 days.",
            hint="Check both strengths.",
        )
    early, late, shape = TENDON[v["tendon"]]
    good = 1.0 if v["bond"] == "good" else 0.7
    sudden = 1.25 if v["release"] == "sudden" else 1.0
    first, last, failure = v["release_stress"], v["effective_stress"], v["failure_stress"]
    if last > first:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: effective_stress is above release_stress.", hint="Losses make it smaller."
        )
    size = v["diameter"]
    bond = early * good * en_tension(young)
    length = sudden * shape * size * first / bond
    long = 1.2 * length
    result = {
        "transfer_length": length,
        "lower_length": 0.8 * length,
        "upper_length": long,
        "transfer_bond": bond,
    }
    if v["effective_depth"] is not None:
        result["spread_length"] = math.hypot(length, v["effective_depth"])
    anchor = late * good * en_tension(min(f, 60.0))
    result["anchorage_bond"] = anchor
    if failure is not None:
        if failure < last:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: failure_stress is below effective_stress.",
                hint="It is the stress in the cracked section at failure.",
            )
        result["anchorage_length"] = long + shape * size * (failure - last) / anchor
    x = v["distance"]
    if x is not None:
        if x <= long:
            stress = last * x / long
        else:
            stress = last + (x - long) * anchor / (shape * size)
            if failure is not None:
                stress = min(stress, failure)
        result["stress_at_distance"] = stress
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Transfer and anchorage length of pre-tensioned tendons (EN 1992-1-1)",
        version="1.0.0",
        summary="Length over which a pre-tensioned wire or strand passes its force to the concrete, and the length to anchor it at failure, to EN 1992-1-1, 8.10.2.",
        keywords=(
            "transfer length",
            "transmission length",
            "anchorage length",
            "pretensioned",
            "strand",
            "bond",
            "EN 1992",
            "Eurocode 2",
            "先张法",
            "传递长度",
            "锚固长度",
            "钢绞线",
        ),
        inputs=(
            Param(
                "tendon",
                "Kind of tendon.",
                kind="choice",
                choices=("seven_wire_strand", "indented_wire"),
                default="seven_wire_strand",
                default_reason="the usual tendon",
            ),
            positive("diameter", "Nominal diameter of the tendon.", "mm", "φ"),
            positive("release_stress", "Stress of the tendon just after release (mechanical/R-7008).", "MPa", "σ_pm0"),
            positive("effective_stress", "Stress of the tendon after all losses.", "MPa", "σ_pm"),
            positive(
                "failure_stress",
                "Stress of the tendon that the cracked section needs at failure.",
                "MPa",
                "σ_pd",
                False,
            ),
            positive(
                "release_strength", "Characteristic cylinder strength of the concrete at release.", "MPa", "f_ck0"
            ),
            CYLINDER,
            Param(
                "release",
                "gradual: the bed is eased slowly. sudden: the tendons are cut.",
                kind="choice",
                choices=("gradual", "sudden"),
                default="sudden",
                default_reason="the safe choice",
            ),
            Param(
                "bond",
                "good: tendons near the bottom of the mould. poor: tendons high up in a deep mould, or with slipforming (8.4.2).",
                kind="choice",
                choices=("good", "poor"),
                default="good",
                default_reason="tendons near the bottom",
            ),
            positive(
                "effective_depth",
                "Effective depth, to find where the stresses have spread over the section.",
                "mm",
                "d",
                False,
            ),
            not_negative(
                "distance",
                "Distance from the end of the member, to find the stress that the tendon can take there at failure.",
                "mm",
                "x",
                False,
            ),
        ),
        outputs=(
            Output("transfer_length", "Basic transfer length.", "mm", "l_pt"),
            Output("lower_length", "Short transfer length, for stresses at release.", "mm", "l_pt1"),
            Output("upper_length", "Long transfer length, for shear and anchorage at failure.", "mm", "l_pt2"),
            Output("spread_length", "Distance behind which the stress in the section is linear.", "mm", "l_disp"),
            Output("anchorage_length", "Length that anchors the tendon at failure.", "mm", "l_bpd"),
            Output("stress_at_distance", "Stress that the tendon can take at the distance.", "MPa", "σ_x"),
            Output("transfer_bond", "Bond stress at release.", "MPa", "f_bpt"),
            Output("anchorage_bond", "Bond stress at failure.", "MPa", "f_bpd"),
        ),
        formulas=(
            "f_bpt = η_p1·η_1·f_ctd0, f_ctd0 = 0.7·f_ctm0/1.5 at release",
            "l_pt = α_1·α_2·φ·σ_pm0/f_bpt, α_1 = 1 gradual, 1.25 sudden",
            "strand: α_2 = 0.19, η_p1 = 3.2, η_p2 = 1.2. indented wire: 0.25, 2.7, 1.4",
            "l_pt1 = 0.8·l_pt, l_pt2 = 1.2·l_pt",
            "l_disp = √(l_pt² + d²)",
            "f_bpd = η_p2·η_1·f_ctd, f_ck ≤ 60 MPa here",
            "l_bpd = l_pt2 + α_2·φ·(σ_pd − σ_pm)/f_bpd",
            "σ_x = σ_pm·x/l_pt2 up to l_pt2, then σ_pm + (x − l_pt2)·f_bpd/(α_2·φ)",
        ),
        assumptions=(
            "The bond stress is even along the length.",
            "η_1 = 1 for good and 0.7 for poor bond.",
        ),
        limitations=(
            SCOPE_EN,
            "For tendons in direct contact with the concrete, with the cover and the clear distance of 8.10.1.",
            "The anchorage needs a check only where the tension in the concrete at failure is above f_ctk,0.05.",
            "Other tendons need values from their technical approval.",
        ),
        sources=(en1992("8.10.2, Expressions (8.15) to (8.21)", "Transfer and anchorage of pre-tensioned tendons."),),
        related=(
            "mechanical/R-7008",
            "mechanical/R-7601",
            "mechanical/R-7110",
        ),
        formula=_formula,
    )
)
