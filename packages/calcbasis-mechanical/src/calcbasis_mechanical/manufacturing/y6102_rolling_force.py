"""mechanical/Y-6102 — flat rolling force, torque and power."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BASRA_ROLL, SASTRA_ROLL, mean_flow_stress, scope_error

CALC_ID = "mechanical/Y-6102"


def _formula(v, ctx):
    entry, leave, radius = v["entry_thickness"], v["exit_thickness"], v["roll_radius"]
    draft = entry - leave
    if draft <= 0.0:
        raise scope_error(CALC_ID, "the piece does not get thinner.", "Give the thickness before and after the pass.")
    if draft >= 2.0 * radius:
        raise scope_error(CALC_ID, "the draft is larger than the rolls allow.", "Check thickness and roll radius.")
    strain = math.log(entry / leave)
    stress = mean_flow_stress(v["strength_coefficient"], v["hardening_exponent"], strain)
    contact = math.sqrt(radius * draft)
    pressure = stress * (2.0 / math.sqrt(3.0) if v["plane_strain"] == "yes" else 1.0)
    pressure *= 1.0 + v["friction"] * contact / (entry + leave)
    force = pressure * v["width"] * contact / 1000.0
    torque = v["arm_factor"] * force * contact / 1000.0
    if v["plane_strain"] == "yes" and v["width"] < 5.0 * contact:
        ctx.warn("spreads", "The strip is less than 5 contact lengths wide: it spreads, and the force is lower.")
    out = {
        "force": force,
        "torque": torque,
        "mean_flow_stress": stress,
        "mean_pressure": pressure,
        "contact_length": contact,
        "strain": strain,
    }
    if v["roll_speed"] is not None:
        out["power"] = 2.0 * torque * v["roll_speed"] * math.pi / 30.0
        out["speed"] = 2.0 * math.pi * radius * v["roll_speed"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flat rolling force, torque and power",
        version="1.0.0",
        summary="Roll force from the mean flow stress and the contact area, with a factor for plane strain and one for friction, and torque and power of both rolls.",
        keywords=(
            "rolling force",
            "roll separating force",
            "rolling torque",
            "rolling power",
            "轧制力",
            "轧制力矩",
            "轧制功率",
            "轧机",
        ),
        inputs=(
            Param("width", "Width of the strip.", unit="mm", symbol="w", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "entry_thickness",
                "Thickness before the pass.",
                unit="mm",
                symbol="t_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "exit_thickness",
                "Thickness after the pass.",
                unit="mm",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roll_radius", "Radius of the work rolls.", unit="mm", symbol="R", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "strength_coefficient",
                "Strength coefficient of the flow curve K·εⁿ; with n = 0 simply the flow stress.",
                unit="MPa",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hardening_exponent",
                "Hardening exponent of the flow curve K·εⁿ.",
                symbol="n",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "plane_strain",
                "Raise the flow stress by 2/√3, because wide strip does not spread.",
                kind="choice",
                choices=("yes", "no"),
                required=False,
                default="yes",
                default_reason="strip much wider than the contact",
            ),
            Param(
                "friction",
                "Friction, for the rise of the pressure; 0 leaves it out.",
                symbol="μ",
                required=False,
                default=0.0,
                default_reason="little friction",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "arm_factor",
                "Lever of the roll force over the length of contact.",
                symbol="λ",
                required=False,
                default=0.5,
                default_reason="hot rolling; about 0.4 in cold rolling",
                hard_max=0.6,
                hard_min=0.2,
            ),
            Param(
                "roll_speed",
                "Speed of the rolls.",
                unit="rpm",
                symbol="N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("force", "Roll force.", "kN", "F"),
            Output("torque", "Torque on each roll.", "kN*m", "T"),
            Output("power", "Power of both rolls at the roll barrels.", "kW", "P"),
            Output("mean_flow_stress", "Mean flow stress of the pass in uniaxial tension.", "MPa", "σ_m"),
            Output("mean_pressure", "Mean pressure on the rolls.", "MPa", "p_m"),
            Output("contact_length", "Length of the contact.", "mm", "L"),
            Output("strain", "True strain of the pass.", "1", "ε"),
            Output("speed", "Surface speed of the rolls.", "m/min", "v_r"),
        ),
        formulas=(
            "F = k_p·σ_m·w·L·(1 + μ·L/(t_0 + t_1))",
            "σ_m = K·εⁿ/(1 + n), ε = ln(t_0/t_1)",
            "L = √(R·(t_0 − t_1))",
            "T = λ·F·L, P = 2·T·2·π·N",
        ),
        assumptions=(
            "Flat strip between two equal, rigid rolls; no tension in front or behind.",
            "The strip was soft before the pass: the strain counts from zero.",
        ),
        limitations=(
            "Some textbooks leave out the factor 2/√3; set plane_strain to no to follow them.",
            "In cold rolling of thin strip the rolls flatten and the force can be much higher.",
            "For hot rolling enter the flow stress at the strain rate and temperature of the pass as K, with n = 0.",
            "Losses in bearings, gears and motor are not in the power.",
        ),
        sources=(
            BASRA_ROLL,
            SASTRA_ROLL,
        ),
        related=(
            "mechanical/Y-6101",
            "mechanical/Y-6002",
            "mechanical/Y-5404",
        ),
        formula=_formula,
    )
)
