"""mechanical/N-5213 — specific energy consumption of a home ventilation unit."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EU_1253_SEC, EU_1254_LABEL

CALC_ID = "mechanical/N-5213"


_CLIMATE = {"average": (5112.0, 9.5, 168.0, 2.4), "cold": (6552.0, 14.5, 1003.0, 5.2), "warm": (4392.0, 5.0, 0.0, 0.0)}
_MISC = {"ducted": 1.1, "non_ducted": 1.21}
_CTRL = {"manual": 1.0, "clock": 0.95, "central_demand": 0.85, "local_demand": 0.65}
_DRIVE = {"single_speed": 1.0, "two_speed": 1.2, "three_speed": 1.5, "variable_speed": 2.0}
_CLASSES = ((-42.0, 1), (-34.0, 2), (-26.0, 3), (-23.0, 4), (-20.0, 5), (-10.0, 6), (0.0, 7))
_HOURS = 8760.0
_Q_NET = 1.3
_Q_REF = 2.2
_C_AIR = 0.000344


def _formula(v, ctx):
    def consumption(climate: str) -> tuple[float, float, float, float]:
        hours, difference, defrost_hours, defrost_difference = _CLIMATE[climate]
        defrost = 0.0
        if v["exchanger"] == "recuperative" and v["heat_recovery"] > 0.0:
            defrost = defrost_hours * defrost_difference * _C_AIR * _Q_NET * primary
        saved = (
            hours
            * difference
            * _C_AIR
            * (_Q_REF - _Q_NET * _CTRL[v["control"]] * misc * (1.0 - v["heat_recovery"]))
            / v["heating_efficiency"]
        )
        fans = _HOURS * _Q_NET * misc * control * power
        return primary * fans - saved + defrost, fans + defrost, saved, defrost

    misc = _MISC[v["typology"]]
    control = _CTRL[v["control"]] ** _DRIVE[v["drive"]]
    power = v["specific_power"] / 1000.0
    primary = v["primary_factor"]
    sec, electricity, saved, defrost = consumption(v["climate"])
    average = consumption("average")[0]  # the class and the limits are set for this climate
    grade = 8
    for limit, number in _CLASSES:
        if average < limit:
            grade = number
            break
    area = v["floor_area"]
    if v["exchanger"] == "none" and v["heat_recovery"] > 0.0:
        ctx.warn(
            "recovery_without_exchanger",
            "A thermal efficiency was given although the unit is said to have no heat exchanger.",
        )
    if average >= 0.0:
        ctx.warn(
            "above_the_limit",
            "The specific energy consumption in the average climate is at or above zero, which is the limit that held from 2016, so "
            "the unit may not be placed on the market.",
        )
    return {
        "sec": sec,
        "sec_class": float(grade),
        "electricity": electricity,
        "heating_saved": saved,
        "defrost_energy": defrost,
        "control_factor": control,
        "dwelling_electricity": electricity * area,
        "dwelling_saving": saved * area,
        "meets_2018": 1.0 if average <= -20.0 else 0.0,
        "margin": -20.0 - average,
        "sec_average": average,
    }


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Specific energy consumption of a residential ventilation unit and its class (EU 1253/2014 and 1254/2014)"
        ),
        version="1.0.1",
        summary=(
            "Specific energy consumption of a residential ventilation unit after annex VIII of regulation (EU) "
            "1253/2014: the electricity the fans use over a year brought to primary energy, less the heating that "
            "the heat recovery and the smaller ventilation rate save, plus the electricity of defrosting, all per "
            "m² of heated floor, with the class from A+ to G of regulation 1254/2014 and the two limits a unit "
            "has to meet."
        ),
        keywords=(
            "specific energy consumption of a ventilation unit",
            "SEC class of a ventilation unit",
            "residential ventilation unit",
            "heat recovery of a home unit",
            "ecodesign of ventilation units",
            "住宅通风机组单位能耗",
            "SEC 能效等级",
            "住宅新风机组",
            "热回收效率",
            "生态设计要求",
        ),
        inputs=(
            Param(
                "specific_power",
                "Power the unit takes for every m³/h it moves at the reference flow.",
                unit="W/(m**3/h)",
                symbol="SPI",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "heat_recovery",
                "Thermal efficiency of the heat recovery. 0 for a unit that has none.",
                unit="1",
                symbol="η_t",
                hard_min=0.0,
                hard_max=0.95,
                default=0.0,
                default_reason="a unit with no heat recovery",
            ),
            Param(
                "climate",
                "Climate the consumption is worked out for. The class and the limits always use the average climate.",
                kind="choice",
                choices=["average", "cold", "warm"],
                default="average",
                default_reason="the climate the label uses",
            ),
            Param(
                "typology",
                "Whether the unit is ducted or not, which sets the factor for leakage and for how well the air is spread.",
                kind="choice",
                choices=["ducted", "non_ducted"],
                default="ducted",
                default_reason="a ducted unit",
            ),
            Param(
                "control",
                "How the unit is controlled, which sets the control factor: manual 1, clock 0.95, central demand 0.85, local demand 0.65.",
                kind="choice",
                choices=["manual", "clock", "central_demand", "local_demand"],
                default="manual",
                default_reason="a unit with no demand control",
            ),
            Param(
                "drive",
                "Motor and drive, which set the exponent the control factor is raised to: on off or single speed 1, two speed 1.2, three speed 1.5, variable speed 2.",
                kind="choice",
                choices=["single_speed", "two_speed", "three_speed", "variable_speed"],
                default="variable_speed",
                default_reason="the drive a unit on the market now has",
            ),
            Param(
                "exchanger",
                "Kind of heat exchanger. A bidirectional unit with a recuperative exchanger is the only one that is charged for defrosting.",
                kind="choice",
                choices=["recuperative", "regenerative", "none"],
                default="recuperative",
                default_reason="a plate heat exchanger",
            ),
            Param(
                "heating_efficiency",
                "Efficiency of the heating the saved heat would have come from. Annex VIII sets 0.75.",
                unit="1",
                symbol="η_h",
                hard_min=0.3,
                hard_max=1.2,
                default=0.75,
                default_reason="the 75 % of annex VIII",
            ),
            Param(
                "primary_factor",
                "Primary energy factor of electricity. Annex VIII sets 2.5.",
                unit="1",
                symbol="pef",
                hard_min=1.0,
                hard_max=4.0,
                default=2.5,
                default_reason="the 2.5 of annex VIII",
            ),
            Param(
                "floor_area",
                "Heated floor area of the dwelling, to report the yearly figures for it. Leave it out to report them per 100 m², as the label does.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10000.0,
                default=100.0,
                default_reason="the 100 m² of the label",
            ),
        ),
        outputs=(
            Output("sec", "Specific energy consumption.", "kW*h/(m**2)", "SEC"),
            Output(
                "sec_class",
                "Class of the specific energy consumption in the average climate: 1 is A+, 2 is A, and so on to 8 for G.",
                "1",
                "c",
            ),
            Output(
                "electricity", "Electricity the fans and the defrosting use in a year, per m².", "kW*h/(m**2)", "AEC"
            ),
            Output("heating_saved", "Heating saved in a year, per m², as primary energy.", "kW*h/(m**2)", "AHS"),
            Output("defrost_energy", "Heating energy of the defrosting, per m².", "kW*h/(m**2)", "Q_defr"),
            Output("control_factor", "Control factor raised to the exponent of the drive.", "1", "k_c"),
            Output(
                "dwelling_electricity",
                "Electricity of the fans and the defrosting in a year for the dwelling.",
                "kW*h",
                "E_a",
            ),
            Output("dwelling_saving", "Heating saved in a year for the dwelling.", "kW*h", "E_h"),
            Output(
                "meets_2018",
                "1 when the unit meets the limit of -20 kWh/(m²·a) in the average climate that holds from 2018, 0 when it does not.",
                "1",
                "m_2",
            ),
            Output(
                "margin",
                "How far the unit is below the limit of -20 kWh/(m²·a) in the average climate.",
                "kW*h/(m**2)",
                "Δ",
            ),
            Output(
                "sec_average",
                "Specific energy consumption in the average climate, which sets the class and the limits.",
                "kW*h/(m**2)",
                "SEC_a",
            ),
        ),
        formulas=(
            "SEC = t_a·pef·q_net·MISC·CTRL^x·SPI − AHS + Q_defr",
            "AHS = t_h·ΔT_h·c_air·(q_ref − q_net·CTRL·MISC·(1 − η_t))/η_h",
            "Q_defr = t_defr·ΔT_defr·c_air·q_net·pef",
            "Q_defr = 0 unless the unit is bidirectional with a recuperative exchanger",
            "AEC = t_a·q_net·MISC·CTRL^x·SPI + Q_defr",
        ),
        assumptions=(
            (
                "The defaults of table 1 of annex VIII are used: 8760 operating hours, 1.3 m³/(h·m²) of net "
                "ventilation, 2.2 m³/(h·m²) of reference natural ventilation, 0.000344 kWh/(m³·K) for the air, and "
                "the hours and temperature differences of the three climates."
            ),
            "The unit runs all year at the reference flow and the specific power it was measured at.",
            "The specific power and the thermal efficiency are the measured values of the unit.",
        ),
        limitations=(
            (
                "This is the figure of the regulation, not the energy a particular dwelling will use. It is made to "
                "compare units, and its ventilation rate, its climate and its heating efficiency are all fixed by the "
                "regulation."
            ),
            "The class, the margin and the two limits are those of the average climate, whatever climate is chosen, as both regulations ask.",
            (
                "The yearly electricity of the label is given for 100 m² of floor; the figures here are per m² and "
                "for whatever floor area was given."
            ),
            "A unit that also heats or cools, a range hood and a unit below 30 W are outside the regulation.",
        ),
        sources=(EU_1253_SEC, EU_1254_LABEL),
        related=(
            "mechanical/N-5201",
            "mechanical/N-5204",
            "mechanical/N-5202",
            "mechanical/N-2307",
        ),
        formula=_formula,
    )
)
