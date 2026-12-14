"""mechanical/B-20 — preload from the turn angle of the nut (elastic range)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MACHINE_DESIGN_TEXTS


def _formula(v, ctx):
    angle, target = v["angle"], v["target_preload"]
    if (angle is None) == (target is None):
        raise CalcError(
            "missing_input" if angle is None else "invalid_value",
            "Give exactly one of angle and target_preload.",
            hint="Give angle to get the preload it produces, or target_preload to get the angle it needs.",
            details={"missing": ["angle or target_preload"]},
        )
    compliance = 1.0 / v["bolt_stiffness"] + 1.0 / v["clamped_stiffness"]  # mm of nut travel per N
    per_degree = v["pitch"] / 360.0 / compliance  # N per degree of turn
    snug = v["snug_preload"]
    if angle is None:
        if target < snug:
            raise CalcError(
                "out_of_scope",
                "mechanical/B-20 does not apply to these inputs: target_preload is below snug_preload. "
                "No result is returned.",
                hint="The angle is counted from the snug condition, so the target must be at least snug_preload.",
                details={"violations": ["target_preload < snug_preload"]},
            )
        angle = (target - snug) / per_degree
    increase = angle * per_degree
    preload = snug + increase
    if v["stress_area"] is not None and v["yield_strength"] is not None:
        if preload > v["stress_area"] * v["yield_strength"]:
            ctx.warn(
                "beyond_elastic_range",
                "The preload found is above the yield force of the bolt. Beyond yield the preload grows much "
                "less per degree than this elastic model says.",
            )
    ctx.warn(
        "elastic_estimate",
        "Elastic estimate. Part of the turn is also taken up by the threads, the nut and the settling of the "
        "surfaces, so the real preload for an angle is somewhat lower. Qualify angle-controlled tightening by test.",
    )
    return {
        "angle": angle,
        "preload": preload,
        "preload_increase": increase,
        "preload_per_degree": per_degree,
        "bolt_elongation": increase / v["bolt_stiffness"],
        "clamped_compression": increase / v["clamped_stiffness"],
    }


register(
    Calculation(
        id="mechanical/B-20",
        name="Preload from the turn angle of the nut (elastic)",
        version="1.0.0",
        summary=(
            "Relates the angle through which a nut or screw is turned after the snug condition to the preload, "
            "in the elastic range: each turn advances the nut by one pitch, and that travel stretches the bolt "
            "and compresses the clamped parts. Give the angle to get the preload, or the target preload to get "
            "the angle. Needs the stiffness of bolt and clamped parts. Not for yield-controlled tightening."
        ),
        keywords=(
            "turn of nut",
            "angle tightening",
            "torque angle",
            "rotation angle",
            "snug",
            "elongation",
            "转角法",
            "转角拧紧",
            "扭矩转角",
            "伸长量",
        ),  # fmt: skip
        inputs=(
            Param(
                "pitch",
                "Thread pitch (lead of a single-start thread).",
                unit="mm",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "bolt_stiffness",
                "Axial stiffness of the bolt over the grip.",
                unit="N/mm",
                symbol="k_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clamped_stiffness",
                "Axial stiffness of the clamped parts.",
                unit="N/mm",
                symbol="k_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "snug_preload",
                "Preload at the snug condition from which the angle is counted (for example after the snug "
                "torque). No default: the angle only adds to it. Use 0 only if the parts are fully seated "
                "without preload.",
                unit="N",
                symbol="F_0",
                hard_min=0.0,
            ),
            Param(
                "angle",
                "Turn angle after snug. Give this or target_preload.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_max=3600.0,
            ),
            Param(
                "target_preload",
                "Preload to reach. Give this or angle.",
                unit="N",
                symbol="F",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stress_area",
                "Tensile stress area, optional, for the yield warning.",
                unit="mm**2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength of the bolt, optional, for the yield warning.",
                unit="MPa",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("preload", "Preload after turning through the angle.", "N", "F"),
            Output("angle", "Turn angle after snug.", "deg", "θ"),
            Output("preload_increase", "Preload added by the turn.", "N", "ΔF"),
            Output("preload_per_degree", "Preload gained per degree of turn.", "N/deg"),
            Output("bolt_elongation", "Stretch of the bolt caused by the turn.", "mm"),
            Output("clamped_compression", "Compression of the clamped parts caused by the turn.", "mm"),
        ),
        formulas=(
            "(θ / 360°) · P = ΔF · (1 / k_b + 1 / k_c)",
            "F = F_0 + ΔF",
            "bolt elongation = ΔF / k_b,   compression of the parts = ΔF / k_c",
        ),
        assumptions=(
            "Bolt and clamped parts stay elastic and their stiffness is constant.",
            "All of the nut travel goes into stretching the bolt and compressing the parts.",
        ),
        limitations=(
            "Deformation of the engaged threads and of the nut, and settling of rough surfaces, are not "
            "included; they lower the preload reached for a given angle.",
            "Not valid once the bolt yields (yield-controlled and torque-to-yield tightening).",
        ),
        sources=(MACHINE_DESIGN_TEXTS,),
        related=("mechanical/B-02-long", "mechanical/B-03"),
        formula=_formula,
    )
)
