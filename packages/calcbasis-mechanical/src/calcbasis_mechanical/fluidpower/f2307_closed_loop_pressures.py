"""mechanical/F-2307 — pressure settings of a closed hydrostatic circuit."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

DANFOSS_LOOP = Source(
    title="Hydrostatic pumps and motors, applications manual",
    publisher="Danfoss",
    license_status="method_cited",
    section="Pages 12, 14, 20, 22, 28 and 29",
    url="https://assets.danfoss.com/documents/latest/284995/BC152886483346en-000202.pdf",
    note="Read for the distances between the settings: relief valve 70 bar above the pressure override, internal limiters "
    "of ganged pumps and the relief valve 35 bar above a remote limiter, and for the advice that the highest pressure "
    "should be reached in less than 2 % of the time.",
)

CALC_ID = "mechanical/F-2307"


def _formula(v, ctx):
    limiter = v["limiter_pressure"]
    gap = v["relief_distance"] if v["relief_distance"] is not None else (70.0 if v["limiter"] == "internal" else 35.0)
    relief = limiter + gap
    if limiter <= v["charge_pressure"]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressure limiter must lie above the charge pressure. No result is returned.",
            hint="limiter_pressure is the highest working pressure of the loop.",
        )
    out = {"relief_setting": relief, "distance_used": gap, "working_difference": limiter - v["charge_pressure"]}
    if v["limiter"] == "remote":
        out["internal_limiter_setting"] = limiter + 35.0
    if v["working_pressure"] is not None:
        out["reserve_to_limiter"] = limiter - v["working_pressure"]
        if out["reserve_to_limiter"] <= 0.0:
            ctx.warn("limiter_in_service", "The pump would cut its flow at the normal working pressure.")
    if v["rated_pressure"] is not None:
        out["use_of_rated_pressure"] = relief / v["rated_pressure"]
        if relief > v["rated_pressure"] * (1.0 + 1e-9):
            ctx.warn(
                "above_rated_pressure",
                "The relief valve would open above the pressure the machines are rated for: lower both settings.",
            )
    if v["pump_flow"] is not None:
        out["relief_heat"] = (relief - v["charge_pressure"]) * v["pump_flow"] / 600.0
        if v["limiter_flow"] is not None:
            out["limiter_heat"] = (limiter - v["charge_pressure"]) * v["limiter_flow"] / 600.0
    if v["motor_displacement"] is not None:
        out["motor_torque"] = (
            (limiter - v["charge_pressure"]) * v["motor_displacement"] / (20.0 * math.pi) * v["motor_efficiency"]
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Closed hydrostatic loop: pressure limiter and relief valve settings",
        version="1.0.0",
        summary=(
            "Settings of the high-pressure relief valves above the pressure limiter of a closed hydrostatic loop, "
            "with the motor torque at the limiter, the check against the rated pressure and the heat when the "
            "relief valve blows instead of the pump cutting its flow."
        ),
        keywords=(
            "closed loop pressure limiter setting",
            "high pressure relief valve hydrostatic",
            "pressure cut-off setting pump",
            "pressure override setting",
            "hydrostatic transmission relief setting",
            "闭式回路 高压溢流阀 设定",
            "压力切断 设定",
            "闭式泵 压力限制",
            "静液压 溢流阀 压力差",
            "压力切断阀",
        ),
        inputs=(
            positive(
                "limiter_pressure",
                "Setting of the pressure limiter (cut-off): the highest pressure of the loop.",
                "bar",
                "p_L",
            ),
            Param(
                "limiter",
                "internal: limiter in the pump. remote: limiter outside, also for several pumps on one loop.",
                kind="choice",
                choices=("internal", "remote"),
                required=False,
                default="internal",
                default_reason="usual pump",
            ),
            positive(
                "relief_distance",
                "Relief valve above the limiter, if the maker gives another value.",
                "bar",
                "Δp_R",
                required=False,
            ),
            Param(
                "charge_pressure",
                "Pressure on the low side of the loop.",
                unit="bar",
                symbol="p_S",
                required=False,
                default=20.0,
                default_reason="common charge pressure",
                hard_min=0.0,
            ),
            positive("working_pressure", "Pressure in normal work.", "bar", "p_w", required=False),
            positive("rated_pressure", "Highest pressure pump and motor are rated for.", "bar", "p_N", required=False),
            positive("pump_flow", "Flow of the pump in the loop.", "L/min", "Q", required=False),
            positive(
                "limiter_flow",
                "Flow the pump still gives when the limiter has cut in: the leakage.",
                "L/min",
                "Q_L",
                required=False,
            ),
            positive("motor_displacement", "Displacement of the motor.", "cm**3/rev", "V_M", required=False),
            Param(
                "motor_efficiency",
                "Mechanical efficiency of the motor.",
                symbol="η_m",
                required=False,
                default=1.0,
                default_reason="torque without friction",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("relief_setting", "Setting of the high-pressure relief valves.", "bar", "p_R"),
            Output("distance_used", "Distance between relief valve and limiter.", "bar", "Δp_R1"),
            Output("internal_limiter_setting", "Setting of the limiter in each pump with a remote one.", "bar", "p_Li"),
            Output("working_difference", "Pressure difference over the motor at the limiter.", "bar", "Δp"),
            Output("reserve_to_limiter", "Limiter above the normal working pressure.", "bar", "Δp_w"),
            Output("use_of_rated_pressure", "Relief setting over the rated pressure.", "1", "x_N"),
            Output("relief_heat", "Heat when the whole flow goes over the relief valve.", "kW", "P_R"),
            Output("limiter_heat", "Heat when the pump has cut its flow back.", "kW", "P_L"),
            Output("motor_torque", "Torque of the motor at the limiter.", "N*m", "T_M"),
        ),
        formulas=(
            "p_R = p_L + Δp_R1, Δp_R1 = 70 bar internal, 35 bar remote",
            "p_Li = p_L + 35 bar",
            "Δp = p_L − p_S, Δp_w = p_L − p_w",
            "x_N = p_R/p_N",
            "P_R = (p_R − p_S)·Q, P_L = (p_L − p_S)·Q_L",
            "T_M = Δp·V_M·η_m/(2π)",
        ),
        assumptions=(
            (
                "The gauge pressures are those of the high side of the loop; the relief valve lets the oil over "
                "to the low side."
            ),
        ),
        limitations=(
            ("The distances are those of one maker. Another pump may ask for 20 to 50 bar: its data sheet counts."),
            (
                "The relief valves catch peaks and cannot carry the full flow for long. By the same source the "
                "highest pressure should be reached in less than 2 % of the time."
            ),
        ),
        sources=(DANFOSS_LOOP,),
        related=(
            "mechanical/F-2303",
            "mechanical/F-2301",
            "mechanical/F-2305",
        ),
        formula=_formula,
    )
)
