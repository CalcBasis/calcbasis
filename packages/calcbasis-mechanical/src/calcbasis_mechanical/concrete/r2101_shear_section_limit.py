"""mechanical/R-2101 — Least section of a beam for shear (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    BOTTOM_FLANGE,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    TOP_FLANGE,
    crushing,
    flanges,
    gb50010,
    section_factor,
    web_factor,
)

CALC_ID = "mechanical/R-2101"


def _formula(v, ctx):
    if v["effective_depth"] >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    grade, b, h, h0 = v["concrete"], v["width"], v["height"], v["effective_depth"]
    wide, thick, _, low_thick = flanges(v, CALC_ID)
    if thick >= h0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the flange reaches below the tension bars.",
            hint="Check flange_height and effective_depth.",
        )
    raised = v["raised_limit"] == "yes"
    if raised and thick == 0.0 and low_thick == 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the factor of 0.3 is only for simply supported T- and I-beams.",
            hint="Leave raised_limit out for a rectangle.",
        )
    web, _ = section_factor(h0, thick, low_thick, h, b)
    unit = crushing(grade) * CONCRETE[grade][0] * h0 / 1000.0
    most = 0.30 if raised else 0.25

    def limit(width):
        return web_factor(web / width, most) * unit * width

    result = {
        "shear_limit": limit(b),
        "web_height": web,
        "web_ratio": web / b,
        "section_factor": web_factor(web / b, most),
        "crushing_factor": crushing(grade),
    }
    if v["shear"] is not None:
        force = v["shear"]
        low, high = 0.0, force / (0.20 * unit)
        for _ in range(100 if force > 0.0 else 0):
            middle = 0.5 * (low + high)
            low, high = (middle, high) if limit(middle) < force else (low, middle)
        result.update({"utilization": 100.0 * force / limit(b), "least_width": high})
        if force > limit(b) * (1.0 + 1e-9):
            ctx.warn(
                "section_too_small",
                "The web crushes before the stirrups yield. More stirrups do not help; make the beam wider or deeper or use stronger concrete.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Least section of a beam for shear (GB/T 50010)",
        version="1.0.1",
        summary="Largest shear force that the section of a concrete beam allows, whatever its stirrups are, and the least width for a given force, to GB/T 50010, 6.3.1.",
        keywords=(
            "shear",
            "section limit",
            "web crushing",
            "maximum shear",
            "beam width",
            "受剪截面限制条件",
            "截面尺寸",
            "斜压破坏",
            "剪压比",
            "最大剪力",
            "梁截面够不够",
            "GB 50010",
        ),
        inputs=(
            positive("width", "Width of the beam, or of its web.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_0"
            ),
            CONCRETE_GRADE,
            not_negative("shear", "Largest design shear force.", "kN", "V", False),
            *TOP_FLANGE,
            *BOTTOM_FLANGE,
            Param(
                "raised_limit",
                "yes: factor 0.3 in place of 0.25 for a simply supported T- or I-beam, where experience backs it (note 1).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the normal factor",
            ),
        ),
        outputs=(
            Output("shear_limit", "Largest shear force for this section.", "kN", "V_max"),
            Output("utilization", "Shear force over this limit.", "percent", "η"),
            Output("least_width", "Least width of the web for the shear force, at the same depth.", "mm", "b_min"),
            Output("web_height", "Height of the web.", "mm", "h_w"),
            Output("web_ratio", "Height over width of the web.", "1", "r_w"),
            Output("section_factor", "Factor from this ratio.", "1", "k_s"),
            Output("crushing_factor", "Factor for strong concrete.", "1", "β_c"),
        ),
        formulas=(
            "V_max = k_s·β_c·f_c·b·h_0, η = V/V_max",
            "r_w = h_w/b, h_w = h_0 − h'_f; with a tension flange h − h'_f − h_f",
            "k_s = 0.25 for r_w ≤ 4, 0.20 for r_w ≥ 6, linear between; 0.30 in place of 0.25 where note 1 holds",
            "β_c = 1.0 up to C50, 0.8 for C80, linear between",
            "V_max(b_min) = V",
        ),
        assumptions=("The shear force is the largest one along the beam, at the face of the support.",),
        limitations=(
            SCOPE,
            "This is only the upper limit. The stirrups follow with R-2102.",
            "Beams with torsion as well need R-2201.",
            "For an earthquake 11.3.3 has a lower limit.",
            "A beam with a sloped tension side may go a little further (note 2).",
        ),
        sources=(gb50010("6.3.1", "Limit for the section and height of the web."),),
        related=(
            "mechanical/R-2102",
            "mechanical/R-2201",
            "mechanical/C-1406",
        ),
        formula=_formula,
    )
)
