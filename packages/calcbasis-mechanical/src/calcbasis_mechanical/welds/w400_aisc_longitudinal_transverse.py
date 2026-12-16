"""mechanical/W-400 — AISC 360: concentrically loaded group of longitudinal and transverse fillet welds."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from .w11_aisc_fillet_strength import AISC_360

CALC_ID = "mechanical/W-400"


def _formula(v, ctx):
    fexx = v["electrode_strength"]
    area_l = v["longitudinal_throat"] * v["longitudinal_length"]
    area_t = v["transverse_throat"] * v["transverse_length"]
    if abs(v["longitudinal_throat"] - v["transverse_throat"]) > 0.01 * v["transverse_throat"]:
        ctx.warn(
            "unequal_throats",
            "The longitudinal and transverse welds have different throats. Section J2.4 states the combined "
            "rule for a group of uniform size; with unequal sizes treat the 0.85/1.5 result with care, the "
            "plain sum is the safe value.",
        )
    r_l = 0.60 * fexx * area_l
    r_t = 0.60 * fexx * area_t
    sum_rule = r_l + r_t
    combined_rule = 0.85 * r_l + 1.5 * r_t
    nominal = max(sum_rule, combined_rule)
    lrfd = v["design_basis"] == "LRFD"
    available = 0.75 * nominal if lrfd else nominal / 2.00
    out = {
        "nominal_longitudinal": r_l,
        "nominal_transverse": r_t,
        "nominal_sum_rule": sum_rule,
        "nominal_combined_rule": combined_rule,
        "nominal_strength": nominal,
        "available_strength": available,
        "governing_rule": 1.0 if sum_rule >= combined_rule else 2.0,
    }
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / available
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The required strength is {out['utilization']:.2f} times the available strength of the group.",
            )
    return out


def _length(name: str, text: str) -> Param:
    return Param(name, text, unit="mm", hard_min=0.0, hard_min_exclusive=True, hard_max=1.0e5)


register(
    Calculation(
        id=CALC_ID,
        name="AISC 360 fillet weld group with longitudinal and transverse welds",
        version="1.1.0",
        summary=(
            "Nominal and available strength of a concentrically loaded group of fillet welds of uniform leg "
            "size in which some welds run along the load (longitudinal) and some across it (transverse), by "
            "AISC 360 section J2.4: the larger of the plain sum of both strengths, and 0.85 times the "
            "longitudinal plus 1.5 times the transverse strength. The second rule credits the higher strength "
            "of transverse welds while allowing for their lower deformation capacity. LRFD or ASD."
        ),
        keywords=(
            "AISC J2.4",
            "longitudinal and transverse fillet welds",
            "weld group combination",
            "directional strength increase",
            "lap joint weld group",
            "AISC 焊缝",
            "正面与侧面角焊缝",
            "焊缝组合",
            "搭接焊缝",
        ),
        inputs=(
            Param(
                "electrode_strength",
                "Classification strength of the filler metal F_EXX, for example 70 ksi (483 MPa) for E70. No default.",
                unit="MPa",
                symbol="F_EXX",
                hard_min=200.0,
                hard_max=1000.0,
            ),
            _length("longitudinal_throat", "Effective throat of the longitudinal welds (0.707 × leg for equal legs)."),
            _length("longitudinal_length", "Total effective length of the welds parallel to the load."),
            _length("transverse_throat", "Effective throat of the transverse welds."),
            _length("transverse_length", "Total effective length of the welds perpendicular to the load."),
            Param(
                "design_basis",
                "LRFD: φ = 0.75 against factored loads. ASD: Ω = 2.00 against service loads. No default.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "required_strength",
                "Force on the group on the same basis (factored for LRFD, service for ASD). Optional.",
                unit="N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("nominal_longitudinal", "R_nwl = 0.60 F_EXX · A_wel (no directional increase).", "N", "R_nwl"),
            Output("nominal_transverse", "R_nwt = 0.60 F_EXX · A_wet (no directional increase).", "N", "R_nwt"),
            Output("nominal_sum_rule", "R_nwl + R_nwt.", "N", intermediate=True),
            Output("nominal_combined_rule", "0.85 R_nwl + 1.5 R_nwt.", "N", intermediate=True),
            Output("nominal_strength", "Larger of the two rules.", "N", "R_n"),
            Output("available_strength", "φ R_n (LRFD) or R_n / Ω (ASD).", "N"),
            Output("governing_rule", "1 when the plain sum governs, 2 when the 0.85 / 1.5 rule governs.", "1"),
            Output("utilization", "required_strength / available_strength (only when it is given).", "1"),
        ),
        formulas=(
            "R_nwl = 0.60 · F_EXX · A_wel ;  R_nwt = 0.60 · F_EXX · A_wet",
            "R_n = max( R_nwl + R_nwt ;  0.85 · R_nwl + 1.5 · R_nwt )",
            "LRFD: φ R_n, φ = 0.75 ;  ASD: R_n / Ω, Ω = 2.00",
        ),
        assumptions=(
            "The group is loaded concentrically (no moment) and all welds have the same leg size.",
            "Longitudinal welds are parallel and transverse welds perpendicular to the load; welds at other "
            "angles are not covered.",
        ),
        limitations=(
            "Weld metal only: the base metal along the fusion faces must be checked separately.",
            "AISC 360-22 does not allow the directional increase for welds on the ends of square HSS members; "
            "use the plain sum (or mechanical/W-11 with load_angle 0) there.",
            "Eccentric groups need the elastic method (mechanical/W-03) or the instantaneous-centre method "
            "(hosted mechanical/W-30).",
        ),
        sources=(AISC_360,),
        related=("mechanical/W-11", "mechanical/W-01", "mechanical/W-03", "mechanical/W-30"),
        formula=_formula,
    )
)
