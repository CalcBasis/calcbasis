"""mechanical/N-2004 — cold air through gaps by air changes or by a percentage."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50019_INFILTRATION

CALC_ID = "mechanical/N-2004"


def _formula(v, ctx):
    outdoor = v["outdoor_temperature"]
    density = v["outdoor_density"]
    if density is None:
        density = 353.0 / (273.15 + outdoor)
    flow = v["air_changes"] * v["volume"]
    rise = v["indoor_temperature"] - outdoor
    if rise <= 0.0:
        ctx.warn(
            "no_temperature_difference",
            "The room is no warmer than the air outside, so the gaps cost no heat.",
        )
    loss = 0.28 * v["specific_heat"] * density * flow * rise
    out = {
        "infiltration_flow": flow,
        "infiltration_loss": loss,
        "density_used": density,
        "loss_per_volume": loss / v["volume"],
    }
    envelope = v["envelope_loss"]
    if envelope is not None:
        out["percentage_loss"] = v["percentage"] * envelope
        out["difference"] = out["percentage_loss"] - loss
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Heat that warms the cold air coming in through gaps, by the air change method and by the percentage "
            "method (GB 50019 annex F)"
        ),
        version="1.0.0",
        summary=(
            "Heat a heated industrial building spends on the cold air that comes in through the gaps of its doors "
            "and windows, after annex F of GB 50019: the air change method takes the air as a number of room "
            "volumes an hour, the percentage method takes the heat as a share of the loss through the envelope, "
            "and both are the simple ways the annex allows where the gap lengths and the wind are not known."
        ),
        keywords=(
            "infiltration heat loss",
            "air change method",
            "percentage method",
            "cold air through gaps",
            "heating load of infiltration",
            "冷风渗透耗热量",
            "换气次数法",
            "百分率法",
            "门窗缝隙渗透",
            "供暖热负荷",
        ),
        inputs=(
            Param(
                "volume",
                "Volume of the room, inside its walls.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000000.0,
            ),
            Param(
                "air_changes",
                "Air changes an hour of table F.0.5: 0.5 for a room with windows on one side, 0.5 to 1.0 on two sides, 1.0 to 1.5 on three sides and 2 for an entrance hall.",
                unit="1/h",
                symbol="k",
                hard_min=0.0,
                hard_max=20.0,
                default=0.5,
                default_reason="a room with windows on one side",
            ),
            Param(
                "indoor_temperature",
                "Design temperature of the room.",
                unit="degC",
                symbol="t_n",
                hard_min=-20.0,
                hard_max=45.0,
                default=18.0,
                default_reason="a usual workshop",
            ),
            Param(
                "outdoor_temperature",
                "Outdoor design temperature for heating.",
                unit="degC",
                symbol="t_wn",
                hard_min=-60.0,
                hard_max=20.0,
            ),
            Param(
                "outdoor_density",
                "Density of the air at the outdoor design temperature. Left out, it follows from that temperature at sea level.",
                unit="kg/m**3",
                symbol="ρ_wn",
                hard_min=0.5,
                hard_max=2.0,
                required=False,
            ),
            Param(
                "specific_heat",
                "Specific heat of the air at constant pressure. The annex sets it at 1 kJ per kg and degree.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.9,
                hard_max=1.2,
                default=1.0,
                default_reason="the value the annex sets",
            ),
            Param(
                "envelope_loss",
                "Loss through the envelope of the building, to use the percentage method as well. Leave it out to use the air change method alone.",
                unit="W",
                symbol="Q_w",
                hard_min=0.0,
                hard_max=1e9,
                required=False,
            ),
            Param(
                "percentage",
                "Share of the envelope loss that the infiltration is, from table F.0.6. The table gives 0.25 to 0.40 for single glazing, 0.20 to 0.35 for mixed and 0.15 to 0.30 for double glazing, the larger values for the taller buildings.",
                unit="1",
                symbol="p",
                hard_min=0.0,
                hard_max=1.0,
                default=0.25,
                default_reason="single glazing in a building under 4.5 m, the first value of table F.0.6",
            ),
        ),
        outputs=(
            Output("infiltration_flow", "Air that comes in through the gaps.", "m**3/h", "L"),
            Output("infiltration_loss", "Heat that warms that air.", "W", "Q"),
            Output("percentage_loss", "Heat the percentage method gives.", "W", "Q_p"),
            Output("density_used", "Density the calculation worked with.", "kg/m**3", "ρ_u"),
            Output("loss_per_volume", "Heat of the infiltration for each m³ of room.", "W/m**3", "q_v"),
            Output("difference", "Percentage method less air change method.", "W", "Q_d"),
        ),
        formulas=(
            "L = k·V",
            "Q = 0.28·c_p·ρ_wn·L·(t_n − t_wn)",
            "Q_p = p·Q_w",
            "ρ_wn = 353/(273.15 + t_wn) where no density is given",
        ),
        assumptions=(
            (
                "The room is at its design temperature all through, and the air that comes in is at the outdoor "
                "design temperature."
            ),
            "The 0.28 of the annex turns kJ per hour into W.",
            (
                "Where no density is given, the air is taken as dry air at sea level, which is what the figure 353 "
                "stands for."
            ),
        ),
        limitations=(
            (
                "The air change method and the percentage method are the rough ways of the annex. Where the gaps, the "
                "wind and the height of the building are known, clauses F.0.2 to F.0.4 give the gap method, which is "
                "not worked out here."
            ),
            (
                "Table F.0.5 is for rooms of ordinary buildings; a hall with large doors that open often loses much "
                "more, which clause 5.2.1 counts apart."
            ),
            (
                "The percentage method needs the loss through the envelope, which comes from another calculation such "
                "as mechanical/N-2001."
            ),
            (
                "Both methods leave the air that comes in through open doors and holes out; that is a separate item "
                "of clause 5.2.1."
            ),
        ),
        sources=(GB_50019_INFILTRATION,),
        related=(
            "mechanical/N-2001",
            "mechanical/N-2003",
            "mechanical/N-3403",
            "mechanical/N-2012",
        ),
        formula=_formula,
    )
)
