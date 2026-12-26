"""mechanical/Y-1205 — cutting power and motor power from the removal rate."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ISCAR, POWER, scope_error

CALC_ID = "mechanical/Y-1205"


def _formula(v, ctx):
    q, kc = v["removal_rate"], v["specific_force"]
    cut = q * kc / 60000.0
    motor = cut / v["efficiency"] + v["idle_power"]
    out = {"cutting_power": cut, "required_motor_power": motor, "energy_per_volume": 60.0 * motor / q}
    rated = v["motor_power"]
    if rated is not None:
        if rated <= v["idle_power"]:
            raise scope_error(CALC_ID, "the idle power takes up the whole motor.", "Check the two powers.")
        out["utilization"] = motor / rated
        out["largest_removal_rate"] = 60000.0 * v["efficiency"] * (rated - v["idle_power"]) / kc
        if motor > rated:
            ctx.warn("motor_overloaded", "The cut needs more power than the motor has.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cutting power and motor power from the removal rate",
        version="1.0.0",
        summary="Cutting power from the material removal rate and the specific cutting force, the power of the motor with losses and idle power, the energy per volume, and the removal rate that a motor allows.",
        keywords=(
            "cutting power",
            "machining power",
            "specific cutting energy",
            "motor power machine tool",
            "unit horsepower",
            "切削功率",
            "比切削能",
            "机床电机功率",
            "单位功率",
        ),
        inputs=(
            Param(
                "removal_rate",
                "Material removal rate.",
                unit="cm**3/min",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "specific_force",
                "Specific cutting force; the same number as the specific cutting energy (1 J/mm³ = 1000 MPa).",
                unit="MPa",
                symbol="k_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency from motor to spindle.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "idle_power",
                "Power of the machine running without a cut, if it is to be counted.",
                unit="kW",
                symbol="P_0",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "motor_power",
                "Power of the motor, for its utilization.",
                unit="kW",
                symbol="P_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("cutting_power", "Power at the cutting edge.", "kW", "P_c"),
            Output("required_motor_power", "Power that the motor must give.", "kW", "P_m"),
            Output("energy_per_volume", "Energy of the motor per volume removed.", "J/mm**3", "e"),
            Output("utilization", "Share of the motor power used.", "1", "u"),
            Output("largest_removal_rate", "Removal rate that uses the motor fully.", "cm**3/min", "Q_max"),
        ),
        formulas=(
            "P_c = Q·k_c/60000",
            "P_m = P_c/η + P_0",
            "e = 60·P_m/Q",
            "u = P_m/P_r, Q_max = 60000·η·(P_r − P_0)/k_c",
        ),
        assumptions=("The specific cutting force is that of the mean chip thickness of the cut.",),
        limitations=(
            "A worn tool needs more power; raise the specific cutting force for it.",
            "Below its base speed a spindle does not reach the full motor power, see mechanical/Y-1005.",
        ),
        sources=(
            POWER,
            ISCAR,
        ),
        related=(
            "mechanical/Y-1003",
            "mechanical/Y-1005",
            "mechanical/Y-1201",
        ),
        formula=_formula,
    )
)
