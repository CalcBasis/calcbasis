"""mechanical/M-6401 — rope diameter and breaking force of a crane rope by ISO 4308-1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import positive
from ._iso4308 import CLASSES, ISO_4308, MECHANISM
from ._strength import optional

CALC_ID = "mechanical/M-6401"
RUNNING = dict(zip(CLASSES, (3.15, 3.35, 3.55, 4.0, 4.5, 5.6, 7.1, 9.0), strict=True))
STANDING = dict(zip(CLASSES, (2.5, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.0), strict=True))


def _formula(v, ctx):
    group, tension, grade, shape = v["mechanism_class"], v["rope_tension"], v["rope_grade"], v["breaking_force_factor"]
    factor = (RUNNING if v["rope_use"] == "running" else STANDING)[group]
    if v["load_kind"] == "dangerous":
        if CLASSES.index(group) < 4:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: class {group} is not allowed for dangerous loads.",
                hint="For molten metal and other dangerous loads choose at least mechanism_class M5.",
            )
        factor = min(9.0, 1.25 * factor)
    c = math.sqrt(factor / (shape * grade))
    least = c * math.sqrt(tension * 1e3)
    out = {
        "least_diameter": least,
        "largest_diameter": 1.25 * least,
        "least_breaking_force": factor * tension,
        "safety_factor": factor,
        "selection_factor": c,
    }
    d, force = v["rope_diameter"], v["breaking_force"]
    if d is not None:
        own = shape * d * d * grade / 1e3
        out |= {"calculated_breaking_force": own, "diameter_use": d / least}
        if d < least * (1.0 - 1e-9):
            ctx.warn("rope_too_thin", f"The rope is thinner than the least diameter of {least:.4g} mm.")
        elif d > 1.25 * least * (1.0 + 1e-9):
            ctx.warn(
                "rope_too_thick", "The rope is more than 25 % thicker than needed; the standard does not foresee that."
            )
    if force is not None or d is not None:
        held = force if force is not None else out["calculated_breaking_force"]
        out["actual_safety"] = held / tension
        if held < factor * tension * (1.0 - 1e-9):
            ctx.warn("rope_too_weak", f"The breaking force is below the {factor * tension:.4g} kN that are needed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Crane rope selection by ISO 4308-1",
        version="1.0.0",
        summary="Least diameter and least breaking force of a wire rope for cranes and hoists from the rope tension and the class of the "
        "mechanism, and a check of a chosen rope.",
        keywords=(
            "wire rope selection",
            "ISO 4308-1",
            "crane rope diameter",
            "rope safety factor",
            "minimum breaking force of a rope",
            "hoist rope",
            "coefficient of utilization Zp",
            "钢丝绳选型",
            "钢丝绳直径",
            "起重机钢丝绳安全系数",
            "钢丝绳破断拉力",
            "起升钢丝绳",
        ),
        inputs=(
            positive(
                "rope_tension", "Largest static pull in one rope, with the reeving and its efficiency.", "kN", "S"
            ),
            MECHANISM,
            Param(
                "rope_use",
                "Running over sheaves and drums, or standing.",
                kind="choice",
                choices=("running", "stationary"),
                default="running",
                default_reason="hoist rope",
            ),
            Param(
                "load_kind",
                "Dangerous loads, such as molten metal, need a higher factor.",
                kind="choice",
                choices=("normal", "dangerous"),
                default="normal",
                default_reason="ordinary goods",
            ),
            positive(
                "rope_grade",
                "Rope grade: tensile strength of the wires.",
                "MPa",
                "R_0",
                required=False,
                default=1770.0,
                default_reason="common grade",
            ),
            positive(
                "breaking_force_factor",
                "Least breaking force over d²·R_0, from the rope construction.",
                None,
                "K'",
                required=False,
                default=0.356,
                default_reason="rope 6×36 with steel core, as in the standard",
            ),
            optional("rope_diameter", "Nominal diameter of a rope to be checked.", "mm", "d"),
            optional("breaking_force", "Least breaking force of that rope from its certificate.", "kN", "F_0"),
        ),
        outputs=(
            Output("least_diameter", "Least rope diameter.", "mm", "d_min"),
            Output("largest_diameter", "Largest rope diameter that the standard foresees.", "mm", "d_max"),
            Output("least_breaking_force", "Least breaking force that is needed.", "kN", "F_min"),
            Output("safety_factor", "Practical factor for this class.", "1", "Z_p"),
            Output("actual_safety", "Breaking force of the rope over its pull.", "1", "F_0/S"),
            Output("calculated_breaking_force", "Breaking force of the rope from its diameter.", "kN", "F_c"),
            Output("diameter_use", "Rope diameter over the least diameter.", "1", "d/d_min"),
            Output("selection_factor", "Selection factor.", "mm/N**0.5", "C", intermediate=True),
        ),
        formulas=(
            "C = √[Z_p/(K'·R_0)], d_min = C·√S with S in N",
            "d_min ≤ d ≤ 1.25·d_min",
            "F_min = Z_p·S, F_c = K'·d²·R_0",
            "running, M1 to M8: Z_p = 3.15, 3.35, 3.55, 4.0, 4.5, 5.6, 7.1, 9.0",
            "stationary, M1 to M8: Z_p = 2.5, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.0",
            "dangerous loads: at least M5 and Z_p·1.25 ≤ 9.0",
        ),
        assumptions=("The rope runs over drums and sheaves of at least the diameters of M-6402.",),
        limitations=(
            "Lifts for people have their own rules and are not covered.",
            "ISO 16625 deals with the same subject and was not read. Check which standard your crane must follow.",
            "The end fittings weaken the rope and must be checked separately.",
        ),
        sources=(ISO_4308,),
        related=("mechanical/M-6402", "mechanical/M-6403"),
        formula=_formula,
    )
)
