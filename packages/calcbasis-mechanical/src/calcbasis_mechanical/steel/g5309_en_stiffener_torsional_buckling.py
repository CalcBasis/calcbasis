"""mechanical/G-5309 — EN 1993-1-5 criterion against torsional buckling of open stiffeners."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5309"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_5 = Source(
    title="EN 1993-1-5, Eurocode 3: Design of steel structures — Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="9.2.1(8) (2006 edition with corrigendum AC:2009)",
    note="I_T/I_p ≥ 5.3·f_y/E, with I_p the polar second moment of area of the stiffener alone about the edge fixed "
    "to the plate and I_T its St Venant torsional constant. Method cited; text not reproduced. Checked against "
    "the text of EN 1993-1-5:2006 (BS EN copy with the corrigendum) on 2026-12-18. The section properties of a "
    "flat are elementary geometry.",
)


def flat_properties(width: float, thickness: float) -> tuple[float, float]:
    """(I_T, I_p) of a flat b × t about the middle of its attached edge."""
    return width * thickness**3 / 3.0, width**3 * thickness / 3.0 + width * thickness**3 / 12.0


def _formula(v, ctx):
    b, t = v["outstand"], v["thickness"]
    it, ip = v["torsion_constant"], v["polar_moment"]
    fy, modulus = v["yield_strength"], v["elastic_modulus"]
    required = 5.3 * fy / modulus
    out = {"required_ratio": required}
    if it is not None and ip is not None:
        pass
    elif b is not None and t is not None and it is None and ip is None:
        it, ip = flat_properties(b, t)
        out["limit_width_to_thickness"] = math.sqrt(1.0 / required - 0.25)
        out["width_to_thickness"] = b / t
    else:
        raise CalcError(
            "invalid_value",
            "Give either the outstand and thickness of a flat stiffener, or the torsion constant and the polar "
            "second moment of area of another open section, not a mixture.",
            hint="For a flat enter outstand and thickness only; for a tee, angle or bulb flat enter "
            "torsion_constant and polar_moment only.",
        )
    out["torsion_constant_used"] = it
    out["polar_moment_used"] = ip
    out["ratio"] = it / ip
    out["utilization"] = required / out["ratio"]
    if out["ratio"] < required:
        ctx.warn(
            "torsional_buckling",
            f"I_T/I_p = {out['ratio']:.5f} is below 5.3·f_y/E = {required:.5f}: the stiffener can buckle "
            "torsionally. Use a stockier outstand or a closed stiffener.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="EN 1993-1-5 torsional buckling criterion for open stiffeners",
        version="1.0.0",
        summary=(
            "Criterion of EN 1993-1-5 clause 9.2.1(8) that keeps a stiffener with an open cross-section from "
            "buckling torsionally: I_T/I_p ≥ 5.3·f_y/E. For a flat stiffener the properties are worked out "
            "from its outstand and thickness and the largest permitted width-to-thickness ratio is returned; "
            "for other open sections enter I_T and I_p."
        ),
        keywords=(
            "stiffener torsional buckling",
            "flat stiffener width to thickness limit",
            "EN 1993-1-5 clause 9.2.1",
            "open stiffener tripping",
            "IT over Ip",
            "加劲肋扭转屈曲",
            "板式加劲肋宽厚比",
            "开口加劲肋抗扭要求",
            "欧标加劲肋",
        ),
        inputs=(
            Param("yield_strength", "Yield strength of the stiffener.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="the value of EN 1993-1-1 clause 3.2.6 for structural steel",
                **_POS,
            ),
            Param(
                "outstand",
                "Width of a flat stiffener, from the plate to its free edge.",
                unit="mm",
                symbol="b",
                required=False,
                **_POS,
            ),
            Param("thickness", "Thickness of a flat stiffener.", unit="mm", symbol="t", required=False, **_POS),
            Param(
                "torsion_constant",
                "St Venant torsional constant of the stiffener alone, for sections other than a flat.",
                unit="mm**4",
                symbol="I_T",
                required=False,
                **_POS,
            ),
            Param(
                "polar_moment",
                "Polar second moment of area of the stiffener alone about the edge fixed to the plate, for "
                "sections other than a flat.",
                unit="mm**4",
                symbol="I_p",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("utilization", "Required ratio divided by the ratio provided; it should not exceed 1.0.", "1", "η"),
            Output("ratio", "I_T/I_p of the stiffener.", "1", "I_T/I_p"),
            Output("required_ratio", "5.3·f_y/E.", "1", "(I_T/I_p)_min"),
            Output("width_to_thickness", "b/t of a flat stiffener.", "1", "b/t"),
            Output("limit_width_to_thickness", "Largest b/t of a flat that meets the criterion.", "1", "(b/t)_max"),
            Output("torsion_constant_used", "Torsional constant used.", "mm**4", "I_T", intermediate=True),
            Output("polar_moment_used", "Polar second moment of area used.", "mm**4", "I_p", intermediate=True),
        ),
        formulas=(
            "I_T/I_p ≥ 5.3·f_y/E",
            "I_T = b·t³/3",
            "I_p = b³·t/3 + b·t³/12",
            "(b/t)_max = √(E/(5.3·f_y) − 1/4)",
        ),
        assumptions=(
            "For a flat, I_p is taken about the middle of the edge welded to the plate: b³·t/3 about the "
            "axis along the weld plus b·t³/12 about the mid-plane of the flat.",
            "The largest b/t follows from the criterion with these two properties.",
        ),
        limitations=(
            "Warping stiffness is not counted; clause 9.2.1(9), which allows it for stiffeners with warping "
            "stiffness, is not covered. Closed stiffeners do not need this check.",
        ),
        sources=(EN_1993_1_5,),
        related=("mechanical/G-5305", "mechanical/G-5005", "mechanical/G-1210"),
        formula=_formula,
    )
)
