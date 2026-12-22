"""mechanical/M-8110 — lever, wedge and eccentric clamps: clamping force and self-locking."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import positive
from ._linkage import LEVERS

CALC_ID = "mechanical/M-8110"

NEEDS = {
    "lever": ("force_arm", "load_arm"),
    "wedge": ("wedge_angle",),
    "eccentric": ("force_arm", "disc_diameter", "eccentricity", "cam_angle"),
}
ALL = ("force_arm", "load_arm", "wedge_angle", "disc_diameter", "eccentricity", "cam_angle")


def _formula(v, ctx):
    kind = v["clamp"]
    missing = [name for name in NEEDS[kind] if v[name] is None]
    if missing:
        raise CalcError(
            "missing_input", f"{CALC_ID}: {kind} needs {', '.join(missing)}.", hint=f"Give {', '.join(missing)}."
        )
    extra = [name for name in ALL if name not in NEEDS[kind] and v[name] is not None]
    if extra:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: {kind} does not use {', '.join(extra)}.",
            hint=f"Leave out {', '.join(extra)}.",
        )
    pin = v["second_friction"] * v["pin_diameter"] / 2.0
    ideal, real, result = {"lever": _lever, "wedge": _wedge, "eccentric": _eccentric}[kind](v, pin, ctx)
    force = v["hand_force"]
    result.update(
        {"clamping_force": force * real, "force_ratio": real, "ideal_ratio": ideal, "efficiency": real / ideal}
    )
    return result


def _lever(v, pin, ctx):
    a, b = v["force_arm"], v["load_arm"]
    if v["pivot"] == "between":
        real = (a - pin) / (b + pin)
    else:
        # both forces on one side of the pivot, which carries their difference
        real = (a + pin) / (b + pin) if a > b else (a - pin) / (b - pin) if b > pin else 0.0
    if real <= 0.0 or a <= pin:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: friction in the pivot is larger than the moment of the hand force.",
            hint="Use a longer force arm, a thinner pin or less friction.",
        )
    return a / b, real, {}


def _wedge(v, pin, ctx):
    alpha = math.radians(v["wedge_angle"])
    face, slope = math.atan(v["friction_coefficient"]), math.atan(v["second_friction"])
    if alpha + slope >= math.pi / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: with this friction the wedge jams and cannot be driven in.",
            hint="Wedge angle plus friction angle has to stay below 90°.",
        )
    real = 1.0 / (math.tan(face) + math.tan(alpha + slope))
    margin = math.degrees(face + slope - alpha)
    result = {"locking_margin": 0.0 if abs(margin) < 1e-12 else margin}
    release = v["hand_force"] * real * (math.tan(face) + math.tan(slope - alpha))
    if margin > 0.0:
        result["release_force"] = release
    else:
        ctx.warn("not_self_locking", "The wedge slides back when the hand force is gone. It needs a lock.")
    return 1.0 / math.tan(alpha), real, result


def _eccentric(v, pin, ctx):
    e, radius, mu = v["eccentricity"], v["disc_diameter"] / 2.0, v["friction_coefficient"]
    if e >= radius:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the eccentricity puts the pivot outside the disc.",
            hint=f"The eccentricity has to be smaller than {radius:g} mm.",
        )
    phi = math.radians(v["cam_angle"])
    lever = e * math.cos(phi)
    friction = mu * (radius + e * math.sin(phi)) + pin
    if lever + friction <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: beyond the dead centre the clamp opens; no hand force is needed.",
            hint="cam_angle has to be below 90°.",
        )
    worst = mu * radius + pin - e * math.sqrt(1.0 + mu**2)
    result = {
        "locking_lever": friction - lever,
        "locking_everywhere": worst,
        "lift": e * (1.0 + math.sin(phi)),
        "largest_locking_eccentricity": (mu * radius + pin) / math.sqrt(1.0 + mu**2),
    }
    if friction < lever:
        ctx.warn("not_self_locking", "The eccentric turns back when the hand force is gone. It needs a lock.")
    elif worst < 0.0:
        ctx.warn(
            "locks_only_here",
            "The eccentric holds at this angle but not at every angle. A thicker or thinner workpiece can make it open.",
        )
    if lever <= 0.0:
        ideal = math.inf
    else:
        ideal = v["force_arm"] / lever
    if math.isinf(ideal):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: at or beyond the dead centre the disc does not press any harder.",
            hint="cam_angle has to be below 90°.",
        )
    return ideal, v["force_arm"] / (lever + friction), result


register(
    Calculation(
        id=CALC_ID,
        name="Lever, wedge and eccentric clamps",
        version="1.0.0",
        summary="Clamping force from the hand force with friction, and a check whether wedge or eccentric holds by itself.",
        keywords=(
            "eccentric clamp",
            "wedge clamp",
            "lever clamp",
            "cam lever clamp",
            "self-locking wedge",
            "fixture clamping force",
            "偏心夹紧",
            "斜楔夹紧",
            "杠杆夹紧",
            "夹具夹紧力",
        ),
        inputs=(
            Param(
                "clamp",
                "Type of the clamp.",
                kind="choice",
                choices=("lever", "wedge", "eccentric"),
            ),
            positive("hand_force", "Force that closes the clamp.", "N", "F"),
            Param(
                "friction_coefficient",
                "Friction coefficient at the workpiece: under the wedge or at the rim of the eccentric.",
                symbol="μ_1",
                default=0.1,
                default_reason="steel on steel, slightly oiled; a guess to be replaced by a measured value",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "second_friction",
                "Friction coefficient of the pivot, or of the sloping face of the wedge.",
                symbol="μ_2",
                default=0.1,
                default_reason="steel on steel, slightly oiled; a guess to be replaced by a measured value",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "pin_diameter",
                "Diameter of the pivot pin of lever or eccentric.",
                unit="mm",
                symbol="d",
                default=0.0,
                default_reason="friction in the pivot not counted",
                hard_min=0.0,
            ),
            Param(
                "pivot",
                "Lever only. between: the pivot lies between both forces. end: both forces lie on one side of it.",
                kind="choice",
                choices=("between", "end"),
                default="between",
                default_reason="lever with the pivot in the middle",
            ),
            positive("force_arm", "Distance of the hand force from the pivot.", "mm", "a", required=False),
            positive("load_arm", "Lever: distance of the clamping force from the pivot.", "mm", "b", required=False),
            positive("wedge_angle", "Wedge: angle of the slope.", "deg", "α", required=False, hard_max=60.0),
            positive("disc_diameter", "Eccentric: diameter of the disc.", "mm", "D", required=False),
            positive(
                "eccentricity",
                "Eccentric: distance of the pivot from the centre of the disc.",
                "mm",
                "e",
                required=False,
            ),
            Param(
                "cam_angle",
                "Eccentric: turning angle; 0° where the centre of the disc is level with the pivot, 90° at the dead centre.",
                unit="deg",
                symbol="φ",
                required=False,
                hard_min=-90.0,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("clamping_force", "Clamping force.", "N", "Q"),
            Output("force_ratio", "Clamping force over hand force.", "1", "i"),
            Output("ideal_ratio", "The same without friction.", "1", "i_0"),
            Output("efficiency", "Ratio of both.", "1", "η"),
            Output("locking_margin", "Wedge: friction angles minus wedge angle; positive locks itself.", "deg", "Δ_α"),
            Output("release_force", "Wedge: force that pulls it out again.", "N", "F_L"),
            Output(
                "locking_lever", "Eccentric: friction arm minus opening arm here; positive locks itself.", "mm", "Δ_h"
            ),
            Output("locking_everywhere", "The smallest value of this difference over all angles.", "mm", "Δ_min"),
            Output("largest_locking_eccentricity", "Largest eccentricity that locks at every angle.", "mm", "e_max"),
            Output("lift", "Eccentric: lift from its lowest position.", "mm", "s"),
        ),
        formulas=(
            "lever, pivot between: Q = F·(a − f)/(b + f), f = μ_2·d/2, i_0 = a/b",
            "lever, pivot at the end: Q = F·(a + f)/(b + f) for a > b, Q = F·(a − f)/(b − f) for a < b",
            "wedge: Q = F/(tan ρ_1 + tan(α + ρ_2)), i_0 = 1/tan α",
            "tan ρ_1 = μ_1, tan ρ_2 = μ_2",
            "Δ_α = ρ_1 + ρ_2 − α, F_L = Q·(tan ρ_1 + tan(ρ_2 − α))",
            "eccentric: Q = F·a/(e·cos φ + μ_1·(D/2 + e·sin φ) + f), i_0 = a/(e·cos φ)",
            "Δ_h = μ_1·(D/2 + e·sin φ) + f − e·cos φ, Δ_min = μ_1·D/2 + f − e·√(1 + μ_1²)",
            "e_max = (μ_1·D/2 + f)/√(1 + μ_1²), s = e·(1 + sin φ)",
        ),
        assumptions=("The parts are rigid and the hand force acts square to its arm.",),
        limitations=(
            "Vibration can shake a clamp loose that locks itself by calculation. Leave a clear margin.",
            "The friction coefficients decide the result. Use values for the real surfaces.",
        ),
        sources=(LEVERS,),
        related=("mechanical/M-8109", "mechanical/M-8011"),
        formula=_formula,
    )
)
