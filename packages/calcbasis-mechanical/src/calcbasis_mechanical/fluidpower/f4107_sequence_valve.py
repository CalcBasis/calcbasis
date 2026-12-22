"""mechanical/F-4107 — sequence valve setting."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import pressure
from ._oil import positive

CALC_ID = "mechanical/F-4107"

SEQUENCE = Source(
    title="CalcBasis derivation: two movements one after the other by pressure",
    license_status="own_derivation",
    note="The valve must stay shut while the first cylinder moves and must be open before the relief valve lets oil go.",
)


def _formula(v, ctx):
    reserve, override = v["reserve"], v["override"]
    least = max(v["first_motion_pressure"], v["clamping_pressure"]) + reserve
    most = v["relief_setting"] - override - reserve
    setting = v["set_pressure"] if v["set_pressure"] is not None else least
    if most < least - 1e-9:
        ctx.warn(
            "no_room_for_the_setting",
            "First movement, sequence valve and relief valve lie too close together: raise the relief setting or take a "
            "larger first cylinder.",
        )
    elif setting < least - 1e-9:
        ctx.warn("second_cylinder_starts_early", "The setting is too low: the second cylinder can start too soon.")
    elif setting > most + 1e-9:
        ctx.warn("relief_valve_opens_first", "The setting is too high: oil can go over the relief valve.")
    if v["second_motion_pressure"] + v["valve_drop"] + reserve > v["relief_setting"] + 1e-9:
        ctx.warn("second_load_too_high", "The second cylinder needs more pressure than the relief valve leaves.")
    upstream = max(setting + override, v["second_motion_pressure"] + v["valve_drop"])
    lost = upstream - v["second_motion_pressure"]
    out = {
        "least_setting": least,
        "highest_setting": most,
        "used_setting": setting,
        "pressure_before_valve": upstream,
        "valve_loss_pressure": lost,
    }
    if v["flow"] is not None:
        out["power_loss"] = lost * v["flow"] / 600.0
        out["loss_share"] = lost / upstream
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sequence valve setting: window between first movement and relief valve",
        version="1.0.0",
        summary=(
            "Lowest and highest setting of a sequence valve so that the second cylinder starts only after the "
            "first has finished or clamped, and before the relief valve opens, with the pressure and the power "
            "lost during the second movement."
        ),
        keywords=(
            "sequence valve setting",
            "second cylinder starts after the first",
            "clamp then drill circuit",
            "sequence valve power loss",
            "pressure-dependent sequence",
            "顺序阀",
            "顺序阀调定压力",
            "先夹紧后加工",
            "顺序动作回路",
            "卸荷阀设定",
        ),
        inputs=(
            positive("first_motion_pressure", "Highest pressure in the first cylinder while it moves.", "bar", "p_A"),
            positive("second_motion_pressure", "Highest pressure in the second cylinder while it moves.", "bar", "p_B"),
            positive("relief_setting", "Pressure at which the relief valve starts to open.", "bar", "p_R"),
            positive(
                "reserve", "Distance to keep between the settings, against scatter and pressure peaks.", "bar", "Δp_s"
            ),
            pressure(
                "clamping_pressure",
                "Pressure the first cylinder must hold before the second one starts.",
                "p_K",
                required=False,
                default=0.0,
                default_reason="no clamping",
            ),
            Param(
                "override",
                "Rise of the pressure from the opening of the sequence valve to its full flow.",
                unit="bar",
                symbol="Δp_u",
                required=False,
                default=0.0,
                default_reason="flat valve",
                hard_min=0.0,
            ),
            Param(
                "valve_drop",
                "Pressure drop of the fully open valve.",
                unit="bar",
                symbol="Δp_o",
                required=False,
                default=0.0,
                default_reason="small against the setting",
                hard_min=0.0,
            ),
            pressure("set_pressure", "Setting to check; without it the lowest one is used.", "p_f", required=False),
            positive("flow", "Flow to the second cylinder, to get the lost power.", "L/min", "Q", required=False),
        ),
        outputs=(
            Output("least_setting", "Lowest setting: above the first movement and the clamping.", "bar", "p_min"),
            Output("highest_setting", "Highest setting: below the relief valve.", "bar", "p_max"),
            Output("used_setting", "Setting used for the values below.", "bar", "p_e"),
            Output("pressure_before_valve", "Pressure at the pump during the second movement.", "bar", "p_P"),
            Output("valve_loss_pressure", "Pressure the valve takes away.", "bar", "Δp_V"),
            Output("power_loss", "Power turned into heat in the valve.", "kW", "P_V"),
            Output("loss_share", "Share of the pump power lost in the valve.", "1", "x_V"),
        ),
        formulas=(
            "p_min = max(p_A, p_K) + Δp_s",
            "p_max = p_R − Δp_u − Δp_s",
            "p_P = max(p_e + Δp_u, p_B + Δp_o)",
            "Δp_V = p_P − p_B",
            "P_V = Δp_V·Q, x_V = Δp_V/p_P",
        ),
        assumptions=(
            ("The valve is opened by the pressure in front of it and drains its spring chamber to the tank."),
        ),
        limitations=(
            (
                "A sequence by pressure can start early when the first cylinder jams: where that is dangerous, "
                "take a limit switch."
            ),
            ("The first cylinder keeps its pressure only as long as the pressure in front of the valve does."),
        ),
        sources=(SEQUENCE,),
        related=(
            "mechanical/F-4101",
            "mechanical/F-4106",
            "mechanical/F-8004",
            "mechanical/F-3006",
        ),
        formula=_formula,
    )
)
