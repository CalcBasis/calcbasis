"""mechanical/B-200 — reference values of the tightening factor αA by tightening method (VDI 2230 data)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._tightening import BOSSARD_TIGHTENING, VDI_2230_TIGHTENING, WUERTH_DINO

CALC_ID = "mechanical/B-200"

# method: (αA low, αA high, note on the sources)
METHODS: dict[str, tuple[float, float, str]] = {
    "ultrasonic_elongation": (1.1, 1.2, "older edition: 1.05"),
    "mechanical_elongation": (1.1, 1.5, ""),
    "hydraulic_tensioning": (1.1, 1.4, "older edition: 1.2 to 1.6"),
    "yield_controlled": (1.2, 1.4, ""),
    "angle_controlled": (1.2, 1.4, ""),
    "torque_wrench_measured": (1.4, 1.6, ""),
    "torque_friction_class_b": (1.6, 2.0, ""),
    "torque_friction_class_a": (1.7, 2.5, ""),
    "impact_or_hand": (2.5, 4.0, ""),
}


def scatter(alpha: float) -> float:
    """± preload scatter about the middle of the range for a tightening factor αA = F_max / F_min."""
    return (alpha - 1.0) / (alpha + 1.0)


def _formula(v, ctx):
    low, high, note = METHODS[v["method"]]
    if note:
        ctx.warn(
            "editions_differ",
            f"The public summaries of the 2015 edition and of an earlier edition give different ranges for this "
            f"method ({note}); the 2015 values are returned.",
        )
    out = {
        "tightening_factor_low": low,
        "tightening_factor_high": high,
        "scatter_low": scatter(low),
        "scatter_high": scatter(high),
    }
    f_min = v["min_preload"]
    if f_min is not None:
        out["max_preload"] = high * f_min
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tightening factor αA by tightening method (VDI 2230 data)",
        version="1.0.0",
        summary=(
            "Gives the VDI 2230 reference range of the tightening factor αA = F_M,max / F_M,min for a tightening "
            "method, from elongation or ultrasonic control (about 1.1) to torque control with estimated friction "
            "(up to 2.5) and impact wrenches (up to 4), with the matching ± preload scatter. With a required "
            "minimum assembly preload it returns the maximum preload the bolt must carry, using the upper end of "
            "the range."
        ),
        keywords=(
            "tightening factor",
            "alpha A",
            "αA",
            "拧紧系数",
            "预紧力散差",
            "torque control",
            "angle control",
            "VDI 2230",
        ),
        inputs=(
            Param(
                "method",
                "Tightening method: ultrasonic_elongation (elongation measured by ultrasound); mechanical_elongation "
                "(elongation measured mechanically); hydraulic_tensioning (friction- and torsion-free stretching); "
                "yield_controlled or angle_controlled (power or manual); torque_wrench_measured (torque wrench, "
                "signalling wrench or nutrunner, torque set from tests on the real joint); torque_friction_class_b "
                "or torque_friction_class_a (torque estimated from the friction class, see mechanical/B-201); "
                "impact_or_hand (impact wrench, stall driver or hand tightening).",
                kind="choice",
                choices=tuple(METHODS),
            ),
            Param(
                "min_preload",
                "Required minimum assembly preload F_M,min. Optional.",
                unit="kN",
                symbol="F_{M,min}",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("tightening_factor_low", "Lower end of the reference range of αA.", "1", "α_{A,low}"),
            Output(
                "tightening_factor_high", "Upper end of the reference range of αA (use for design).", "1", "α_{A,high}"
            ),
            Output("scatter_low", "± preload scatter at the lower end.", "1", "ε_{low}"),
            Output("scatter_high", "± preload scatter at the upper end.", "1", "ε_{high}"),
            Output("max_preload", "Maximum assembly preload α_A,high · F_M,min.", "kN", "F_{M,max}"),
        ),
        formulas=(
            "αA = F_M,max / F_M,min; ε = (αA - 1)/(αA + 1)",
            "F_M,max = αA · F_M,min",
        ),
        assumptions=(
            "The ranges cover a typical spread of tool accuracy, friction and test effort; the lower end needs "
            "many tests on the real joint and well-controlled friction.",
        ),
        limitations=(
            "Reference values only. For torque control with known friction ranges and tool accuracy, compute the "
            "factor with mechanical/B-03 instead.",
            "Values were compared with supplier summaries of the guideline, not with the guideline itself.",
        ),
        sources=(VDI_2230_TIGHTENING, BOSSARD_TIGHTENING, WUERTH_DINO),
        related=("mechanical/B-03", "mechanical/B-201", "mechanical/B-202", "mechanical/B-52"),
        formula=_formula,
    )
)
