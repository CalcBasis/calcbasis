"""mechanical/N-7207 — the heating curve of a system of radiators."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-7207"


def _formula(v, ctx):
    room, design_out, outdoor = v["indoor_temperature"], v["design_outdoor"], v["outdoor_temperature"]
    if room <= design_out:
        raise CalcError(
            "out_of_scope",
            "The design temperature outdoors is not below the room temperature.",
            hint="Give the outdoor design temperature of the heating season, which is below the room temperature.",
        )
    load = (room - outdoor) / (room - design_out)
    if load <= 0.0:
        raise CalcError(
            "out_of_scope",
            "It is as warm outdoors as in the rooms, so the system carries no load.",
            hint="Give a temperature outdoors below the room temperature.",
        )
    if load > 1.0:
        ctx.warn(
            "over_design",
            "It is colder than the design temperature, so the curve is read beyond what the system was sized for.",
        )
    supply_design, return_design = v["design_supply"], v["design_return"]
    if supply_design <= return_design:
        raise CalcError(
            "out_of_scope",
            "The design supply is not warmer than the design return.",
            hint="Give a design return below the design supply.",
        )
    design_difference = 0.5 * (supply_design + return_design) - room
    if design_difference <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The design water is not warmer than the rooms.",
            hint="The mean of the design supply and return has to lie above the room temperature.",
        )
    difference = design_difference * load ** (1.0 / (1.0 + v["exponent"]))
    span = supply_design - return_design
    control = v["control"]
    if control == "quantity":
        target = supply_design
        half = room + difference
        if target <= half:
            flow = 2.0
            ctx.warn(
                "flow_limit",
                "Holding the design supply would need more than twice the design flow; the result is cut there.",
            )
        else:
            flow = 0.5 * span * load / (target - half)
            if flow > 2.0:
                flow = 2.0
                ctx.warn(
                    "flow_limit",
                    "Holding the design supply would need more than twice the design flow; the result is cut there.",
                )
    else:
        flow = 1.0 if control == "quality" else v["relative_flow"]
    half_span = 0.5 * span * load / flow
    supply = room + difference + half_span
    back = room + difference - half_span
    if back >= supply:
        raise CalcError(
            "out_of_scope",
            "The relative flow is so small that the return would be warmer than the supply.",
            hint="Raise the relative flow, or run the same load with control by temperature.",
        )
    if flow < 0.3:
        ctx.warn(
            "small_flow",
            "The flow is under 30 % of the design flow, where the risers no longer share the water as they were sized to.",
        )
    return {
        "relative_load": load,
        "relative_flow_used": flow,
        "supply_temperature": supply,
        "return_temperature": back,
        "mean_temperature": room + difference,
        "difference": difference,
        "system_difference": supply - back,
        "design_difference": design_difference,
    }


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Heating curve of a system of radiators: water temperatures at part load, by temperature, by flow or "
            "by both"
        ),
        version="1.0.0",
        summary=(
            "Water temperatures a heating system has to run at when it is not cold outside: the relative load "
            "from the temperatures, the supply and the return of control by temperature alone, of control by flow "
            "alone, or of a given relative flow, worked out from the exponent of the radiators."
        ),
        keywords=(
            "heating curve",
            "quality control",
            "quantity control",
            "part load water temperature",
            "radiator exponent",
            "供热质调节",
            "量调节",
            "供回水温度曲线",
            "相对流量",
            "相对热负荷",
        ),
        inputs=(
            Param(
                "indoor_temperature",
                "Design temperature of the rooms.",
                unit="degC",
                symbol="t_n",
                hard_min=5.0,
                hard_max=30.0,
                default=18.0,
                default_reason="a heated room of a dwelling",
            ),
            Param(
                "design_outdoor",
                "Outdoor design temperature for heating.",
                unit="degC",
                symbol="t_wd",
                hard_min=-50.0,
                hard_max=15.0,
            ),
            Param(
                "outdoor_temperature",
                "Temperature outdoors now.",
                unit="degC",
                symbol="t_w",
                hard_min=-60.0,
                hard_max=25.0,
            ),
            Param(
                "design_supply",
                "Supply temperature at the design condition.",
                unit="degC",
                symbol="t_gd",
                hard_min=30.0,
                hard_max=150.0,
                default=85.0,
                default_reason="a usual hot water system of 85/60",
            ),
            Param(
                "design_return",
                "Return temperature at the design condition.",
                unit="degC",
                symbol="t_hd",
                hard_min=20.0,
                hard_max=140.0,
                default=60.0,
                default_reason="a usual hot water system of 85/60",
            ),
            Param(
                "exponent",
                "Exponent of the radiators: their output grows with the difference raised to 1 + b.",
                unit="1",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.6,
                default=0.3,
                default_reason="a usual radiator",
            ),
            Param(
                "control",
                "quality: the flow stays as it is and only the temperatures move. quantity: the supply stays at its design value and the flow moves. given_flow: you give the relative flow.",
                kind="choice",
                choices=("quality", "quantity", "given_flow"),
                default="quality",
                default_reason="the way a heat network is usually run",
            ),
            Param(
                "relative_flow",
                "Flow now over the design flow, for control by a given flow.",
                unit="1",
                symbol="G_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
                default=1.0,
                default_reason="the design flow",
            ),
        ),
        outputs=(
            Output("relative_load", "Load now over the design load.", "1", "Q_r"),
            Output("relative_flow_used", "Relative flow the result was worked out with.", "1", "G_r"),
            Output("supply_temperature", "Temperature the water has to go out at.", "degC", "t_g"),
            Output("return_temperature", "Temperature it comes back at.", "degC", "t_h"),
            Output("mean_temperature", "Mean temperature of the water in the radiators.", "degC", "t_pj"),
            Output("difference", "Difference between that mean and the room.", "K", "Δt"),
            Output("system_difference", "Difference between the supply and the return now.", "K", "Δt_s"),
            Output("design_difference", "Difference between the design mean and the room.", "K", "Δt_d"),
        ),
        formulas=(
            "Q_r = (t_n − t_w)/(t_n − t_wd)",
            "Δt = Δt_d·Q_r^(1/(1 + b))",
            "t_g = t_n + Δt + 0.5·(t_gd − t_hd)·Q_r/G_r",
            "t_h = t_n + Δt − 0.5·(t_gd − t_hd)·Q_r/G_r",
            "control by flow: t_g is held and G_r follows from the same two equations",
        ),
        assumptions=(
            (
                "The output of a radiator follows the difference between its mean water and the room raised to 1 + b, "
                "with the same exponent at every load."
            ),
            "The rooms stay at their design temperature at every outdoor temperature.",
            (
                "The sun, the people and the lights add nothing, so the load falls off in a straight line with the "
                "temperature outdoors."
            ),
            "The flow of the water does not change the output of the radiator except through the temperatures.",
        ),
        limitations=(
            (
                "The curve is for radiators. A floor heating circuit, a fan coil or a heater in an air handling unit "
                "each follow another law, and a system that has several of them cannot be run on one curve."
            ),
            (
                "Control by flow alone leaves the radiators at the end of a riser short, because the drops down the "
                "riser grow as the flow falls. Most networks only let the flow fall so far."
            ),
            (
                "The gains of the sun and of the people are not in the relative load, so the curve runs a little warm "
                "in spring and autumn."
            ),
            (
                "Above the design condition, where it is colder outside than the design temperature, the curve is "
                "read beyond what the system was sized for."
            ),
        ),
        sources=(
            own(
                "Heating curve from the characteristic of a radiator",
                "The load falls off in a straight line with the temperature outdoors, and the output of a radiator follows the difference of the temperatures raised to 1 + b. The two give the supply and the return at any load.",
            ),
        ),
        related=(
            "mechanical/N-7105",
            "mechanical/N-7001",
            "mechanical/N-2013",
            "mechanical/N-7201",
        ),
        formula=_formula,
    )
)
