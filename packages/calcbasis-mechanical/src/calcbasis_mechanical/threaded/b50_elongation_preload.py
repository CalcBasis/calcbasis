"""mechanical/B-50 — preload from bolt elongation (and the elongation for a target preload)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._common import MACHINE_DESIGN_TEXTS, NASA_RP_1228


def _formula(v, ctx):
    d, e = v["shank_diameter"], v["elastic_modulus"]
    shank_area = math.pi * d * d / 4.0
    compliance = (
        v["shank_length"] / shank_area
        + v["threaded_length"] / v["stress_area"]
        + v["end_allowance_length"] / shank_area
    ) / e
    stiffness = 1.0 / compliance
    if v["elongation"] is not None:
        elongation = v["elongation"]
        preload = elongation * stiffness
    else:
        preload = v["preload"]
        elongation = preload * compliance
    stress = preload / v["stress_area"]
    out = {
        "preload": preload,
        "elongation": elongation,
        "bolt_stiffness": stiffness,
        "tensile_stress": stress,
    }
    if v["yield_strength"] is not None:
        out["yield_utilization"] = stress / v["yield_strength"]
        if out["yield_utilization"] > 1.0:
            ctx.warn(
                "beyond_yield",
                f"The stress in the thread is {out['yield_utilization']:.2f} times the yield strength. The bolt is no "
                "longer elastic, so elongation and preload are not proportional and this result does not hold.",
            )
    return out


_ONE_OF = Check(
    "elongation_xor_preload",
    "hard",
    'give exactly one of "elongation" or "preload"; the other one is calculated',
    lambda v: (v.get("elongation") is None) != (v.get("preload") is None),
    hint='To find the preload from a measured elongation pass only "elongation". '
    'To find the elongation to tighten to, pass only "preload".',
)
_LOADED = Check(
    "no_loaded_length",
    "hard",
    "shank_length and threaded_length are both zero, so there is no loaded length",
    lambda v: v["shank_length"] + v["threaded_length"] > 0.0,
    hint="Give the unthreaded and the threaded length inside the grip.",
)

register(
    Calculation(
        id="mechanical/B-50",
        name="Preload from bolt elongation",
        version="1.0.0",
        summary=(
            "Preload of a bolt from its measured elongation (micrometer, dial gauge or ultrasonic), or the "
            "elongation to tighten to for a target preload. The bolt is treated as springs in series: the "
            "unthreaded shank, the loaded thread inside the grip, and an allowance for the deformation in the "
            "head and in the nut. Far more accurate than torque control because friction does not enter. Valid "
            "while the bolt stays elastic."
        ),
        keywords=(
            "bolt elongation",
            "stretch control",
            "elongation method",
            "ultrasonic",
            "bolt stretch",
            "bolt stiffness",
            "preload measurement",
            "伸长量法",
            "螺栓伸长",
            "预紧力测量",
        ),  # fmt: skip
        inputs=(
            Param(
                "elongation",
                "Elongation of the bolt between untightened and tightened. Give either this or preload.",
                unit="mm",
                symbol="δ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "preload",
                "Bolt preload F. Give either this or elongation.",
                unit="N",
                symbol="F",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shank_diameter",
                "Diameter of the unthreaded shank (the nominal diameter for a normal bolt).",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "shank_length",
                "Unthreaded length inside the grip; 0 for a fully threaded bolt.",
                unit="mm",
                symbol="l_s",
                hard_min=0.0,
            ),
            Param(
                "threaded_length",
                "Threaded length inside the grip that carries the load (not engaged in the nut).",
                unit="mm",
                symbol="l_t",
                hard_min=0.0,
            ),
            Param(
                "stress_area",
                "Tensile stress area of the thread A_s, from mechanical/B-01.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_allowance_length",
                "Extra length, at the shank cross-section, that stands for the "
                "deformation in the head and in the engaged threads of the nut. No default: commonly about 0.4 "
                "to 0.5 diameters for each end; give 0 to ignore it, which overstates the preload.",
                unit="mm",
                symbol="l_e",
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of the bolt material at the temperature of the measurement. "
                "No default: it depends on the material (about 205 000 MPa for steel).",
                unit="MPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=40000.0,
                soft_max=230000.0,
                range_reason="Bolt materials lie between magnesium and steel.",
            ),
            Param(
                "yield_strength",
                "Yield strength of the bolt. Optional: used to warn when the bolt is no longer elastic.",
                unit="MPa",
                symbol="R_p0.2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        checks=(_ONE_OF, _LOADED),
        outputs=(
            Output("preload", "Bolt preload.", "N", "F"),
            Output("elongation", "Bolt elongation.", "mm", "δ"),
            Output("tensile_stress", "preload / stress_area.", "MPa", "σ"),
            Output("yield_utilization", "tensile_stress / yield_strength.", "1"),
            Output(
                "bolt_stiffness",
                "Axial stiffness of the bolt over the measured length.",
                "N/mm",
                "k_b",
                intermediate=True,
            ),
        ),  # fmt: skip
        formulas=(
            "δ = (F / E) · (l_s / A + l_t / A_s + l_e / A),   A = π · d² / 4",
            "k_b = F / δ",
            "σ = F / A_s",
        ),
        assumptions=(
            "The bolt is elastic and the elongation is measured over the whole bolt, head to end.",
            "The modulus is that at the measuring temperature; bolt and gauge are at the same temperature for "
            "both readings.",
        ),
        limitations=(
            "Reduced shanks or several diameters need the series sum extended by hand (add their length scaled "
            "to the shank area into end_allowance_length).",
            "Ultrasonic measurement needs its own stress and temperature calibration; this uses the mechanical "
            "elongation.",
            "Says nothing about preload loss after tightening (hosted mechanical/B-13).",
        ),
        sources=(MACHINE_DESIGN_TEXTS, NASA_RP_1228),
        related=("mechanical/B-01", "mechanical/B-20", "mechanical/B-02-long", "mechanical/B-05"),
        formula=_formula,
    )
)
