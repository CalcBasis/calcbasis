"""mechanical/M-7209 — holding and stopping a hoisted load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import GRAVITY, positive, whole
from ._strength import optional

CALC_ID = "mechanical/M-7209"
LOWERING = Source(
    title="Load on a rope drum with a brake on the fast shaft",
    license_status="own_derivation",
    note="Going down, the load drives the gear, so friction in rope drive and gear helps the brake: the load torque at the brake is m·g·r·η/i. When the "
    "motor is switched off the load speeds up until the brake grips, and then the brake torque less the load torque stops all moving parts.",
)


def _formula(v, ctx):
    falls = whole(CALC_ID, v["rope_falls"], "the number of rope falls", 1)
    brakes = whole(CALC_ID, v["brakes"], "the number of brakes", 1)
    arm = v["drum_diameter"] / 2e3 / (falls * v["gear_ratio"])  # way of the load per radian of the brake shaft, m
    share = v["efficiency"] / 100.0
    load = v["load_mass"] * GRAVITY * arm * share
    brake = v["brake_torque"] * brakes
    out = {
        "load_torque": load,
        "holding_safety": brake / load,
        "single_brake_safety": v["brake_torque"] / load,
        "safety_without_friction": brake * share / load,
        "drum_torque": v["load_mass"] * GRAVITY * v["drum_diameter"] / 2e6 / falls,
        "rope_force": v["load_mass"] * GRAVITY / falls / 1e3,
    }
    if v["required_safety"] is not None:
        out["brake_torque_needed"] = v["required_safety"] * load / brakes
        if out["holding_safety"] < v["required_safety"] * (1.0 - 1e-9):
            ctx.warn("brake_weak", "The holding safety is below the required one.")
    if brake <= load * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the brake torque of {brake:.4g} N·m does not hold the load torque of {load:.4g} N·m.",
            hint="Use a stronger brake or more gear ratio.",
        )
    if v["lowering_speed"] is None:
        return out
    if v["fast_inertia"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: fast_inertia is needed for the stopping distance.",
            hint="Give the moment of inertia of motor, coupling and brake disc on the brake shaft.",
        )
    speed = v["lowering_speed"] / 60.0  # m/s
    omega = speed / arm
    inertia = v["fast_inertia"] + v["load_mass"] * arm**2 * share
    delay = v["brake_delay"]
    gain = load / inertia
    fastest = omega + gain * delay
    slow = (brake - load) / inertia
    time = fastest / slow
    way = arm * (omega * delay + gain * delay**2 / 2.0 + fastest * time / 2.0)
    work = brake * fastest * time / 2.0
    out.update(
        shaft_speed=omega * 30.0 / math.pi,
        largest_speed=fastest * 30.0 / math.pi,
        stopping_time=delay + time,
        stopping_distance=way * 1e3,
        load_deceleration=slow * arm,
        rope_factor=1.0 + slow * arm / GRAVITY,
        brake_work=work / 1e3,
    )
    if v["stops_per_hour"] is not None:
        out["mean_heat"] = work * v["stops_per_hour"] / 3600.0
    if v["speed_limit"] is not None and out["largest_speed"] > v["speed_limit"] * (1.0 + 1e-9):
        ctx.warn("overspeed", "The motor passes its largest speed before the brake grips. Shorten the delay.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hoist brake: holding safety and stopping distance",
        version="1.0.0",
        summary="Safety with which the brake of a hoist holds the load, and time, distance, speed peak and heat when it stops a load that is being lowered.",
        keywords=(
            "hoist brake",
            "crane brake torque",
            "holding brake safety factor",
            "lowering brake",
            "load holding brake",
            "stopping distance hoist",
            "起升机构制动",
            "起重机制动力矩",
            "制动安全系数",
            "提升制动器",
            "下降制动距离",
        ),
        inputs=(
            positive("load_mass", "Mass of the load with hook block.", "kg", "m"),
            positive("drum_diameter", "Diameter of the drum to the middle of the rope.", "mm", "D"),
            Param(
                "rope_falls",
                "Falls of rope that carry the load for one rope on the drum.",
                unit="1",
                symbol="a",
                default=1.0,
                default_reason="rope straight to the load",
                hard_min=1.0,
            ),
            positive("gear_ratio", "Ratio of brake shaft to drum.", None, "i"),
            positive(
                "efficiency",
                "Efficiency of rope drive and gear together, from the load to the brake.",
                "percent",
                "η",
                hard_max=100.0,
            ),
            positive("brake_torque", "Smallest braking torque of one brake on its shaft.", "N*m", "T_B"),
            Param(
                "brakes",
                "Number of brakes.",
                unit="1",
                symbol="n_B",
                default=1.0,
                default_reason="one brake",
                hard_min=1.0,
            ),
            optional("required_safety", "Required holding safety, from the rules that apply.", None, "S_req"),
            optional("lowering_speed", "Speed of the load going down.", "m/min", "v"),
            optional(
                "fast_inertia",
                "Moment of inertia on the brake shaft: motor, coupling, brake disc, gear.",
                "kg*m**2",
                "J",
            ),
            Param(
                "brake_delay",
                "Time from switching off the motor until the brake grips.",
                unit="s",
                symbol="t_d",
                default=0.0,
                default_reason="brake grips at once; real brakes need some tenths of a second",
                hard_min=0.0,
            ),
            optional("stops_per_hour", "Stops per hour.", "1/h", "z"),
            optional("speed_limit", "Largest allowed speed of the motor.", "rpm", "n_zul"),
        ),
        outputs=(
            Output("holding_safety", "Brake torque over load torque.", "1", "S"),
            Output("single_brake_safety", "The same with one brake only.", "1", "S_1"),
            Output("safety_without_friction", "Holding safety when friction does not help.", "1", "S_0"),
            Output("load_torque", "Load torque at the brake.", "N*m", "T_L"),
            Output("brake_torque_needed", "Torque of each brake for the required safety.", "N*m", "T_req"),
            Output("stopping_distance", "Way of the load until it stands.", "mm", "s"),
            Output("stopping_time", "Time until the load stands.", "s", "t"),
            Output("shaft_speed", "Speed of the brake shaft before.", "rpm", "n_0"),
            Output("largest_speed", "Largest speed of the brake shaft.", "rpm", "n_max"),
            Output("load_deceleration", "Deceleration of the load.", "m/s**2", "b"),
            Output("rope_factor", "Rope force in braking over that at rest.", "1", "φ"),
            Output("brake_work", "Friction work of one stop, all brakes.", "kJ", "W"),
            Output("mean_heat", "Mean heat flow into the brakes.", "W", "P"),
            Output("drum_torque", "Torque of the load on the drum.", "kN*m", "T_D"),
            Output("rope_force", "Force in the rope at rest, without friction.", "kN", "F"),
        ),
        formulas=(
            "r = D/(2·a·i), T_L = m·g·r·η, S = n_B·T_B/T_L, S_1 = T_B/T_L, S_0 = S·η",
            "ω_0 = v/r, J_t = J + m·r²·η, ω_max = ω_0 + T_L·t_d/J_t",
            "t_B = J_t·ω_max/(n_B·T_B − T_L), t = t_d + t_B",
            "s = r·(ω_0·t_d + T_L·t_d²/(2·J_t) + ω_max·t_B/2)",
            "b = r·(n_B·T_B − T_L)/J_t, φ = 1 + b/g, W = n_B·T_B·ω_max·t_B/2, P = z·W",
            "T_D = m·g·D/(2·a), F = m·g/a, T_req = S_req·T_L/n_B",
        ),
        assumptions=(
            "The motor gives no torque after it is switched off.",
            "The brake torque is there at once and constant; the rope does not stretch.",
        ),
        limitations=(
            "The brake on the fast shaft does not help when the gear or the shaft breaks. Dangerous loads need a brake on the drum.",
            "The rules for cranes and lifts give the safety and the test loads; they are not included.",
            "For a drum with two ropes enter half of the load.",
        ),
        sources=(LOWERING,),
        related=("mechanical/M-7206", "mechanical/M-7207", "mechanical/M-7201"),
        formula=_formula,
    )
)
