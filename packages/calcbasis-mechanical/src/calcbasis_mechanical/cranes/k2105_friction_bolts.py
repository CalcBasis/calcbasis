"""mechanical/K-2105 — friction grip bolts of crane structures by IS 807."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, INDIAN, is807, positive

CALC_ID = "mechanical/K-2105"
SAFETY = {"I": 1.5, "II": 1.33, "III": 1.1}


def _formula(v, ctx):
    limit = v["elastic_limit"]
    share = 0.8 if v["thread_measures"] == "yes" else 0.7
    clamp = share * limit * v["stress_area"] / 1000.0
    friction = 0.30
    if v["surface"] == "special":
        friction = 0.55 if v["steel"] == "St52" else 0.50
    safety = SAFETY[v["load_case"]]
    surface = friction * clamp / safety
    bolt = v["friction_surfaces"] * surface
    result = {
        "clamping_force": clamp,
        "torque": 1.1 * v["torque_coefficient"] * v["diameter"] / 1000.0 * clamp * 1000.0,
        "friction_coefficient": friction,
        "safety_factor": safety,
        "force_per_surface": surface,
        "force_per_bolt": bolt,
    }
    if v["joint_force"] is not None:
        needed = v["joint_force"] / bolt
        result["bolts_needed"] = float(math.ceil(needed - 1e-9))
        if v["bolts"] is not None:
            result["utilization"] = 100.0 * needed / v["bolts"]
            if needed > v["bolts"] * (1.0 + 1e-9):
                ctx.warn("joint_slips", "The joint force is above the friction force of the bolts.")
    if v["tensile_strength"] is not None:
        per_mm2 = limit / GRAVITY
        ratio = 1.15 if per_mm2 < 70.0 else 1.12 if per_mm2 <= 85.0 else 1.10
        result["least_strength"] = ratio * limit
        if v["tensile_strength"] < ratio * limit:
            ctx.warn(
                "bolt_too_brittle", "The tensile strength is too close to the elastic limit for table 33 of IS 807."
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crane friction grip bolts (IS 807)",
        version="1.0.0",
        summary="Clamping force, tightening torque and friction force of high strength bolts in crane structures by annex A of IS 807, with the number of bolts for a joint.",
        keywords=(
            "crane high strength bolt",
            "friction grip bolt crane",
            "IS 807 bolted joint",
            "bolt tightening torque crane",
            "起重机 高强度螺栓",
            "摩擦型连接 起重机",
            "螺栓 拧紧力矩 预紧力",
        ),
        inputs=(
            positive("diameter", "Nominal diameter of the bolt.", "mm", "d", metric_thread=True),
            positive("stress_area", "Tensile stress area of the bolt.", "mm**2", "A_s"),
            positive("elastic_limit", "Elastic limit (0.2 %) of the bolt steel.", "MPa", "σ_E"),
            Param(
                "thread_measures",
                "Are special measures taken against stripping of the threads?",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="the lower clamping force",
            ),
            Param(
                "surface",
                "Contact surfaces: normal (degreased and brushed) or special (flame cleaned, shot or sand blasted).",
                kind="choice",
                choices=("normal", "special"),
                default="normal",
                default_reason="the lower friction",
            ),
            Param(
                "steel",
                "Steel of the joined parts.",
                kind="choice",
                choices=("St37", "St42", "St52"),
            ),
            Param(
                "load_case",
                "Loading case of the crane: I normal work without wind, II with wind, III exceptional loads.",
                kind="choice",
                choices=("I", "II", "III"),
            ),
            Param(
                "friction_surfaces",
                "Effective friction surfaces of one bolt: 1, 2 or 3.",
                symbol="m",
                default=1.0,
                default_reason="two plates",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive(
                "torque_coefficient",
                "Torque coefficient of thread and nut.",
                None,
                "C",
                required=False,
                default=0.18,
                default_reason="metric bolts in IS 807",
            ),
            positive("joint_force", "Force in the plane of the joint.", "kN", "N", required=False),
            Param("bolts", "Number of bolts that share this force.", symbol="n", required=False, hard_min=1.0),
            positive(
                "tensile_strength", "Tensile strength of the bolt steel, to check it.", "MPa", "σ_R", required=False
            ),
        ),
        outputs=(
            Output("clamping_force", "Clamping force of one bolt.", "kN", "F"),
            Output("torque", "Tightening torque.", "N*m", "P_t"),
            Output("friction_coefficient", "Friction coefficient.", "1", "μ"),
            Output("safety_factor", "Safety factor against slip.", "1", "ν"),
            Output("force_per_surface", "Allowable force of one bolt and one friction surface.", "kN", "T_1"),
            Output("force_per_bolt", "Allowable force of one bolt.", "kN", "T"),
            Output("bolts_needed", "Bolts needed for the joint force.", "1", "n_req"),
            Output("utilization", "Joint force over the friction force of all bolts.", "percent", "U"),
            Output("least_strength", "Least tensile strength for this elastic limit.", "MPa", "σ_Rmin"),
        ),
        formulas=(
            "F = 0.8·σ_E·A_s with measures against stripping, F = 0.7·σ_E·A_s without",
            "P_t = 1.1·C·d·F",
            "T_1 = μ·F/ν with ν = 1.5, 1.33, 1.1 for cases I, II, III",
            "T = m·T_1, n_req = N/T rounded up",
            "σ_Rmin = 1.15, 1.12 or 1.10·σ_E for σ_E below 70, up to 85 and above 85 kgf/mm²",
        ),
        assumptions=(
            "The joint force acts in the plane of the joint and every bolt takes the same share.",
            "The surfaces are prepared as the standard asks, not more than five hours before tightening.",
        ),
        limitations=(
            INDIAN,
            "Tension along the bolts and prying lower the friction force and are not covered.",
            "The net section and the bearing of the plates need their own check. Holes are at most 2 mm wider than the bolt.",
        ),
        sources=(
            is807(
                "Annex A, tables 31 to 34, figure 25",
                "The safety factors follow from table 34. Two of its values do not fit the others and look like misprints: "
                "1.55 t for 14 mm in case I and 1.55 t for 12 mm in case III.",
            ),
        ),
        related=("mechanical/K-2101", "mechanical/K-2002"),
        formula=_formula,
    )
)
