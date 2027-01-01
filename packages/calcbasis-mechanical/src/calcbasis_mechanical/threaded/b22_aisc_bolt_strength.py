"""mechanical/B-22 — tensile and shear strength of a bolt to AISC 360, with the combined check."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._aisc import AISC_360_BOLTS, DESIGN_BASIS, available


def _formula(v, ctx):
    basis = v["design_basis"]
    f_u, d, planes = v["bolt_tensile_strength"], v["bolt_diameter"], v["shear_planes"]
    area = math.pi * d * d / 4.0
    f_nt = 0.75 * f_u
    f_nv = (0.450 if v["threads"] == "included" else 0.563) * f_u
    tension = available(f_nt * area, basis)
    shear = available(planes * f_nv * area, basis)
    out = {
        "available_tensile_strength": tension,
        "available_shear_strength": shear,
        "nominal_tensile_stress": f_nt,
        "nominal_shear_stress": f_nv,
        "bolt_area": area,
    }
    ratios = []
    if v["shear_force"] is not None:
        out["shear_utilization"] = v["shear_force"] / shear
        ratios.append(out["shear_utilization"])
    if v["tension_force"] is not None:
        out["tension_utilization"] = v["tension_force"] / tension
        ratios.append(out["tension_utilization"])
    if len(ratios) == 2:
        # Required shear stress per shear plane, then the tensile stress that is left.
        f_rv = v["shear_force"] / (planes * area)
        slope = f_nt / (0.75 * f_nv) if basis == "LRFD" else 2.00 * f_nt / f_nv
        reduced = min(1.3 * f_nt - slope * f_rv, f_nt)
        if reduced <= 0.0:
            out["combined_utilization"] = math.inf
        else:
            out["reduced_tensile_strength"] = available(reduced * area, basis)
            out["combined_utilization"] = v["tension_force"] / out["reduced_tensile_strength"]
        ratios.append(out["combined_utilization"])
    if ratios and max(ratios) > 1.0:
        worst = max(ratios)
        text = "the shear alone uses up the bolt" if math.isinf(worst) else f"the largest utilization is {worst:.2f}"
        ctx.warn("strength_exceeded", f"The bolt does not carry the forces given: {text}.")
    if out.get("combined_utilization") == math.inf:
        del out["combined_utilization"]
    return out


register(
    Calculation(
        id="mechanical/B-22",
        name="Bolt tensile and shear strength (AISC 360)",
        version="1.1.0",
        summary=(
            "Available strength of one bolt in a bearing-type connection to AISC 360: tension and shear from "
            "the bolt's tensile strength and its nominal (unthreaded body) area, in LRFD or ASD, with threads "
            "included in or excluded from the shear plane. With both forces it applies the combined tension "
            "and shear rule. The tensile strength is an input: 120 ksi (830 MPa) for Group 120 bolts such as "
            "ASTM F3125 Grade A325, 150 ksi (1040 MPa) for Group 150 such as Grade A490."
        ),
        keywords=(
            "AISC 360",
            "J3.6",
            "J3.7",
            "A325",
            "A490",
            "F3125",
            "bolt shear strength",
            "bolt tensile strength",
            "LRFD",
            "ASD",
            "threads excluded",
            "threads included",
            "bearing type connection",
            "combined tension and shear",
            "美标螺栓",
            "螺栓抗剪",
            "螺栓抗拉",
        ),  # fmt: skip
        inputs=(
            Param(
                "bolt_diameter",
                "Nominal bolt diameter.",
                unit="mm",
                symbol="d",
                hard_min=3.0,
                hard_max=100.0,
                metric_thread=True,
            ),
            Param(
                "bolt_tensile_strength",
                "Specified minimum tensile strength of the bolt material.",
                unit="MPa",
                symbol="F_u",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=400.0,
                soft_max=1250.0,
                range_reason="Structural bolts lie between about 60 ksi and 180 ksi.",
            ),
            Param(
                "threads",
                "included: threads are not excluded from the shear plane (condition N). excluded: the shear "
                "plane passes through the unthreaded shank (condition X). No default.",
                kind="choice",
                choices=("included", "excluded"),
            ),
            DESIGN_BASIS,
            Param(
                "shear_planes",
                "Number of shear planes through the bolt.",
                symbol="n",
                default=1.0,
                default_reason="Single shear, the lower strength.",
                hard_min=1.0,
                hard_max=6.0,
                whole=True,
            ),
            Param(
                "shear_force",
                "Required shear strength: shear force on the bolt, all shear planes together.",
                unit="N",
                symbol="V",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "tension_force",
                "Required tensile strength: tension in the bolt, including prying.",
                unit="N",
                symbol="T",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("available_tensile_strength", "φ·R_n (LRFD) or R_n/Ω (ASD) in tension.", "N"),
            Output("available_shear_strength", "φ·R_n or R_n/Ω in shear, all shear planes.", "N"),
            Output("shear_utilization", "shear_force / available_shear_strength.", "1"),
            Output("tension_utilization", "tension_force / available_tensile_strength.", "1"),
            Output("reduced_tensile_strength", "Available tensile strength in the presence of the shear given.", "N"),
            Output("combined_utilization", "tension_force / reduced_tensile_strength.", "1"),
            Output("nominal_tensile_stress", "F_nt = 0.75 · F_u.", "MPa", "F_nt", intermediate=True),
            Output(
                "nominal_shear_stress",
                "F_nv = 0.450 · F_u (threads included) or 0.563 · F_u (excluded).",
                "MPa",
                "F_nv",
                intermediate=True,
            ),
            Output("bolt_area", "Nominal unthreaded body area π·d²/4.", "mm**2", "A_b", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "R_n = F_n · A_b,   A_b = π · d² / 4,   φ = 0.75 (LRFD),   Ω = 2.00 (ASD)",
            "F_nt = 0.75 · F_u;   F_nv = 0.450 · F_u (threads included) or 0.563 · F_u (threads excluded)",
            "LRFD: F'_nt = 1.3 · F_nt − F_nt / (φ · F_nv) · f_rv ≤ F_nt;   ASD: F'_nt = 1.3 · F_nt − Ω · F_nt / F_nv · f_rv ≤ F_nt",
            "f_rv = V / (n · A_b)",
        ),
        assumptions=(
            "The strengths use the nominal body area, as AISC does; the reduction for the threads is inside "
            "the factors 0.75, 0.450 and 0.563.",
            "Snug-tight or pretensioned bearing-type connection.",
        ),
        limitations=(
            "Bearing and tearout at the holes are in mechanical/B-23; slip-critical connections in mechanical/B-24.",
            "The reduction of the shear strength for long connections (end-loaded, longer than 38 in) is not applied.",
            "Prying forces must already be in tension_force.",
        ),
        sources=(AISC_360_BOLTS,),
        related=("mechanical/B-19", "mechanical/B-23", "mechanical/B-24"),
        formula=_formula,
    )
)
