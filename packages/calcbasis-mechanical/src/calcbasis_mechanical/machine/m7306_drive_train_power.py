"""mechanical/M-7306 — efficiency, speed, torque and power along a drive train."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._motion import RPM

CALC_ID = "mechanical/M-7306"

CHAIN = Source(
    title="Power and losses of transmissions in a row",
    license_status="own_derivation",
    note="Every stage passes on its efficiency times the power it gets, so the efficiencies multiply, and so do the ratios.",
)


def _formula(v, ctx):
    given = [name for name in ("load_power", "load_torque", "load_speed") if v[name] is not None]
    if len(given) != 2:
        raise CalcError(
            "missing_input" if len(given) < 2 else "conflicting_inputs",
            f"{CALC_ID}: two of load_power, load_torque and load_speed are needed, {len(given)} given.",
            hint="Give two of them; the third follows from P = T·ω.",
        )
    if v["load_power"] is None:
        torque, omega = v["load_torque"], v["load_speed"] * RPM
        power = torque * omega
    elif v["load_torque"] is None:
        power, omega = 1000.0 * v["load_power"], v["load_speed"] * RPM
        torque = power / omega
    else:
        power, torque = 1000.0 * v["load_power"], v["load_torque"]
        omega = power / torque
    total = ratio = 1.0
    worst = 1.0
    for row in v["stages"]:
        total *= row["efficiency"] ** row["count"]
        ratio *= row["ratio"] ** row["count"]
        worst = min(worst, row["efficiency"])
    needed = power / total
    result = {
        "efficiency": 100.0 * total,
        "total_ratio": ratio,
        "input_power": needed / 1000.0,
        "input_speed": omega * ratio / RPM,
        "input_torque": torque / ratio / total,
        "output_power": power / 1000.0,
        "output_torque": torque,
        "output_speed": omega / RPM,
        "lost_power": (needed - power) / 1000.0,
        "design_power": needed * v["service_factor"] / 1000.0,
    }
    if v["motor_power"] is not None:
        result["power_utilization"] = 100.0 * needed * v["service_factor"] / 1000.0 / v["motor_power"]
        if result["power_utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "motor_too_small",
                f"The drive needs {result['design_power']:.4g} kW, more than the motor with {v['motor_power']:g} kW.",
            )
    if v["motor_efficiency"] is not None:
        result["electrical_power"] = needed / v["motor_efficiency"] / 1000.0
    if worst < 0.5:
        ctx.warn(
            "self_locking",
            "One stage has an efficiency below 50 %. Such a worm or screw is usually self-locking and cannot be driven from the "
            "load side.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Drive train efficiency and motor power",
        version="1.0.0",
        summary=(
            "Total efficiency and ratio of transmissions in a row, and the speed, torque and power that the motor has to deliver "
            "for a given load."
        ),
        keywords=(
            "drive train efficiency",
            "overall efficiency",
            "required motor power",
            "transmission losses",
            "传动总效率",
            "电机功率",
            "传动装置总效率",
            "所需功率",
        ),
        inputs=(
            positive(
                "load_power", "Power at the load. Give two of power, torque and speed.", "kW", "P_L", required=False
            ),
            positive("load_torque", "Torque at the load.", "N*m", "T_L", required=False),
            positive("load_speed", "Speed of the load.", "rpm", "n_L", required=False),
            Param(
                "stages",
                "Everything between motor and load: gear stages, belts, chains, couplings, bearings and seals.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    Param(
                        "efficiency",
                        "Efficiency of one stage.",
                        symbol="η_j",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=1.0,
                    ),
                    positive(
                        "ratio",
                        "Speed on the motor side over speed on the load side.",
                        None,
                        "i_j",
                        required=False,
                        default=1.0,
                        default_reason="no change of speed",
                    ),
                    Param(
                        "count",
                        "Number of equal stages in a row.",
                        symbol="N_j",
                        default=1,
                        default_reason="one stage",
                        hard_min=1,
                        hard_max=100,
                        whole=True,
                    ),
                ),
            ),
            positive(
                "service_factor",
                "Factor on the power for shocks and reserve.",
                None,
                "K",
                required=False,
                default=1.0,
                default_reason="no reserve",
            ),
            positive("motor_power", "Rated power of the chosen motor.", "kW", "P_N", required=False),
            Param(
                "motor_efficiency",
                "Efficiency of the motor, for the electrical power.",
                symbol="η_M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("input_power", "Power that the motor has to give.", "kW", "P_M"),
            Output("design_power", "This power with the service factor.", "kW", "P_d"),
            Output("power_utilization", "Design power over the rated one.", "percent", "U"),
            Output("input_speed", "Speed of the motor.", "rpm", "n_M"),
            Output("input_torque", "Torque of the motor.", "N*m", "T_M"),
            Output("efficiency", "Total efficiency.", "percent", "η"),
            Output("total_ratio", "Total ratio.", "1", "i"),
            Output("lost_power", "Power lost as heat between motor and load.", "kW", "P_V"),
            Output("electrical_power", "Electrical power of the motor.", "kW", "P_e"),
            Output("output_power", "Power at the load.", "kW", "P_L"),
            Output("output_torque", "Torque at the load.", "N*m", "T_L"),
            Output("output_speed", "Speed of the load.", "rpm", "n_L"),
        ),
        formulas=(
            "η = Π η_j^N_j, i = Π i_j^N_j",
            "P_L = T_L·π·n_L/30, P_M = P_L/η, P_V = P_M − P_L",
            "n_M = i·n_L, T_M = T_L/(i·η)",
            "P_d = K·P_M, P_e = P_M/η_M",
        ),
        assumptions=("Steady running, with the efficiency of every stage at this load.",),
        limitations=(
            "At part load the efficiency falls, because bearings, seals and oil churning lose power without load too.",
            "Starting needs extra torque; see mechanical/M-7303.",
        ),
        sources=(CHAIN,),
        related=("mechanical/M-7305", "mechanical/M-7307", "mechanical/M-4504"),
        formula=_formula,
    )
)
