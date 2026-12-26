"""mechanical/N-5210 — static pressure reset of a variable air volume system."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-5210"


def _formula(v, ctx):
    design_flow, design_pressure = v["design_flow"], v["design_pressure"]
    terminal = v["terminal_pressure"]
    if terminal >= design_pressure:
        raise CalcError(
            "out_of_scope",
            "The most open terminal needs as much pressure as the fixed setpoint, so there is nothing to reset.",
            hint="Give a terminal pressure below the setpoint of the fixed control.",
        )
    efficiency = v["fan_efficiency"]
    floor = v["minimum_setpoint"]

    def setpoint(share):
        value = terminal + (design_pressure - terminal) * share**2
        return max(value, floor) if floor is not None else value

    def power(share, pressure):
        return design_flow * share * pressure / (3600.0 * 1000.0 * efficiency)

    out = {
        "design_power": power(1.0, design_pressure),
        "duct_loss": design_pressure - terminal,
    }
    rows = v["operation"] or ()
    if rows:
        hours = sum(r["hours"] for r in rows)
        fixed = sum(power(r["flow_share"], design_pressure) * r["hours"] for r in rows)
        reset = sum(power(r["flow_share"], setpoint(r["flow_share"])) * r["hours"] for r in rows)
        lowest = min(r["flow_share"] for r in rows)
        out.update(
            {
                "fixed_energy": fixed,
                "reset_energy": reset,
                "saving": fixed - reset,
                "saving_share": (fixed - reset) / fixed if fixed > 0.0 else None,
                "hours": hours,
                "lowest_share": lowest,
                "reset_pressure": setpoint(lowest),
            }
        )
        if hours > 8760.0:
            ctx.warn("over_a_year", "The hours of the table add up to more than a year.")
        if lowest < 0.3:
            ctx.warn(
                "deep_turndown",
                "The system runs below a third of its design flow, where the fan and its drive lose more than "
                "this model allows for, so the saving is reported too large.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Static pressure reset of a variable air volume system and the fan power it saves",
        version="1.0.0",
        summary=(
            "Static pressure a variable air volume fan is held at when the setpoint is reset with the flow "
            "instead of being left fixed: the duct loses pressure with the square of the flow, so the setpoint "
            "may fall to that loss plus what the most open terminal needs, and the fan power, which goes with the "
            "flow times the pressure, falls with it; with the saving over a year worked out from the hours the "
            "system spends at each of the part flows that are given."
        ),
        keywords=(
            "static pressure reset",
            "variable air volume fan",
            "duct static pressure setpoint",
            "fan power saving",
            "part load of a fan",
            "静压重设",
            "变风量系统",
            "静压设定值",
            "风机功率节省",
            "部分负荷风量",
        ),
        inputs=(
            Param(
                "design_flow",
                "Air the system moves at full load.",
                unit="m**3/h",
                symbol="L_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e7,
            ),
            Param(
                "design_pressure",
                "Static pressure the sensor is held at when the setpoint is fixed, which is what the duct needs at full load.",
                unit="Pa",
                symbol="p_d",
                hard_min=10.0,
                hard_max=10000.0,
                default=500.0,
                default_reason="a usual setpoint",
            ),
            Param(
                "terminal_pressure",
                "Pressure the most open terminal needs at its own full flow, which the setpoint can never fall below.",
                unit="Pa",
                symbol="p_t",
                hard_min=0.0,
                hard_max=10000.0,
                default=75.0,
                default_reason="a usual box with its damper wide open",
            ),
            Param(
                "fan_efficiency",
                "Efficiency of the fan with its motor and drive.",
                unit="1",
                symbol="η",
                hard_min=0.1,
                hard_max=0.95,
                default=0.6,
                default_reason="a usual fan with a variable speed drive",
            ),
            Param(
                "operation",
                "Part flows the system runs at and the hours it spends at each of them. Leave the table out to work the design point alone.",
                kind="table",
                min_rows=1,
                max_rows=24,
                required=False,
                fields=(
                    Param(
                        "flow_share",
                        "Flow at this point, as a share of the design flow.",
                        unit="1",
                        symbol="x",
                        hard_min=0.1,
                        hard_max=1.0,
                    ),
                    Param(
                        "hours",
                        "Hours a year the system runs at this point.",
                        unit="h",
                        symbol="h_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=8760.0,
                    ),
                ),
            ),
            Param(
                "minimum_setpoint",
                "Lowest setpoint the control is allowed to reach. Leave it out to let the terminal set it.",
                unit="Pa",
                symbol="p_m",
                hard_min=0.0,
                hard_max=2000.0,
                required=False,
            ),
        ),
        outputs=(
            Output("design_power", "Fan power at full load, which both ways of control need.", "kW", "P_d"),
            Output("reset_pressure", "Setpoint at the lowest part flow of the table.", "Pa", "p_r"),
            Output("fixed_energy", "Fan energy a year with a fixed setpoint.", "kW*h", "E_f"),
            Output("reset_energy", "Fan energy a year with the setpoint reset.", "kW*h", "E_r"),
            Output("saving", "Energy the reset saves a year.", "kW*h", "E_s"),
            Output("saving_share", "Share of the fan energy that the reset saves.", "1", "x_s"),
            Output("hours", "Hours of the table in all.", "h", "h_t"),
            Output("duct_loss", "Pressure the duct itself loses at full load.", "Pa", "p_c"),
            Output("lowest_share", "Lowest part flow of the table.", "1", "x_m"),
        ),
        formulas=(
            "p(x) = p_t + (p_d − p_t)·x², with x the flow as a share of the design flow",
            "P = L·p/(3600·1000·η)",
            "fixed: P_f(x) = L_d·x·p_d/(3600·1000·η)",
            "reset: P_r(x) = L_d·x·p(x)/(3600·1000·η)",
        ),
        assumptions=(
            ("The duct between the fan and the sensor keeps its shape, so its loss goes with the square of the flow."),
            (
                "The terminal that is most open needs the same pressure at every flow, which is the pressure the "
                "setpoint can never fall below."
            ),
            (
                "The fan efficiency does not change with the flow, which is near enough over the upper half of the "
                "range."
            ),
            "The air stays at the same density.",
        ),
        limitations=(
            (
                "A real reset control looks at how far the terminals are open, not at the flow. The curve here is the "
                "best a reset can do; a control that follows the terminals comes close to it but not all the way."
            ),
            (
                "Below about a third of the design flow the fan efficiency falls off and the motor and the drive lose "
                "more, so the saving worked out here is too large there."
            ),
            (
                "The pressure the most open terminal needs has to be measured or taken from its data. Set it too low "
                "and some rooms go short of air."
            ),
            (
                "This is the fan alone. Resetting the pressure also changes how the terminals throttle, which changes "
                "nothing in the air that reaches the rooms but may change the noise."
            ),
        ),
        sources=(
            own(
                "Static pressure reset of a variable air volume fan",
                "The loss of a fixed duct goes with the square of the flow, so the setpoint may follow that square upward from the pressure the most open terminal needs, and the fan power follows the flow times that pressure.",
            ),
        ),
        related=(
            "mechanical/N-5209",
            "mechanical/N-5208",
            "mechanical/Q-2103",
            "mechanical/N-3012",
        ),
        formula=_formula,
    )
)
