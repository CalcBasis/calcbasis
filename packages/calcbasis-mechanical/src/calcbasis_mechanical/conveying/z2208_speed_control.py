"""mechanical/Z-2208 — energy saved by a belt speed that follows the flow."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import FLOW_STEP, SPEED_CONTROL, G, scope_error

CALC_ID = "mechanical/Z-2208"


def _formula(v, ctx):
    rows, full, least = v["operation"], v["full_speed"], v["least_speed"]
    hours = sum(r["hours"] for r in rows)
    if hours <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the hours add up to nothing.", hint="Give hours above zero.")
    if least > full:
        raise CalcError("invalid_value", f"{CALC_ID}: least_speed is above full_speed.", hint="Check both speeds.")
    if any(r["flow"] > v["design_flow"] * (1.0 + 1e-9) for r in rows):
        raise scope_error(CALC_ID, "a flow is above the design flow.", "Raise design_flow or lower that flow.")
    drag = v["length_coefficient"] * v["friction"] * v["length"] * G

    def power(flow, speed):  # W at the drive pulley
        moving = (drag * v["moving_mass"] + 1000.0 * v["special_force"]) * speed
        return moving + flow / 3.6 * (drag + G * v["lift"])

    fixed = controlled = way = 0.0
    for r in rows:
        speed = max(least, full * r["flow"] / v["design_flow"])
        one, two = power(r["flow"], full), power(r["flow"], speed)
        if min(one, two) < 0.0:
            raise scope_error(
                CALC_ID, "the load drives the belt at one of the flows.", "Use this for motoring belts only."
            )
        fixed += r["hours"] * one / v["efficiency_fixed"] / 1e6
        controlled += r["hours"] * two / v["efficiency_controlled"] / 1e6
        way += r["hours"] * speed
    if controlled > fixed:
        ctx.warn("no_saving", "The losses of the converter are larger than what the lower speed saves.")
    return {
        "fixed_energy": fixed,
        "controlled_energy": controlled,
        "saving": fixed - controlled,
        "saving_share": (fixed - controlled) / fixed,
        "mean_speed": way / hours,
        "mean_filling": sum(r["hours"] * r["flow"] for r in rows) / hours / v["design_flow"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Energy saved by a belt speed that follows the flow",
        version="1.0.0",
        summary="Yearly energy of a belt conveyor at constant speed and at a speed that keeps the belt equally full, for a list of flows and hours, with a least speed and the efficiency of both drives.",
        keywords=(
            "variable speed conveyor",
            "speed control",
            "energy saving",
            "variable frequency drive",
            "part load",
            "变带速",
            "调速",
            "变频节能",
            "节能量",
            "部分负荷",
        ),
        inputs=(
            Param(
                "operation",
                "Flows and their hours per year.",
                kind="table",
                fields=(*FLOW_STEP,),
                min_rows=1,
                max_rows=30,
            ),
            Param(
                "full_speed",
                "Belt speed at constant speed.",
                unit="m/s",
                symbol="v_N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_flow",
                "Flow that fills the belt at this speed.",
                unit="t/h",
                symbol="Q_N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "least_speed",
                "Lowest speed of the controlled drive.",
                unit="m/s",
                symbol="v_min",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("length", "Length of the conveyor.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "lift",
                "Lift, positive upwards.",
                unit="m",
                symbol="H",
                required=False,
                default=0.0,
                default_reason="level conveyor",
            ),
            Param(
                "friction",
                "Artificial friction coefficient f.",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "length_coefficient",
                "Coefficient C for secondary resistances.",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "moving_mass",
                "Mass per length of both belt strands and all rotating idler parts.",
                unit="kg/m",
                symbol="m_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "special_force",
                "Special resistances that do not change with the load.",
                unit="kN",
                symbol="F_S",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "efficiency_fixed",
                "Efficiency of drive and motor at constant speed.",
                symbol="η_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "efficiency_controlled",
                "Efficiency with the converter.",
                symbol="η_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("fixed_energy", "Energy per year at constant speed.", "MWh", "E_1"),
            Output("controlled_energy", "Energy per year with speed control.", "MWh", "E_2"),
            Output("saving", "Energy saved per year.", "MWh", "E_s"),
            Output("saving_share", "This saving over the energy at constant speed.", "1", "s_E"),
            Output("mean_speed", "Mean controlled speed over the hours.", "m/s", "v_m"),
            Output("mean_filling", "Mean filling at constant speed over the hours.", "1", "φ_m"),
        ),
        formulas=(
            "v_j = max(v_min, v_N·Q_j/Q_N)",
            "P_j(v) = [C·f·L·g·(m_0 + Q_j/(3.6·v)) + 1000·F_S]·v + Q_j·g·H/3.6",
            "E_1 = Σ_j h_j·P_j(v_N)/η_1, E_2 = Σ_j h_j·P_j(v_j)/η_2",
        ),
        assumptions=(
            "The friction coefficient stays the same at all speeds and loads.",
            "The belt runs in all the hours given, also those with no flow.",
        ),
        limitations=(
            "A fuller, slower belt often has a slightly higher friction coefficient, so the real saving is smaller. Measurements decide.",
            "Lower speed means higher load per idler and longer changes of speed: check slip and tension when the speed changes.",
        ),
        sources=(SPEED_CONTROL,),
        related=(
            "mechanical/Z-2101",
            "mechanical/Z-2201",
            "mechanical/Z-2209",
            "mechanical/Z-1104",
        ),
        formula=_formula,
    )
)
