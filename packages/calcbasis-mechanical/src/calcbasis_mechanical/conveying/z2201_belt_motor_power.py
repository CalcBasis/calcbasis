"""mechanical/Z-2201 — motor power of a belt conveyor."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import POWER, belt_code, scope_error

CALC_ID = "mechanical/Z-2201"


def _formula(v, ctx):
    force = v["drive_force"]
    if v["trippers"]:
        if v["tripper_factor"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: trippers need tripper_factor.", hint="See tables 13 and 14 of the code."
            )
        if force < 0.0:
            raise scope_error(
                CALC_ID, "the tripper factor holds only for a belt that is driven.", "Leave the trippers out."
            )
        force *= 1.0 + v["trippers"] * v["tripper_factor"]
    absorbed = (force + v["pulley_losses"] / 1000.0) * v["speed"]
    motor = absorbed / v["drive_efficiency"] if absorbed >= 0.0 else absorbed * v["feedback_efficiency"]
    out = {
        "motor_power": motor,
        "motor_rating": v["reserve"] * abs(motor),
        "absorbed_power": absorbed,
        "force_with_trippers": force,
    }
    if absorbed < 0.0:
        ctx.warn("regenerative", "The belt drives the motor: it runs as a generator and the conveyor needs a brake.")
    elif v["motor_efficiency"] is not None:
        mains = motor / v["motor_efficiency"]
        if v["running_hours"] is not None:
            out["yearly_energy"] = mains * v["running_hours"]
        if v["flow"] is not None and v["length"] is not None:
            out["specific_energy"] = mains / (v["flow"] * v["length"] / 1000.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Motor power of a belt conveyor",
        version="1.0.0",
        summary="Shaft power of the motor from the drive force, the losses at the drive pulley, trippers and the efficiency of the drive, also for downhill belts that feed power back, with the energy per year.",
        keywords=(
            "belt conveyor motor power",
            "drive efficiency",
            "regenerative conveyor",
            "tripper power",
            "energy per tonne kilometre",
            "带式输送机功率",
            "电机功率",
            "传动效率",
            "下运输送机发电",
            "卸料车附加功率",
            "吨公里电耗",
        ),
        inputs=(
            Param(
                "drive_force",
                "Force of the drive on the belt, negative if the belt drives the motor.",
                unit="kN",
                symbol="T_E",
            ),
            Param(
                "speed", "Speed of the belt or chain.", unit="m/s", symbol="V", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "pulley_losses",
                "Wrap and bearing resistance of the drive pulleys.",
                unit="N",
                symbol="R_d",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "drive_efficiency",
                "Efficiency from the motor shaft to the drive pulley. The code names up to 0.98 for one helical gear stage, 0.96 for two, 0.94 for three, 0.95 for V-belts.",
                symbol="η_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "feedback_efficiency",
                "Efficiency when the belt drives the motor.",
                symbol="η_2",
                required=False,
                default=1.0,
                default_reason="safe value for the size of the motor and brake",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "trippers",
                "Trippers in use.",
                symbol="n_t",
                required=False,
                default=0,
                default_reason="none",
                hard_min=0.0,
                whole=True,
            ),
            Param(
                "tripper_factor",
                "Extra force for each tripper as a share of the drive force; 0.06 to 0.54 in the tables of the code.",
                symbol="β",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "reserve",
                "Reserve of the motor.",
                symbol="k",
                required=False,
                default=1.0,
                default_reason="no reserve",
                hard_min=1.0,
            ),
            Param(
                "motor_efficiency",
                "Efficiency of the motor, for the energy.",
                symbol="η_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "running_hours",
                "Hours per year at this load.",
                unit="hour",
                symbol="t_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=8784.0,
            ),
            Param(
                "flow",
                "Mass flow, for the specific energy.",
                unit="t/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the conveyor, for the specific energy.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("motor_power", "Power at the motor shaft, negative when it brakes.", "kW", "P_M"),
            Output("motor_rating", "Smallest motor with the reserve.", "kW", "P_N"),
            Output("absorbed_power", "Power at the drive shaft.", "kW", "P_A"),
            Output("force_with_trippers", "Drive force with the trippers.", "kN", "T_Et"),
            Output("yearly_energy", "Electricity per year; not given for a braking motor.", "kWh", "E_a"),
            Output("specific_energy", "Electricity per tonne and kilometre.", "kWh/(t*km)", "e"),
        ),
        formulas=(
            "T_Et = T_E·(1 + n_t·β)",
            "P_A = (T_Et + R_d)·V",
            "P_M = P_A/η_1, or P_A·η_2 when P_A < 0",
            "P_N = k·|P_M|, E_a = P_M·t_a/η_m, e = P_M/(η_m·Q·L)",
        ),
        assumptions=("The load is steady; starting is not included.",),
        limitations=(
            "The motor must also start the loaded belt; check the start apart.",
            "For a downhill belt also calculate the empty belt, which may need more motor power than the full one gives back.",
        ),
        sources=(
            belt_code(
                "Clause 8.5.3, equations 25 to 29, table 12",
                "Read for the power, the efficiencies and the tripper factor.",
            ),
            POWER,
        ),
        related=(
            "mechanical/Z-2101",
            "mechanical/Z-2106",
            "mechanical/Z-3001",
            "mechanical/M-7303",
            "mechanical/M-4712",
        ),
        formula=_formula,
    )
)
