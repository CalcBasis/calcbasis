"""mechanical/A-1504 — slenderness parameter beta of aluminium plate parts (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EN_NOTE, choice, en1999, need, outside, positive

CALC_ID = "mechanical/A-1504"
RIBS = {"lip": (0.1, None, 0.0), "one_rib": (2.5, "b", 0.5), "two_ribs": (4.5, "b", 0.33)}


def gradient_factor(ratio):
    """eta of (6.4) and (6.5)."""
    return 0.70 + 0.30 * ratio if ratio >= -1.0 else 0.80 / (1.0 - ratio)


def _formula(v, ctx):
    shape, flat = v["shape"], v["width"] / v["thickness"]
    if shape in RIBS:
        deep = need(v, "rib_height", "A part with a lip or ribs") / v["thickness"] - 1.0
        if deep <= 0.0:
            factor = 1.0
            ctx.warn("rib_too_small", "A rib no higher than the part is thick does not help.")
        else:
            size, over, least = RIBS[shape]
            factor = max(least, 1.0 / sqrt(1.0 + size * deep**2 / (flat if over else 1.0)))
        if v["stress_ratio"] < 1.0:
            raise outside(
                CALC_ID, "the rib formulas are for even compression.", "Set stress_ratio to 1, or use shape numerical."
            )
        ctx.warn("check_subparts", "Also classify the strips between the ribs and the ribs themselves.")
    elif shape == "numerical":
        factor = (
            need(v, "critical_stress_plain", "Shape numerical") / need(v, "critical_stress", "Shape numerical")
        ) ** 0.4
    elif shape == "curved":
        radius = need(v, "radius", "A curved part")
        if radius / v["width"] <= 0.1 * flat:
            raise outside(CALC_ID, "the part is curved too deeply.", "The formula needs R/b above 0.1·b/t.")
        if v["stress_ratio"] < 1.0:
            raise outside(CALC_ID, "the formula for curved parts is for even compression.", "Set stress_ratio to 1.")
        factor = 1.0 / sqrt(1.0 + 0.006 * v["width"] ** 4 / (radius * v["thickness"]) ** 2)
    elif shape == "outstand_peak_at_tip":
        factor = 1.0
    else:
        factor = gradient_factor(v["stress_ratio"])
    return {"slenderness_parameter": factor * flat, "factor": factor, "width_ratio": flat}


register(
    Calculation(
        id=CALC_ID,
        name="Slenderness parameter of aluminium plate parts (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Slenderness parameter of a flat, ribbed or slightly curved part of an aluminium section by Eurocode 9, "
            "with the effect of a stress gradient, a lip or ribs."
        ),
        keywords=(
            "slenderness parameter beta aluminium Eurocode 9",
            "eta stress gradient aluminum plate",
            "lip rib stiffened aluminium flange b/t",
            "欧标铝合金 板件宽厚比 参数",
            "EN 1999 加劲肋 卷边 宽厚比",
        ),
        inputs=(
            choice(
                "shape",
                "Shape and support of the part. The peak of the compression in an outstand is at its tip or its root; "
                "ribs and lips are as thick as the part.",
                "internal",
                "outstand_peak_at_tip",
                "outstand_peak_at_root",
                "lip",
                "one_rib",
                "two_ribs",
                "curved",
                "numerical",
            ),
            positive("width", "Flat width of the part; for a curved part the developed width.", "mm", "b"),
            positive("thickness", "Thickness of the part.", "mm", "t"),
            Param(
                "stress_ratio",
                "Stress at the less compressed edge over the largest compression; tension is negative.",
                unit="1",
                symbol="ψ",
                hard_max=1.0,
                default=1.0,
                default_reason="Even compression, on the safe side.",
            ),
            positive(
                "rib_height", "Height of the lip or rib from the inner face of the part.", "mm", "c", required=False
            ),
            positive("radius", "Radius to the middle of the thickness of a curved part.", "mm", "R", required=False),
            positive("critical_stress", "Elastic buckling stress of the ribbed part.", "MPa", "σ_cr", required=False),
            positive(
                "critical_stress_plain",
                "Elastic buckling stress of the same part without ribs.",
                "MPa",
                "σ_cr0",
                required=False,
            ),
        ),
        outputs=(
            Output("slenderness_parameter", "Slenderness parameter.", "1", "β"),
            Output("factor", "Factor on the width-to-thickness ratio.", "1", "η"),
            Output("width_ratio", "Width-to-thickness ratio.", "1", "b/t", intermediate=True),
        ),
        formulas=(
            "β = η·b/t",
            "η = 0.70 + 0.30·ψ for ψ ≥ −1, 0.80/(1 − ψ) for ψ < −1; outstand with peak at tip: η = 1",
            "lip: η = 1/√(1 + 0.1·(c/t − 1)²)",
            "one rib: η = 1/√(1 + 2.5·(c/t − 1)²/(b/t)) ≥ 0.5",
            "two ribs: η = 1/√(1 + 4.5·(c/t − 1)²/(b/t)) ≥ 0.33",
            "curved: η = 1/√(1 + 0.006·b⁴/(R²·t²)); numerical: η = (σ_cr0/σ_cr)^0.4",
        ),
        assumptions=(
            "All edges count as simply supported, even if they are held against rotation.",
            "Two ribs divide the part into three equal strips.",
        ),
        limitations=(
            EN_NOTE,
            "A rib of another shape is replaced by a plain rib of the same thickness as the part and the same second "
            "moment of area about the middle plane of the part.",
            "For round tubes use A-1505.",
        ),
        sources=(en1999("6.1.4.3 and figures 6.1 to 6.4", "Slenderness parameters of flat, ribbed and curved parts."),),
        related=("mechanical/A-1503", "mechanical/A-1605", "mechanical/A-1505"),
        formula=_formula,
    )
)
