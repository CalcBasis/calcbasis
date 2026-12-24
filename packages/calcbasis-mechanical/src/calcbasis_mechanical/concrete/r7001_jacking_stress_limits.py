"""mechanical/R-7001 — Largest stress at the jack for prestressing steel (GB/T 50010)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ._prestress import (
    SCOPE,
    gb50010,
    gb50666,
)

CALC_ID = "mechanical/R-7001"
# largest share, smallest share, largest share on site
LIMITS = {"strand_wire": (0.75, 0.40, 0.80), "medium_wire": (0.70, 0.40, 0.75), "threaded_bar": (0.85, 0.50, 0.90)}


def _formula(v, ctx):
    top, least, site = LIMITS[v["tendon"]]
    if v["raised"] == "yes":
        top += 0.05
    strength = v["strength"]
    result = {
        "stress_limit": top * strength,
        "least_stress": least * strength,
        "site_limit": site * strength,
    }
    area = v["tendon_area"]
    if area is not None:
        result["force_limit"] = top * strength * area / 1e3
    stress = v["control_stress"]
    if stress is not None:
        result["stress_ratio"] = stress / strength
        result["utilization"] = 100.0 * stress / (top * strength)
        if area is not None:
            result["jacking_force"] = stress * area / 1e3
        if stress > site * strength * (1.0 + 1e-9):
            ctx.warn(
                "above_site_limit", "The stress is above the limit for work on site, so the steel may yield or break."
            )
        elif stress > top * strength * (1.0 + 1e-9):
            ctx.warn(
                "above_design_limit",
                "The stress is above the design limit. On site it is only allowed to make up for losses.",
            )
        elif stress < least * strength * (1.0 - 1e-9):
            ctx.warn(
                "stress_too_low",
                "The stress is below the smallest one. Too little prestress would be left after the losses.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Largest stress at the jack for prestressing steel (GB/T 50010)",
        version="1.0.0",
        summary="Largest and smallest control stress of tendons to GB/T 50010, 10.1.3, the higher limit on site to GB 50666, 6.4.4, and the jacking force.",
        keywords=(
            "jacking stress",
            "control stress",
            "prestressing force",
            "strand",
            "threaded bar",
            "GB/T 50010",
            "张拉控制应力",
            "预应力筋",
            "张拉力",
            "钢绞线",
        ),
        inputs=(
            Param(
                "tendon",
                "strand_wire: strands and stress-relieved wires. medium_wire: wires of medium strength. threaded_bar: threaded bars.",
                kind="choice",
                choices=("strand_wire", "medium_wire", "threaded_bar"),
            ),
            positive(
                "strength",
                "Characteristic strength: the tensile strength f_ptk of strands and wires, the yield strength f_pyk of threaded bars.",
                "MPa",
                "f_k",
            ),
            Param(
                "raised",
                "yes: the tendon lies in the zone that is pressed in service and only helps against cracks during construction, or the higher stress makes up for a part of the losses.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the normal limit",
            ),
            positive("tendon_area", "Area of the tendon.", "mm**2", "A_p", False),
            positive("control_stress", "Your stress at the jack, to compare with the limits.", "MPa", "σ_con", False),
        ),
        outputs=(
            Output("stress_limit", "Largest stress at the jack.", "MPa", "σ_max"),
            Output("least_stress", "Smallest stress at the jack.", "MPa", "σ_min"),
            Output("site_limit", "Largest stress if the stress is raised on site.", "MPa", "σ_site"),
            Output("force_limit", "Largest force at the jack.", "kN", "P_max"),
            Output("jacking_force", "Force at the jack for your stress.", "kN", "P_con"),
            Output("stress_ratio", "Your stress over the characteristic strength.", "1", "r"),
            Output("utilization", "Your stress over the largest one.", "percent", "η"),
        ),
        formulas=(
            "σ_max = 0.75·f_k (strands, wires), 0.70·f_k (medium wires), 0.85·f_k (threaded bars), plus 0.05·f_k if raised",
            "σ_min = 0.40·f_k, or 0.50·f_k for threaded bars",
            "σ_site = 0.80·f_k, 0.75·f_k, 0.90·f_k in the same order",
            "P_max = σ_max·A_p, P_con = σ_con·A_p",
            "r = σ_con/f_k, η = σ_con/σ_max",
        ),
        assumptions=(
            "The stress is the one in the tendon behind the anchor. Friction in the jack and in the mouth of the anchor comes on top.",
        ),
        limitations=(
            SCOPE,
            "The concrete must have at least 75 % of its design grade when the tendons are stressed (10.1.4). Its local strength at the anchors needs its own check.",
            "For the smallest stress of threaded bars the standard says 'should', for the others it says 'must'.",
        ),
        sources=(
            gb50010("10.1.3", "Limits of the control stress."),
            gb50666("6.4.4", "Limits when the stress is raised on site."),
        ),
        related=(
            "mechanical/R-7003",
            "mechanical/R-7004",
            "mechanical/R-7007",
        ),
        formula=_formula,
    )
)
