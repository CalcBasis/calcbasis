"""mechanical/M-7001 — torque for the selection of a shaft coupling."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._coupling import COUPLING, inertia, omega
from ._drive import exactly_one, positive

CALC_ID = "mechanical/M-7001"


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "power", "torque")
    turn = omega(v["speed"])
    nominal = v["torque"] if given == "torque" else v["power"] * 1000.0 / turn
    design = v["service_factor"] * nominal
    out = {"nominal_torque": nominal, "transmitted_power": nominal * turn / 1000.0, "design_torque": design}
    if v["rated_torque"] is not None:
        out["utilization"] = design / v["rated_torque"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("rated_torque_exceeded", "The design torque is larger than the rated torque of the coupling.")
    start = (v["starting_torque"], v["motor_inertia"], v["load_inertia"])
    if any(x is not None for x in start):
        if any(x is None for x in start):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the starting torque at the coupling needs three inputs.",
                hint="Give starting_torque, motor_inertia and load_inertia, or none of them.",
            )
        drive, motor, load = start
        held = v["starting_load"]
        steady = (drive * load + held * motor) / (motor + load)
        out["mean_start_torque"] = steady
        out["peak_start_torque"] = v["shock_factor"] * steady
        if v["maximum_torque"] is not None:
            out["peak_utilization"] = out["peak_start_torque"] / v["maximum_torque"]
            if out["peak_utilization"] > 1.0 + 1e-9:
                ctx.warn("maximum_torque_exceeded", "The torque peak at the start is above the limit of the coupling.")
    elif v["maximum_torque"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: maximum_torque is given without the data of the start.",
            hint="Give starting_torque, motor_inertia and load_inertia too, or leave maximum_torque out.",
        )
    if v["maximum_speed"] is not None:
        out["speed_utilization"] = v["speed"] / v["maximum_speed"]
        if out["speed_utilization"] > 1.0 + 1e-9:
            ctx.warn("maximum_speed_exceeded", "The coupling turns faster than its catalogue allows.")
    if v["service_factor"] < 1.0:
        ctx.warn(
            "low_service_factor", "A service factor below 1 leaves no reserve for shocks of the drive or the load."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shaft coupling selection: design torque",
        version="1.0.0",
        summary="Design torque of a shaft coupling from power, speed and service factor, the torque peak at the start and the "
        "comparison with the catalogue values of the coupling.",
        keywords=(
            "coupling selection",
            "coupling size",
            "service factor",
            "coupling design torque",
            "shaft coupling",
            "联轴器选型",
            "联轴器计算扭矩",
            "工况系数",
            "联轴器",
        ),
        inputs=(
            positive("power", "Power through the coupling. Give either power or torque.", "kW", "P", required=False),
            positive("torque", "Torque of the driven machine, in place of the power.", "N*m", "T", required=False),
            positive("speed", "Speed of the shaft.", "rpm", "n"),
            positive(
                "service_factor",
                "Service factor for drive, load and hours of duty, from the coupling catalogue.",
                None,
                "K",
            ),
            positive(
                "rated_torque", "Rated torque of the coupling, from the catalogue.", "N*m", "T_KN", required=False
            ),
            positive(
                "maximum_torque", "Torque that the coupling stands for short peaks.", "N*m", "T_Kmax", required=False
            ),
            positive("maximum_speed", "Highest speed of the coupling.", "rpm", "n_max", required=False),
            positive("starting_torque", "Largest torque of the motor while it starts.", "N*m", "T_A", required=False),
            inertia("motor_inertia", "Inertia of the motor side, with half of the coupling.", "J_1", required=False),
            inertia("load_inertia", "Inertia of the load side at the speed of the coupling.", "J_2", required=False),
            Param(
                "starting_load",
                "Torque of the driven machine while it starts.",
                unit="N*m",
                symbol="T_L",
                default=0.0,
                default_reason="the machine starts without load",
                hard_min=0.0,
            ),
            Param(
                "shock_factor",
                "Peak over mean torque at the start: 2 if the motor torque comes at once, 1 if it rises slowly.",
                symbol="S",
                default=2.0,
                default_reason="sudden torque on an elastic coupling without damping",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("design_torque", "Torque for the choice of the coupling.", "N*m", "T_c"),
            Output("nominal_torque", "Torque from the power.", "N*m", "T_N"),
            Output("transmitted_power", "Power through the coupling.", "kW", "P_N"),
            Output("utilization", "Design torque over rated torque.", "1", "u"),
            Output("mean_start_torque", "Torque in the coupling while the drive speeds up.", "N*m", "T_m"),
            Output("peak_start_torque", "Peak of the torque at the start.", "N*m", "T_S"),
            Output("peak_utilization", "Peak torque over its limit.", "1", "u_S"),
            Output("speed_utilization", "Speed over the highest speed.", "1", "u_n"),
        ),
        formulas=(
            "T_N = P/ω, ω = π·n/30, P_N = T_N·ω",
            "T_c = K·T_N, u = T_c/T_KN",
            "T_m = (T_A·J_2 + T_L·J_1)/(J_1 + J_2)",
            "T_S = S·T_m, u_S = T_S/T_Kmax",
            "u_n = n/n_max",
        ),
        assumptions=(
            "The two sides are rigid bodies and the coupling is the only elastic part between them.",
            "The service factor covers shocks, starts per hour and temperature.",
        ),
        limitations=(
            "Service factors are not given here, because each maker fits them to its own couplings.",
            "Check also bore size, misalignment and, for engines or compressors, the vibration with mechanical/M-7009.",
        ),
        sources=(COUPLING,),
        related=("mechanical/M-7009", "mechanical/M-7003", "mechanical/M-7303"),
        formula=_formula,
    )
)
