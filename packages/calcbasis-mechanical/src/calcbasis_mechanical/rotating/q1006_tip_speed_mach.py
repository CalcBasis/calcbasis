"""mechanical/Q-1006 — tip speed and Mach number of an impeller."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import IDEAL_GAS, KELVIN, KINEMATICS, R_GAS

CALC_ID = "mechanical/Q-1006"


def _formula(v, ctx):
    turn = math.pi * v["speed"] / 60000.0  # peripheral speed in m/s per mm of diameter
    tip = turn * v["diameter"]
    gas = [v[n] for n in ("heat_capacity_ratio", "molar_mass", "temperature")]
    sound = v["sound_speed"]
    if sound is not None and any(x is not None for x in gas):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: give the speed of sound or the gas, not both.", hint="Leave one of them out."
        )
    if sound is None and all(x is not None for x in gas):
        sound = math.sqrt(1000.0 * gas[0] * v["compressibility"] * R_GAS * (gas[2] + KELVIN) / gas[1])
    elif sound is None and any(x is not None for x in gas):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the speed of sound needs heat_capacity_ratio, molar_mass and temperature.",
            hint="Give all three or sound_speed.",
        )
    out = {"tip_speed": tip}
    limits = [] if v["allowed_tip_speed"] is None else [v["allowed_tip_speed"]]
    if sound is None:
        if any(v[n] is not None for n in ("allowed_mach", "inlet_tip_diameter", "inlet_velocity")):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a Mach number needs the speed of sound.",
                hint="Give sound_speed or the gas.",
            )
    else:
        out |= {"sound_speed_used": sound, "tip_mach": tip / sound}
        if v["allowed_mach"] is not None:
            limits.append(v["allowed_mach"] * sound)
        if (v["inlet_tip_diameter"] is None) != (v["inlet_velocity"] is None):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the relative Mach number needs inlet_tip_diameter and inlet_velocity.",
                hint="Give both or none.",
            )
        if v["inlet_tip_diameter"] is not None:
            if v["inlet_tip_diameter"] > v["diameter"]:
                raise CalcError(
                    "invalid_value", f"{CALC_ID}: the inlet is wider than the impeller.", hint="Check the units."
                )
            out["relative_mach"] = math.hypot(turn * v["inlet_tip_diameter"], v["inlet_velocity"]) / sound
            if out["relative_mach"] >= 1.0:
                ctx.warn("supersonic_inlet", "The flow meets the blade tips above the speed of sound: expect shocks.")
    if limits:
        out["largest_speed"] = min(limits) / (math.pi * v["diameter"] / 60000.0)
        if v["speed"] > out["largest_speed"] * (1.0 + 1e-12):
            ctx.warn("too_fast", "The speed is above the largest one that the limits allow.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tip speed and Mach number of an impeller",
        version="1.0.0",
        summary="Tip speed of an impeller, its Mach number with the speed of sound of the gas at the inlet, the relative Mach number at the tip of the inlet, and the largest speed within a given limit.",
        keywords=(
            "tip speed",
            "machine Mach number",
            "impeller peripheral speed",
            "relative Mach number inducer",
            "叶轮圆周速度",
            "叶尖速度",
            "马赫数",
            "机器马赫数",
        ),
        inputs=(
            Param(
                "diameter",
                "Outer diameter of the impeller.",
                unit="mm",
                symbol="D_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "sound_speed",
                "Speed of sound at the inlet, if known.",
                unit="m/s",
                symbol="a_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_capacity_ratio",
                "Ratio of the specific heats cp/cv of the gas, when the speed of sound is not given.",
                symbol="k",
                required=False,
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1.7,
            ),
            Param(
                "molar_mass",
                "Molar mass of the gas, when the speed of sound is not given.",
                unit="g/mol",
                symbol="M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature",
                "Temperature at the inlet, when the speed of sound is not given.",
                unit="degC",
                symbol="t_1",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "compressibility",
                "Compressibility factor of the gas.",
                symbol="Z",
                required=False,
                default=1.0,
                default_reason="ideal gas",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_tip_diameter",
                "Diameter at the tip of the inlet edge of the blades.",
                unit="mm",
                symbol="D_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_velocity",
                "Axial velocity before the blades, without swirl.",
                unit="m/s",
                symbol="c_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_tip_speed",
                "Tip speed that strength or erosion allows.",
                unit="m/s",
                symbol="u_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_mach",
                "Mach number of the tip speed that is allowed.",
                symbol="M_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("tip_speed", "Speed of the outer edge.", "m/s", "u_2"),
            Output("sound_speed_used", "Speed of sound at the inlet.", "m/s", "a_1"),
            Output("tip_mach", "Tip speed over the speed of sound.", "1", "M_u"),
            Output("relative_mach", "Mach number of the flow against the blades at the inlet tip.", "1", "M_w"),
            Output("largest_speed", "Largest speed within the limits given.", "rpm", "N_max"),
        ),
        formulas=(
            "u_2 = π·D_2·N, M_u = u_2/a_1",
            "a_1 = √(k·Z·R·T_1/M)",
            "M_w = √[(π·D_1·N)² + c_1²]/a_1",
            "N_max = min(u_z, M_z·a_1)/(π·D_2)",
        ),
        assumptions=(
            "The flow comes to the impeller without swirl.",
            "The speed of sound is taken at the static state at the inlet.",
        ),
        limitations=(
            "Limits for the tip speed depend on material and shape and must come from the maker or a stress analysis.",
            "The speed of sound of a liquid or of a gas near its critical point must be given.",
        ),
        sources=(
            KINEMATICS,
            IDEAL_GAS,
        ),
        related=(
            "mechanical/P-404",
            "mechanical/Q-1001",
            "mechanical/Q-3002",
        ),
        formula=_formula,
    )
)
