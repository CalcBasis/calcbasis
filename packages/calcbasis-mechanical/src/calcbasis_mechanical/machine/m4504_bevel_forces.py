"""mechanical/M-4504 — tooth forces and bearing reactions of bevel gears."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._bevel_worm import BEVEL, CONES, bevel
from ._drive import exactly_one, positive
from ._gear_train import nasa

CALC_ID = "mechanical/M-4504"

STATICS = Source(
    title="Tooth force in the middle of the face width and equilibrium of the pinion shaft",
    license_status="own_derivation",
    note="The normal force on the flank is split along the shaft, towards the shaft and around it. For any shaft angle the gear "
    "gets the formula of the pinion with its own pitch angle and the opposite sign of the spiral term. The reactions "
    "follow from the moments about bearing A in two planes at right angles.",
)


def _reactions(v, tangential: float, radial: float, axial: float, radius: float) -> dict:
    a, b = v["bearing_a"], v["bearing_b"]
    if a is None and b is None:
        return {}
    if a is None or b is None or a == b:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the reactions need two different bearing positions.",
            hint="Give bearing_a and bearing_b, measured from the middle of the face width, positive away from the apex.",
        )
    radial_b = (radius * axial - a * radial) / (b - a)
    around_b = -a * tangential / (b - a)
    return {
        "reaction_a": math.hypot(radial - radial_b, tangential - around_b),
        "reaction_b": math.hypot(radial_b, around_b),
    }


def _formula(v, ctx):
    g = bevel(CALC_ID, v, ctx)
    if exactly_one(CALC_ID, v, "torque", "power") == "torque":
        torque = v["torque"]
    elif v["speed"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: power needs a speed.", hint="Give speed as well, or the torque.")
    else:
        torque = 30.0 * 1000.0 * v["power"] / (math.pi * v["speed"])
    d_m1 = g.d1 * g.mean
    tangential = 2000.0 * torque / d_m1
    beta, alpha = math.radians(v["spiral_angle"]), math.radians(v["pressure_angle"])
    # a right-hand spiral that turns clockwise, or a left-hand one that turns the other way, pulls the pinion to the apex
    sign = -1.0 if (v["spiral_hand"] == "right") == (v["rotation"] == "clockwise") else 1.0
    along, spread = sign * math.sin(beta), math.tan(alpha)

    def split(delta: float, spiral: float) -> tuple[float, float]:
        axial = spread * math.sin(delta) + spiral * math.cos(delta)
        radial = spread * math.cos(delta) - spiral * math.sin(delta)
        return tangential / math.cos(beta) * axial, tangential / math.cos(beta) * radial

    axial_1, radial_1 = split(g.delta_1, along)
    axial_2, radial_2 = split(g.delta_2, -along)
    if axial_1 < 0.0:
        ctx.warn(
            "pinion_pulled_in",
            "The axial force pulls the pinion towards the apex and can take the backlash out of the teeth. Choose the other hand "
            "of spiral for the main direction of rotation, or hold the pinion in both directions.",
        )
    result = {
        "tangential_force": tangential,
        "axial_force_1": axial_1,
        "radial_force_1": radial_1,
        "axial_force_2": axial_2,
        "radial_force_2": radial_2,
        "normal_force": tangential / (math.cos(alpha) * math.cos(beta)),
        "mean_diameter_1": d_m1,
        "torque_1": torque,
        "torque_2": torque * g.z2 / g.z1,
        **_reactions(v, tangential, radial_1, axial_1, d_m1 / 2.0),
    }
    if v["speed"] is not None:
        result["pitch_line_speed"] = math.pi * d_m1 * v["speed"] / 60000.0
    return result


def _position(name: str, letter: str) -> Param:
    return Param(
        name,
        f"Position of bearing {letter} of the pinion shaft from the middle of the face width, positive away from the apex. An "
        "overhung pinion has both bearings on the positive side.",
        unit="mm",
        symbol=f"l_{letter}",
        required=False,
        hard_min=-1e5,
        hard_max=1e5,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Bevel gear forces and bearing reactions",
        version="1.0.0",
        summary=(
            "Tangential, radial and axial forces on pinion and gear of straight and spiral bevel gears for both directions of "
            "rotation, and the bearing reactions of an overhung or straddle-mounted pinion."
        ),
        keywords=(
            "bevel gear forces",
            "spiral bevel thrust",
            "axial force bevel gear",
            "bevel pinion bearing load",
            "overhung pinion",
            "straddle mounted pinion",
            "锥齿轮受力",
            "弧齿锥齿轮轴向力",
            "伞齿轮受力",
            "锥齿轮轴承反力",
            "悬臂小齿轮",
        ),
        inputs=(
            *BEVEL,
            Param(
                "pressure_angle",
                "Normal pressure angle.",
                unit="deg",
                symbol="α_n",
                default=20.0,
                default_reason="usual for bevel gears",
                hard_min=5.0,
                hard_max=35.0,
            ),
            Param(
                "spiral_angle",
                "Spiral angle in the middle of the face width. Zero for straight teeth.",
                unit="deg",
                symbol="β_m",
                default=0.0,
                default_reason="straight bevel gear",
                hard_min=0.0,
                hard_max=50.0,
            ),
            Param(
                "spiral_hand",
                "Hand of the spiral of the pinion; the gear has the other hand.",
                kind="choice",
                choices=("right", "left"),
                default="right",
                default_reason="no effect on straight teeth",
            ),
            Param(
                "rotation",
                "Direction in which the driving pinion turns, seen from its large end towards the apex.",
                kind="choice",
                choices=("clockwise", "counterclockwise"),
                default="clockwise",
                default_reason="no effect on straight teeth",
            ),
            positive("torque", "Torque on the pinion. Give this, or power and speed.", "N*m", "T_1", required=False),
            positive("power", "Power transmitted.", "kW", "P", required=False),
            positive("speed", "Speed of the pinion.", "rpm", "n_1", required=False),
            _position("bearing_a", "A"),
            _position("bearing_b", "B"),
        ),
        outputs=(
            Output("tangential_force", "Tangential force on the mean pitch circle.", "N", "F_t"),
            Output("axial_force_1", "Axial force on the pinion, positive away from the apex.", "N", "F_a1"),
            Output("radial_force_1", "Radial force on the pinion, positive towards its axis.", "N", "F_r1"),
            Output("axial_force_2", "Axial force on the gear, positive away from the apex.", "N", "F_a2"),
            Output("radial_force_2", "Radial force on the gear, positive towards its axis.", "N", "F_r2"),
            Output("normal_force", "Force normal to the flank.", "N", "F_n"),
            Output("reaction_a", "Radial load of bearing A of the pinion.", "N", "R_A"),
            Output("reaction_b", "Radial load of bearing B of the pinion.", "N", "R_B"),
            Output("mean_diameter_1", "Mean pitch diameter of the pinion.", "mm", "d_m1"),
            Output("torque_1", "Torque on the pinion.", "N*m", "T_1"),
            Output("torque_2", "Torque on the gear, without losses.", "N*m", "T_2"),
            Output("pitch_line_speed", "Speed on the mean pitch circle.", "m/s", "v_m"),
        ),
        formulas=(
            "T_1 = P/ω_1, F_t = 2·T_1/d_m1, d_m1 = m_e·z_1 − b·sin δ_1",
            "F_a1 = F_t/cos β_m·(tan α_n·sin δ_1 ∓ sin β_m·cos δ_1)",
            "F_r1 = F_t/cos β_m·(tan α_n·cos δ_1 ± sin β_m·sin δ_1)",
            "F_a2 = F_t/cos β_m·(tan α_n·sin δ_2 ± sin β_m·cos δ_2)",
            "F_r2 = F_t/cos β_m·(tan α_n·cos δ_2 ∓ sin β_m·sin δ_2)",
            "R_B = √((F_a1·d_m1/2 − l_A·F_r1)² + (l_A·F_t)²)/|l_B − l_A|",
        ),
        assumptions=(
            "The upper signs hold for a right-hand pinion that turns clockwise or a left-hand one that turns the other way, with "
            "the pinion driving.",
            "The force acts in the middle of the face width and friction is left out.",
            "The bearings take radial loads at the positions given; one of them also takes the axial force.",
        ),
        limitations=(
            "If the gear drives, the spiral terms change their sign: choose the other direction of rotation.",
            "Shocks and internal dynamic loads have to be added to the torque.",
        ),
        sources=(
            STATICS,
            CONES,
            nasa(
                "2.2, equations 24 to 27",
                "Read for the axial and radial forces of spiral bevel gears and for the note that at 90° the axial load of the "
                "pinion is the radial load of the gear and the other way round.",
            ),
        ),
        related=("mechanical/M-4501", "mechanical/M-3005", "mechanical/M-2006", "mechanical/M-4201"),
        formula=_formula,
    )
)
