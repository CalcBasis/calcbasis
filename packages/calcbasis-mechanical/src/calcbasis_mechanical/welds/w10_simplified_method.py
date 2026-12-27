"""mechanical/W-10 — fillet weld resistance, simplified method (EN 1993-1-8)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from .w04_directional_method import EN_1993_1_8_DIRECTIONAL


def _formula(v, ctx):
    shear_strength = v["ultimate_strength"] / (math.sqrt(3.0) * v["correlation_factor"] * v["partial_factor"])
    force, throat = v["force_per_length"], v["throat_thickness"]
    if force is None and throat is None:
        raise CalcError(
            "missing_input",
            "Give force_per_length, throat_thickness or both.",
            hint="With the throat only you get the resistance per unit length; with the force only, the throat "
            "required; with both, the utilization.",
            details={"missing": ["force_per_length or throat_thickness"]},
        )
    out = {"design_shear_strength": shear_strength}
    # The weld that is checked, or the one that the force asks for (clause 4.5.1(2)).
    size = throat if throat is not None else force / shear_strength
    out["minimum_length"] = max(30.0, 6.0 * size)
    if v["weld_length"] is not None and v["weld_length"] < out["minimum_length"]:
        ctx.warn(
            "too_short_to_carry_load",
            f"A fillet weld with an effective length of {v['weld_length']:g} mm must not be designed to carry load: "
            f"EN 1993-1-8, 4.5.1(2), asks for at least {out['minimum_length']:g} mm (the larger of 30 mm and 6 times "
            "the throat). Do not use the resistance for this weld.",
        )
    if throat is not None:
        out["resistance_per_length"] = shear_strength * throat
    if force is not None:
        out["required_throat"] = force / shear_strength
        out["required_leg_size"] = math.sqrt(2.0) * out["required_throat"]
    if force is not None and throat is not None:
        out["utilization"] = force / out["resistance_per_length"]
        if out["utilization"] > 1.0:
            ctx.warn(
                "resistance_exceeded",
                f"The weld does not satisfy the simplified method: utilization {out['utilization']:.2f}.",
            )
    return out


register(
    Calculation(
        id="mechanical/W-10",
        name="Fillet weld resistance, simplified method (EN 1993-1-8)",
        version="1.1.0",
        summary=(
            "Checks or sizes a fillet weld with the simplified method of EN 1993-1-8: the resultant design force "
            "per unit length of weld, whatever its direction, must not exceed the design shear strength "
            "f_u / (√3 · β_w · γ_M2) times the throat thickness. Takes the largest force per unit length of a "
            "weld group from mechanical/W-03 or W-06 directly. Always safe compared with the directional method "
            "(mechanical/W-04), which gives up to 22 % more resistance for transverse loading."
        ),
        keywords=(
            "simplified method",
            "EN 1993-1-8",
            "Eurocode 3",
            "fillet weld resistance",
            "force per unit length",
            "required throat",
            "简化法",
            "角焊缝",
            "欧洲规范",
            "焊缝承载力",
        ),  # fmt: skip
        inputs=(
            Param(
                "force_per_length",
                "Resultant design force per unit length of weld (factored loads), for example "
                "max_force_per_length of mechanical/W-06. Optional if throat_thickness is given.",
                unit="N/mm",
                symbol="F_w,Ed",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "throat_thickness",
                "Effective throat thickness a of the fillet weld. Optional if force_per_length is given.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=3.0,
                range_reason="EN 1993-1-8 asks for a throat of at least 3 mm.",
            ),
            Param(
                "weld_length",
                "Effective length of the weld (full size, without the ends). Give it when you know it: a fillet "
                "weld shorter than 30 mm or 6 times its throat must not carry load. It does not change the "
                "resistance per unit length.",
                unit="mm",
                symbol="l_eff",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ultimate_strength",
                "Nominal ultimate tensile strength f_u of the weaker part joined. No default: it depends on the "
                "steel grade and thickness.",
                unit="MPa",
                symbol="f_u",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=300.0,
                soft_max=750.0,
                range_reason="Structural steels covered by EN 1993-1-8 have f_u roughly between 300 and 750 MPa.",
            ),
            Param(
                "correlation_factor",
                "Correlation factor β_w for the steel grade, from EN 1993-1-8 (between 0.8 and 1.0). No default: "
                "it depends on the steel grade.",
                symbol="β_w",
                hard_min=0.5,
                hard_max=1.5,
                soft_min=0.8,
                soft_max=1.0,
                range_reason="EN 1993-1-8 gives correlation factors between 0.8 and 1.0.",
            ),
            Param(
                "partial_factor",
                "Partial factor γ_M2 for the resistance of welds.",
                symbol="γ_M2",
                default=1.25,
                default_reason="Value recommended in EN 1993-1-8; the National Annex of the country of use may set "
                "a different value.",
                hard_min=1.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("utilization", "force_per_length / resistance_per_length (when both are given).", "1"),
            Output(
                "resistance_per_length",
                "Design resistance per unit length, f_vw,d · a (when the throat is given).",
                "N/mm",
                "F_w,Rd",
            ),
            Output("required_throat", "Throat needed for the force (when the force is given).", "mm"),
            Output("required_leg_size", "Leg of an equal-leg fillet with that throat, √2 · a.", "mm"),
            Output(
                "minimum_length",
                "Least effective length of a fillet weld that may carry load, for the throat given, or for the throat "
                "needed if none is given.",
                "mm",
                "l_min",
            ),
            Output("design_shear_strength", "f_u / (√3 · β_w · γ_M2).", "MPa", "f_vw,d"),
        ),  # fmt: skip
        formulas=(
            "f_vw,d = f_u / (√3 · β_w · γ_M2)",
            "F_w,Rd = f_vw,d · a",
            "F_w,Ed ≤ F_w,Rd,   a_req = F_w,Ed / f_vw,d",
            "l_min = max(30 mm, 6 · a)",
        ),
        assumptions=(
            "The force per unit length is a design value and is the resultant of all components at that point.",
            "The throat is the effective throat of EN 1993-1-8 (see mechanical/W-01).",
        ),
        limitations=(
            "Static resistance only: no fatigue, and no check of the parent metal.",
            "Edition: the conditions and the range of correlation factors are those of EN 1993-1-8:2005 (clause "
            "4.5.3). EN 1993-1-8:2024 (clause 6.5.3) keeps the same conditions but changes the correlation factor "
            "of S420 and S460, covers steels up to S700 and adds an alternative resistance for S460 and above "
            "that counts the strength of the filler metal. For the 2024 edition use mechanical/W-27.",
            "A fillet weld with an effective length below 30 mm or 6 times its throat, whichever is larger, must not "
            "be designed to carry load (clause 4.5.1(2)). The resistance per unit length does not apply to it. Without "
            "weld_length this is not checked; compare your length with minimum_length.",
            "The minimum throat of 3 mm and the reduction for long joints are in mechanical/W-12.",
        ),
        sources=(EN_1993_1_8_DIRECTIONAL,),
        related=("mechanical/W-03", "mechanical/W-04", "mechanical/W-06", "mechanical/W-12", "mechanical/W-27"),
        formula=_formula,
    )
)
