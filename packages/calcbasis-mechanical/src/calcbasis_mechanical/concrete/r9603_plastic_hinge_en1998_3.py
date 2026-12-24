"""mechanical/R-9603 — Plastic hinge length and ultimate rotation (EN 1998-3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    en1992,
)
from ._existing_en import (
    CONFIDENCE,
    ELEMENT,
    HOOPS,
    KNOWLEDGE,
    MEAN_CONCRETE,
    MEAN_STEEL,
    SCOPE_EXISTING,
    confinement,
    en1998_3,
    yield_rotation,
)

CALC_ID = "mechanical/R-9603"


def _formula(v, ctx):
    cyclic = v["model"] == "cyclic"
    fc = v["concrete_strength"] / CONFIDENCE[v["knowledge"]]
    fy = v["yield_strength"] / CONFIDENCE[v["knowledge"]]
    fyw = v["hoop_strength"] / CONFIDENCE[v["knowledge"]]
    height, span, bar = v["height"], v["shear_span"] * 1000.0, v["bar_diameter"]
    if v["compression_cover"] >= v["effective_depth"] or v["effective_depth"] >= height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: compression_cover, effective_depth and height must grow in this order.",
            hint="All three start at the compressed edge.",
        )
    alpha, ratio = confinement(v, v["width"], CALC_ID)
    side = alpha * ratio * fyw
    if cyclic:
        strong = fc * (1.0 + 3.7 * (side / fc) ** 0.86)
        peak = 0.002 * (1.0 + 5.0 * (strong / fc - 1.0))
        crush = 0.004 + 0.5 * side / strong
        hinge = span / 30.0 + 0.2 * height + 0.11 * bar * fy / math.sqrt(fc)
    else:
        strong = fc + 5.0 * side if side <= 0.05 * fc else 1.125 * fc + 2.5 * side
        peak = 0.002 * (strong / fc) ** 2
        crush = 0.0035 + 0.2 * side / fc
        hinge = 0.1 * span + 0.17 * height + 0.24 * bar * fy / math.sqrt(fc)
    lever = v["effective_depth"] - v["compression_cover"]
    shift = lever if v["shear_cracks"] == "yes" else 0.0
    bend, slide, slip = yield_rotation(False, v["yield_curvature"] / 1000.0, span, shift, height, bar, fy, fc)
    first = bend + slide + slip
    result = {
        "confinement_factor": alpha,
        "confined_strength": strong,
        "peak_strain": 1000.0 * peak,
        "crushing_strain": 1000.0 * crush,
        "steel_strain": {"A": 25.0, "B": 50.0, "C": 60.0}[v["steel_class"]],
        "hinge_length": hinge,
        "yield_rotation": first,
    }
    if hinge > span:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the hinge would be longer than the shear span.",
            hint="Check shear_span, which is in m.",
        )
    if v["ultimate_curvature"] is not None:
        if v["ultimate_curvature"] <= v["yield_curvature"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: ultimate_curvature must be above yield_curvature.",
                hint="Work it out with the strains of this page.",
            )
        factor = 1.0 if v["element"] == "secondary" else 1.7 if cyclic else 2.0
        extra = (v["ultimate_curvature"] - v["yield_curvature"]) / 1000.0 * hinge * (1.0 - 0.5 * hinge / span)
        last = (first + extra) / factor
        result |= {"mean_rotation": first + extra, "collapse_rotation": last, "damage_rotation": 0.75 * last}
        if last < first:
            ctx.warn(
                "below_yield",
                "With its factor the rotation near collapse is below the rotation at yield. Treat the member as brittle.",
            )
        if v["rotation_demand"] is not None:
            result["utilization"] = 100.0 * v["rotation_demand"] / last
    elif v["rotation_demand"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: rotation_demand needs ultimate_curvature.",
            hint="First find the ultimate curvature with the strains of this page.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Plastic hinge length and ultimate rotation (EN 1998-3)",
        version="1.0.0",
        summary="Length of the plastic hinge at the end of a concrete member, the strains for the ultimate curvature, and the rotation at yield, at significant damage and near collapse, to EN 1998-3, A.3.2.2.",
        keywords=(
            "plastic hinge",
            "plastic hinge length",
            "chord rotation",
            "ultimate curvature",
            "confined concrete",
            "pushover",
            "existing building",
            "EN 1998-3",
            "Eurocode 8",
            "欧标",
            "塑性铰",
            "塑性铰长度",
            "极限转角",
            "弦转角",
            "极限曲率",
        ),
        inputs=(
            ELEMENT,
            Param(
                "model",
                "cyclic: the model (A.6) to (A.8). en1992: the model of 3.1.9 of EN 1992-1-1.",
                kind="choice",
                choices=("cyclic", "en1992"),
                default="cyclic",
                default_reason="EN 1998-3 calls it the better one for earthquakes",
            ),
            KNOWLEDGE,
            MEAN_CONCRETE,
            MEAN_STEEL,
            Param("steel_class", "Ductility class of the long bars.", kind="choice", choices=("A", "B", "C")),
            positive(
                "shear_span",
                "Shear span: moment over shear at the end of the member. Half the length for a column in a frame.",
                "m",
                "L_V",
            ),
            positive("height", "Height of the section in the plane of bending.", "mm", "h"),
            positive("width", "Width of the section.", "mm", "b"),
            positive("effective_depth", "Depth of the bars in tension.", "mm", "d"),
            positive("compression_cover", "Depth of the bars in compression.", "mm", "d'"),
            positive("bar_diameter", "Mean diameter of the long bars in tension.", "mm", "d_bL"),
            *HOOPS,
            Param(
                "shear_cracks",
                "yes: shear cracks form before the long bars yield, that is M_y is above L_V times the shear strength without links.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="common in old members; it gives a larger rotation at yield",
            ),
            positive("yield_curvature", "Curvature of the end section when the bars yield.", "1/m", "φ_y"),
            positive(
                "ultimate_curvature",
                "Ultimate curvature of the end section, from a section analysis with the strains of this page.",
                "1/m",
                "φ_u",
                False,
            ),
            not_negative(
                "rotation_demand",
                "Chord rotation from the earthquake, to compare with the limit near collapse.",
                "rad",
                "θ_E",
                False,
            ),
        ),
        outputs=(
            Output("confinement_factor", "Share of the core that the links hold.", "1", "α"),
            Output("confined_strength", "Strength of the held concrete.", "MPa", "f_cc"),
            Output("peak_strain", "Strain at this strength.", "mm/m", "ε_cc"),
            Output("crushing_strain", "Largest strain of the held concrete.", "mm/m", "ε_cu"),
            Output("steel_strain", "Largest strain of the bars to use.", "mm/m", "ε_su"),
            Output("hinge_length", "Length of the plastic hinge.", "mm", "L_pl"),
            Output("yield_rotation", "Chord rotation at yield.", "rad", "θ_y"),
            Output("mean_rotation", "Mean value of the ultimate chord rotation.", "rad", "θ_m"),
            Output("collapse_rotation", "Limit for the near collapse state.", "rad", "θ_u"),
            Output("damage_rotation", "Limit for the significant damage state.", "rad", "θ_SD"),
            Output("utilization", "Demand over the limit near collapse.", "percent", "η"),
        ),
        formulas=(
            "f_c = f_cm/CF, f_y = f_ym/CF, f_yw = f_ywm/CF, CF = 1.35, 1.20 or 1.00",
            "α = [1 − s_h/(2·b_0)]·[1 − s_h/(2·h_0)]·[1 − Σb_i²/(6·h_0·b_0)], σ_2 = α·A_sx·f_yw/(b·s_h)",
            "cyclic: f_cc = f_c·[1 + 3.7·(σ_2/f_c)^0.86], ε_cc = 0.002·[1 + 5·(f_cc/f_c − 1)], ε_cu = 0.004 + 0.5·σ_2/f_cc",
            "cyclic: L_pl = L_V/30 + 0.2·h + 0.11·d_bL·f_y/√f_c",
            "EN 1992-1-1: f_cc = f_c + 5·σ_2 or 1.125·f_c + 2.5·σ_2, ε_cc = 0.002·(f_cc/f_c)², ε_cu = 0.0035 + 0.2·σ_2/f_c",
            "EN 1992-1-1: L_pl = 0.1·L_V + 0.17·h + 0.24·d_bL·f_y/√f_c",
            "θ_y = φ_y·(L_V + a_V·z)/3 + 0.0014·(1 + 1.5·h/L_V) + φ_y·d_bL·f_y/(8·√f_c), z = d − d'",
            "θ_m = θ_y + (φ_u − φ_y)·L_pl·(1 − 0.5·L_pl/L_V)",
            "θ_u = θ_m/γ_el, γ_el = 1.0 (secondary), 1.7 (cyclic), 2.0 (EN 1992-1-1)",
            "θ_SD = 0.75·θ_u",
        ),
        assumptions=(
            "The curvatures come from a section analysis with the mean strengths over the confidence factor. After the cover has fallen off, only the core counts for the ultimate curvature.",
            "The strains 0.002 and 0.0035 are those of concrete up to C50/60.",
        ),
        limitations=(
            SCOPE_EXISTING,
            "For members with links made for earthquakes and with deformed bars that are not lapped near the end. For other members use the page for chord rotations by the empirical rule.",
            "For beams and columns with a rectangular section. Walls have another rotation at yield.",
        ),
        sources=(
            en1998_3(
                "A.3.2.2 (6) to (9), A.3.2.3, A.3.2.4, Expressions (A.2), (A.4) to (A.10b), Table 3.1",
                "Hinge length, strains and rotations.",
            ),
            en1992("3.1.9 and Table C.1", "Confined concrete and strains of the bars."),
        ),
        related=(
            "mechanical/R-8705",
            "mechanical/R-9605",
            "mechanical/R-1009",
            "mechanical/R-9601",
        ),
        formula=_formula,
    )
)
