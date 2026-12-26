"""mechanical/N-8408 — collector area and flow of a solar cooling system."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50787, missing

CALC_ID = "mechanical/N-8408"


def _formula(v, ctx):
    heat = v["cooling_load"] * v["load_share"] / v["cop"]
    useful = v["irradiance"] * v["collector_efficiency"] * (1.0 - v["loss_share"])
    direct = heat / useful
    out = {"collected_heat": heat, "direct_area": direct, "useful_irradiance": useful}
    area = direct
    if v["system"] == "indirect":
        if v["loss_coefficient"] is None or v["exchanger_coefficient"] is None or v["exchanger_area"] is None:
            raise missing(
                CALC_ID,
                "an indirect system needs the loss coefficient of the collectors and the exchanger.",
                "Give the loss coefficient, the coefficient of the exchanger and its area.",
            )
        area = direct * (1.0 + v["loss_coefficient"] * direct / (v["exchanger_coefficient"] * v["exchanger_area"]))
        out["indirect_area"] = area
        out["area_increase"] = area / direct
        if out["area_increase"] > 1.5:
            ctx.warn(
                "small_exchanger",
                "The exchanger makes the collector area grow by more than half. A larger exchanger is worth looking at.",
            )
    out["area"] = area
    out["flow"] = v["unit_flow"] * area
    out["heat_per_area"] = heat / area
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Solar cooling: collector area and flow of the collector loop (GB 50787)",
        version="1.0.0",
        summary=(
            "Heat a solar cooling system has to collect and the total area of its collectors after clause 4.2.1 "
            "of GB 50787, for a direct and for an indirect system, with the design flow of the collector loop of "
            "clause 4.2.2."
        ),
        keywords=(
            "solar cooling collector area",
            "absorption chiller solar",
            "solar air conditioning",
            "collector loop flow",
            "indirect solar system",
            "太阳能空调",
            "集热器总面积",
            "太阳能负荷率",
            "集热系统流量",
            "间接式系统",
        ),
        inputs=(
            Param(
                "cooling_load",
                "Cooling load of the area the solar system serves.",
                unit="W",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_share",
                "Design solar cooling load rate r: the share of that load the solar system carries. The code gives 0.4 to 1.0 and advises 0.5 to 0.8.",
                symbol="r",
                hard_min=0.1,
                hard_max=1.0,
                soft_min=0.4,
                soft_max=1.0,
                range_reason="the range the code gives",
                default=0.7,
                default_reason="the middle of the range the code advises",
            ),
            Param(
                "cop",
                "Coefficient of performance of the thermally driven chiller: about 0.7 for a single effect lithium bromide absorption machine at a heat source of 88 to 90 °C, about 0.4 for a silica gel and water adsorption machine.",
                symbol="COP",
                hard_min=0.1,
                hard_max=30.0,
                default=0.7,
                default_reason="a single effect absorption machine",
            ),
            Param(
                "irradiance",
                "Largest total solar irradiance on the plane of the collectors on the design day for air conditioning.",
                unit="W/m**2",
                symbol="J",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1500.0,
            ),
            Param(
                "collector_efficiency",
                "Mean efficiency of the collectors. The code gives 0.3 to 0.45.",
                symbol="η_cd",
                hard_min=0.05,
                hard_max=0.9,
                soft_min=0.3,
                soft_max=0.45,
                range_reason="the range the code gives",
                default=0.4,
                default_reason="the middle of the range the code gives",
            ),
            Param(
                "loss_share",
                "Share of the heat that the tank and the pipes lose. The code gives 0.1 to 0.2.",
                symbol="η_L",
                hard_min=0.0,
                hard_max=0.5,
                soft_min=0.1,
                soft_max=0.2,
                range_reason="the range the code gives",
                default=0.15,
                default_reason="the middle of the range the code gives",
            ),
            Param(
                "system",
                "direct: the fluid of the collectors goes to the store itself. indirect: an exchanger sits between them, so the area grows.",
                kind="choice",
                choices=("direct", "indirect"),
                default="direct",
                default_reason="the simpler system",
            ),
            Param(
                "loss_coefficient",
                "Total heat loss coefficient U_L of the collectors, from the test of the collector, for an indirect system.",
                unit="W/(m**2*K)",
                symbol="U_L",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "exchanger_coefficient",
                "Heat transfer coefficient U_hx of the exchanger, for an indirect system.",
                unit="W/(m**2*K)",
                symbol="U_hx",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "exchanger_area",
                "Area of the exchanger A_hx, for an indirect system.",
                unit="m**2",
                symbol="A_hx",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "unit_flow",
                "Flow of the collector loop per m² of collector, from the data of the collector or from table 4.2.2 of the code.",
                unit="m**3/(h*m**2)",
                symbol="g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=0.021,
                default_reason="a usual value of the table of the code",
            ),
        ),
        outputs=(
            Output("collected_heat", "Heat the solar system has to collect.", "W", "Q_YR"),
            Output("direct_area", "Total collector area of a direct system.", "m**2", "A_c"),
            Output("indirect_area", "Total collector area of an indirect system.", "m**2", "A_IN"),
            Output("area", "Collector area of the system that was chosen.", "m**2", "A"),
            Output("flow", "Design flow of the collector loop.", "m**3/h", "G_s"),
            Output("area_increase", "Area of the indirect system over that of the direct one.", "1", "f_x"),
            Output("heat_per_area", "Heat the collectors give per m² of their area.", "W/m**2", "q_A"),
            Output(
                "useful_irradiance",
                "Irradiance that becomes useful heat, after the efficiency and the losses.",
                "W/m**2",
                "J_u",
            ),
        ),
        formulas=(
            "Q_YR = Q·r/COP",
            "A_c = Q_YR/[J·η_cd·(1 − η_L)]",
            "A_IN = A_c·[1 + U_L·A_c/(U_hx·A_hx)]",
            "G_s = g·A",
        ),
        assumptions=(
            "The collectors work at the mean efficiency over the design day, at the irradiance that is given.",
            "The losses of the tank and the pipes are a fixed share of the heat.",
            "The chiller gives its coefficient of performance at the temperature the collectors reach.",
        ),
        limitations=(
            (
                "The area follows from one design moment, not from a year of weather. A system that is to carry a "
                "share of the yearly cooling needs a simulation over the year."
            ),
            (
                "The mean efficiency of a collector is not a property of the collector alone: it falls as the working "
                "temperature rises above the air, and a chiller that wants 90 °C pushes it down."
            ),
            (
                "The irradiance on the plane of the collectors is an input. The code points at annex A of GB 50019 "
                "for horizontal and vertical surfaces and gives the tilted case in its explanation; the solar "
                "calculations of the H group work it out as well."
            ),
            (
                "The code is for solar cooling. For solar heating of a building the area follows another clause, "
                "which mechanical/N-8409 works out."
            ),
        ),
        sources=(GB_50787,),
        related=(
            "mechanical/N-8409",
            "mechanical/N-8413",
            "mechanical/N-8201",
            "mechanical/H-4305",
        ),
        formula=_formula,
    )
)
