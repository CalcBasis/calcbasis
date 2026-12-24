"""mechanical/R-5204 — Lower the moments of an overloaded coupling beam (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    crushing,
    jgj3,
)
from ._wall import GAMMA, SCOPE_WALL, coupling_limit

CALC_ID = "mechanical/R-5204"
RAISE = {"one": 1.3, "two": 1.2, "three": 1.1, "four": 1.0}


def _formula(v, ctx):
    b, h, h0, span = v["width"], v["height"], v["effective_depth"], v["clear_span"]
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    slender = span / h
    raise_ = RAISE[v["seismic_grade"]]
    limit = (
        coupling_limit(slender, True) * crushing(v["concrete"]) * CONCRETE[v["concrete"]][0] * b * h0 / GAMMA / 1000.0
    )
    left = limit - v["gravity_shear"]
    if left <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the shear force from gravity alone is above the limit of the section.",
            hint="Use a wider beam or stronger concrete.",
        )
    moments = v["moments"]
    shear = raise_ * moments * 1000.0 / span + v["gravity_shear"]
    most = left * span / 1000.0 / raise_
    factor = min(1.0, most / moments)
    elastic = v["elastic_moments"] if v["elastic_moments"] is not None else moments
    share = 0.8 if v["intensity"] == "6_7" else 0.5
    floor = max(share * elastic, v["wind_moments"])
    lowered = factor * moments
    if factor < 1.0 and lowered < floor * (1.0 - 1e-9):
        ctx.warn(
            "lowered_too_far",
            "The moments would fall below the least value of the commentary to 7.2.26. Use a lower beam or stronger concrete, or analyse the walls a second time without this beam.",
        )
    if factor == 1.0:
        ctx.warn("no_change_needed", "The shear force is already below the limit. The moments can stay.")
    return {
        "reduction_factor": factor,
        "lowered_moments": lowered,
        "lowered_shear": raise_ * lowered * 1000.0 / span + v["gravity_shear"],
        "least_moments": floor,
        "utilization": 100.0 * floor / most,
        "first_shear": shear,
        "section_limit": limit,
        "span_ratio": slender,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Lower the moments of an overloaded coupling beam (JGJ 3)",
        version="1.0.0",
        summary="How far the end moments of a coupling beam must be lowered so that its shear force stays below the limit of the section, and whether JGJ 3, 7.2.26, allows it.",
        keywords=(
            "coupling beam",
            "moment redistribution",
            "shear limit",
            "overloaded coupling beam",
            "earthquake",
            "JGJ 3",
            "连梁",
            "连梁超限",
            "弯矩调幅",
            "塑性调幅",
            "剪力墙",
        ),
        inputs=(
            positive(
                "moments",
                "Sum of the design moments at both ends that act in the same turning direction, from the combination with an earthquake.",
                "kN*m",
                "M_b",
            ),
            not_negative(
                "elastic_moments",
                "The same sum from an analysis with the full stiffness of the coupling beams. Left out, moments counts as such.",
                "kN*m",
                "M_e",
                False,
            ),
            zero("wind_moments", "The same sum from wind alone.", "kN*m", "M_w", "wind does not govern"),
            zero(
                "gravity_shear",
                "Shear force from gravity loads on the beam as simply supported.",
                "kN",
                "V_Gb",
                "no load on the beam itself",
            ),
            Param(
                "seismic_grade",
                "Seismic grade of the wall, one is the strictest.",
                kind="choice",
                choices=("one", "two", "three", "four"),
            ),
            Param("intensity", "6_7: intensity 6 or 7. 8_9: intensity 8 or 9.", kind="choice", choices=("6_7", "8_9")),
            positive("clear_span", "Clear span of the beam.", "mm", "l_n"),
            positive("width", "Width of the beam.", "mm", "b_b"),
            positive("height", "Height of the beam.", "mm", "h_b"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_b0"
            ),
            CONCRETE_GRADE,
        ),
        outputs=(
            Output("reduction_factor", "Factor on the end moments that the section limit asks for.", "1", "ψ"),
            Output("lowered_moments", "Sum of the end moments after this.", "kN*m", "M_1"),
            Output("lowered_shear", "Design shear force after this.", "kN", "V_1"),
            Output("least_moments", "Least sum of the end moments that must stay.", "kN*m", "M_min"),
            Output(
                "utilization",
                "Least sum over the largest sum that the section allows. Above 100 the section is too small.",
                "percent",
                "η",
            ),
            Output("first_shear", "Design shear force before.", "kN", "V_b"),
            Output("section_limit", "Largest shear force of the section.", "kN", "V_max"),
            Output("span_ratio", "Clear span over the height.", "1", "r_l"),
        ),
        formulas=(
            "V_b = η_vb·M_b/l_n + V_Gb, η_vb = 1.3, 1.2, 1.1, 1.0 for grade one to four",
            "V_max = k·β_c·f_c·b_b·h_b0/γ_RE, k = 0.20 for r_l > 2.5, else 0.15, γ_RE = 0.85",
            "M_u = (V_max − V_Gb)·l_n/η_vb",
            "ψ = min(1, M_u/M_b)",
            "M_1 = ψ·M_b, V_1 = η_vb·M_1/l_n + V_Gb",
            "M_min = max(0.8·M_e, M_w) for intensity 6 and 7, max(0.5·M_e, M_w) for 8 and 9",
            "η = M_min/M_u, r_l = l_n/h_b",
        ),
        assumptions=(
            "The bars of the beam follow the lowered moments, so that the beam yields in bending before it fails in shear.",
        ),
        limitations=(
            SCOPE_WALL,
            "The least shares of 0.8 and 0.5 come from the commentary and count as a guide.",
            "If the analysis already used a lower stiffness of the coupling beams, enter elastic_moments, or the moments are lowered twice.",
            "The other coupling beams and the walls take over what this beam gives up. Raise their moments.",
            "For grade one at intensity 9 the shear force follows from the real bars, see R-5201.",
        ),
        sources=(
            jgj3("7.2.26", "What to do with coupling beams above the limit."),
            jgj3("7.2.21 and 7.2.22", "Design shear force and section limit."),
        ),
        related=(
            "mechanical/R-5201",
            "mechanical/R-5202",
            "mechanical/R-5205",
        ),
        formula=_formula,
    )
)
