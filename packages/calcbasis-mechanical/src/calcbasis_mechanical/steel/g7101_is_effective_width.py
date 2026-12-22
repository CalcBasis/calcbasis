"""mechanical/G-7101 — effective width and allowable stress of flat cold-formed elements, IS 801:1975."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._is801 import (
    KSC,
    LIMITS,
    POS,
    SP_6_5,
    effective_ratio,
    is_801,
    refuse,
    unstiffened_stress,
    width_limit,
    yield_param,
)

CALC_ID = "mechanical/G-7101"
OPEN = ("unstiffened", "angle_strut")


def _formula(v, ctx):
    kind, t = v["element"], v["thickness"]
    ratio, fy = v["flat_width"] / t, v["yield_strength"] / KSC
    if ratio > LIMITS[kind]:
        raise refuse(
            CALC_ID,
            "out_of_scope",
            f"w/t = {ratio:.1f} is above the limit {LIMITS[kind]:.0f} of 5.2.3 for this element.",
            "Use a thicker sheet or add a stiffener.",
        )
    basic = 0.6 * fy
    allowed = unstiffened_stress(ratio, fy, kind == "angle_strut") if kind in OPEN else basic
    stress = allowed if v["stress"] is None else v["stress"] / KSC
    if stress > fy:
        raise refuse(CALC_ID, "invalid_input", "the stress is above the yield point.", "Check the stress and its unit.")
    if stress > allowed * (1.0 + 1e-9):
        ctx.warn("stress_exceeded", f"The stress is above the allowable stress of {allowed * KSC:.1f} MPa.")
    out = {"allowable_stress": allowed * KSC, "stress_used": stress * KSC, "flat_width_ratio": ratio}
    if kind in OPEN:
        effective = ratio
        if ratio > 30.0:
            ctx.warn("visible_distortion", "Unstiffened elements with w/t above about 30 may distort visibly (6.2).")
    else:
        tube, deflection = kind == "closed_tube", v["purpose"] == "deflection"
        effective = effective_ratio(ratio, stress, tube, deflection)
        out["ratio_limit"] = width_limit(stress, tube, deflection)
        if kind in ("sub_element", "other_edge", "lip_edge") and ratio > 60.0:
            effective -= 0.10 * (ratio - 60.0)
            if effective <= 0.0:
                raise refuse(
                    CALC_ID,
                    "out_of_scope",
                    "the reduction of 5.2.1.2 leaves no effective width.",
                    "Use more stiffeners or a thicker sheet.",
                )
        if ratio > 250.0:
            ctx.warn("visible_distortion", "Stiffened elements with w/t above about 250 may deform visibly (5.2.3).")
    return out | {
        "effective_width": effective * t,
        "effective_fraction": effective / ratio,
        "removed_width": (ratio - effective) * t,
        "utilization": stress / allowed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective width of cold-formed elements (IS 801)",
        version="1.0.0",
        summary=(
            "Effective design width of a stiffened compression element and allowable stress of an unstiffened one by the "
            "Indian standard IS 801:1975, which follows the 1968 AISI specification. Allowable stress design."
        ),
        keywords=(
            "IS 801",
            "cold-formed steel effective width",
            "effective design width light gauge steel",
            "flat-width ratio w/t limit",
            "unstiffened element allowable compression stress",
            "AISI 1968 effective width",
            "Winter effective width allowable stress",
            "冷弯薄壁型钢 有效宽度",
            "IS 801 有效宽度",
            "宽厚比 加劲板件 未加劲板件",
        ),
        inputs=(
            Param(
                "element",
                "stiffened: both edges on webs or other stiffened elements. closed_tube: flange of a square or "
                "rectangular tube. sub_element: strip between intermediate stiffeners. lip_edge and other_edge: one edge "
                "on a web, the other with a simple lip or another stiffener. unstiffened: one free edge. angle_strut: "
                "leg of an angle strut.",
                kind="choice",
                choices=tuple(LIMITS),
            ),
            Param("flat_width", "Flat width between the bend radii.", unit="mm", symbol="w", **POS),
            Param("thickness", "Base steel thickness without coating.", unit="mm", symbol="t", **POS),
            yield_param(),
            Param(
                "stress",
                "Compressive stress in the element, found with the effective section. Left out, the allowable stress is "
                "used. Where the one-third increase for wind or earthquake is used, enter 0.75 times the stress.",
                unit="MPa",
                symbol="f",
                required=False,
                **POS,
            ),
            Param(
                "purpose",
                "load for strength, deflection for stiffness.",
                kind="choice",
                choices=("load", "deflection"),
                default="load",
                default_reason="The smaller width, for strength.",
            ),
        ),
        outputs=(
            Output("effective_width", "Effective design width.", "mm", "b"),
            Output("allowable_stress", "Allowable compressive stress of the element.", "MPa", "F_c"),
            Output("utilization", "Stress over allowable stress.", "1", "U"),
            Output("effective_fraction", "Effective width over flat width.", "1", "b/w"),
            Output("removed_width", "Width taken out at the middle of a stiffened element.", "mm", "w − b"),
            Output("flat_width_ratio", "Flat-width ratio.", "1", "w/t", intermediate=True),
            Output(
                "ratio_limit", "Ratio up to which the element is fully effective.", "1", "w/t,lim", intermediate=True
            ),
            Output("stress_used", "Stress used for the width.", "MPa", "f_u", intermediate=True),
        ),
        formulas=(
            "b/t = (2120/√f)·[1 − 465/((w/t)·√f)]",
            "b/t = (2710/√f)·[1 − 600/((w/t)·√f)]",
            "b_e/t = b/t − 0.10·(w/t − 60)",
            "F_c = F_y·[0.767 − 3.15×10⁻⁴·(w/t)·√F_y]",
            "F_c = 562000/(w/t)²",
        ),
        assumptions=(
            "The constants in the formulas take stresses in kgf/cm²; the calculation converts them.",
            "The first two width formulas are for strength and for deflection. Tubes use 420 and 545 in place of 465 and "
            "600.",
            "The width taken out lies symmetrically about the middle of a stiffened element.",
        ),
        limitations=(
            "The stress depends on the effective section, so the section needs a few rounds until both agree.",
            "Edge and intermediate stiffeners must meet 5.2.2; see mechanical/G-7102.",
            "Shear lag in short spans (5.2.5) and flange curling (5.2.3) are not covered.",
            "This is the allowable stress method of 1975, not the current AISI S100 or IS 800.",
        ),
        sources=(is_801("5.2.1, 5.2.3, 6.1, 6.2"), SP_6_5),
        related=("mechanical/G-7102", "mechanical/G-7103", "mechanical/G-7104"),
        formula=_formula,
    )
)
