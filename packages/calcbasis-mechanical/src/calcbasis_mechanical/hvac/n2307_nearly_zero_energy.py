"""mechanical/N-2307 — energy of a nearly zero energy building."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GBT_51350

CALC_ID = "mechanical/N-2307"


def _formula(v, ctx):
    area, fe = v["area"], v["electricity_factor"]
    without = (
        v["heating_energy"] * v["heating_factor"]
        + v["cooling_energy"] * v["cooling_factor"]
        + v["lighting_energy"] * fe
        + v["hot_water_energy"] * v["hot_water_factor"]
        + v["lift_energy"] * fe
    ) / area
    generation = (v["onsite_generation"] + v["nearby_generation"]) * fe / area
    out = {
        "energy_value": without - generation,
        "energy_without_generation": without,
        "generation_credit": generation,
    }
    demands = (v["heating_demand"], v["cooling_demand"], v["hot_water_demand"])
    if all(d is not None for d in demands):
        supply = (
            v["heating_renewable"]
            + v["cooling_renewable"]
            + v["hot_water_renewable"]
            + (v["onsite_generation"] + v["nearby_generation"]) * fe
        )
        total = sum(demands) + (v["lighting_energy"] + v["lift_energy"]) * fe
        if total <= 0.0:
            raise CalcError(
                "out_of_scope",
                "The demand of the building adds up to zero, so the renewable share cannot be worked out.",
                hint="Give the yearly heating, cooling and hot water demand of the building.",
            )
        out["renewable_supply"] = supply
        out["total_demand"] = total
        out["renewable_ratio"] = supply / total
        if supply > total:
            ctx.warn(
                "renewable_above_demand",
                "The renewable energy is larger than the demand it is measured against, so the share is above 1.",
            )
    reference = v["reference_value"]
    if reference is not None:
        if reference <= 0.0:
            raise CalcError(
                "out_of_scope",
                "The energy of the reference building has to be above zero.",
                hint="Give the energy of the reference building per m², or leave it out.",
            )
        out["envelope_saving"] = abs(without - reference) / reference
        out["overall_saving"] = abs(out["energy_value"] - reference) / reference
    return out


register(
    Calculation(
        id=CALC_ID,
        name=("Energy use of a nearly zero energy building, its renewable share and its two saving rates (GB/T 51350)"),
        version="1.0.0",
        summary=(
            "Energy indicators of a nearly zero energy building after annex A of GB/T 51350: the yearly energy of "
            "heating, cooling, lighting, hot water and the lifts brought to one figure with the conversion factor "
            "of each kind of energy, the renewable energy that is generated on the site taken off it, the share "
            "of the demand that renewable energy covers, and the two saving rates of a public building against "
            "the reference building."
        ),
        keywords=(
            "nearly zero energy building",
            "building energy consumption value",
            "renewable energy ratio",
            "building energy saving rate",
            "reference building",
            "近零能耗建筑",
            "建筑能耗综合值",
            "可再生能源利用率",
            "建筑本体节能率",
            "建筑综合节能率",
        ),
        inputs=(
            Param(
                "heating_energy",
                "Yearly energy the heating system uses, in the kind of energy it runs on.",
                unit="kW*h",
                symbol="E_h",
                hard_min=0.0,
                hard_max=1e9,
            ),
            Param(
                "cooling_energy",
                "Yearly energy the cooling system uses.",
                unit="kW*h",
                symbol="E_c",
                hard_min=0.0,
                hard_max=1e9,
            ),
            Param(
                "lighting_energy",
                "Yearly electricity of the lighting.",
                unit="kW*h",
                symbol="E_l",
                hard_min=0.0,
                hard_max=1e9,
            ),
            Param(
                "hot_water_energy",
                "Yearly energy of the domestic hot water.",
                unit="kW*h",
                symbol="E_w",
                hard_min=0.0,
                hard_max=1e9,
            ),
            Param(
                "lift_energy", "Yearly electricity of the lifts.", unit="kW*h", symbol="E_e", hard_min=0.0, hard_max=1e9
            ),
            Param(
                "heating_factor",
                "Conversion factor of the energy the heating runs on. Table A.1.11 gives 2.6 for electricity, 1.22 for district heat, 9.85 per m³ of natural gas, 8.14 per kgce of coal and 0.20 for biomass.",
                unit="1",
                symbol="f_h",
                hard_min=0.0,
                hard_max=20.0,
                default=2.6,
                default_reason="electricity",
            ),
            Param(
                "cooling_factor",
                "Conversion factor of the energy the cooling runs on.",
                unit="1",
                symbol="f_c",
                hard_min=0.0,
                hard_max=20.0,
                default=2.6,
                default_reason="electricity",
            ),
            Param(
                "electricity_factor",
                "Conversion factor of electricity, for the lighting, the lifts and the generated power. Table A.1.11 gives 2.6.",
                unit="1",
                symbol="f_e",
                hard_min=0.0,
                hard_max=20.0,
                default=2.6,
                default_reason="the value of table A.1.11",
            ),
            Param(
                "hot_water_factor",
                "Conversion factor of the energy the hot water runs on.",
                unit="1",
                symbol="f_w",
                hard_min=0.0,
                hard_max=20.0,
                default=2.6,
                default_reason="electricity",
            ),
            Param(
                "heating_demand",
                "Yearly heat the building needs for heating, before the system. Leave it and the two below out not to work out the renewable share.",
                unit="kW*h",
                symbol="Q_h",
                hard_min=0.0,
                hard_max=1e9,
                required=False,
            ),
            Param(
                "cooling_demand",
                "Yearly cold the building needs for cooling.",
                unit="kW*h",
                symbol="Q_c",
                hard_min=0.0,
                hard_max=1e9,
                required=False,
            ),
            Param(
                "hot_water_demand",
                "Yearly heat the domestic hot water needs.",
                unit="kW*h",
                symbol="Q_w",
                hard_min=0.0,
                hard_max=1e9,
                required=False,
            ),
            Param(
                "heating_renewable",
                "Renewable energy the heating uses in a year: for a heat pump the heat it gives less the power it takes, for solar and biomass the heat they give.",
                unit="kW*h",
                symbol="EP_h",
                hard_min=0.0,
                hard_max=1e9,
                default=0.0,
                default_reason="no renewable heating",
            ),
            Param(
                "cooling_renewable",
                "Renewable energy the cooling uses in a year. Only solar cooling counts; a ground source heat pump does not count on the cooling side.",
                unit="kW*h",
                symbol="EP_c",
                hard_min=0.0,
                hard_max=1e9,
                default=0.0,
                default_reason="no solar cooling",
            ),
            Param(
                "hot_water_renewable",
                "Renewable energy the hot water uses in a year.",
                unit="kW*h",
                symbol="EP_w",
                hard_min=0.0,
                hard_max=1e9,
                default=0.0,
                default_reason="no renewable hot water",
            ),
            Param(
                "onsite_generation",
                "Renewable power generated on the building itself in a year.",
                unit="kW*h",
                symbol="E_r",
                hard_min=0.0,
                hard_max=1e9,
                default=0.0,
                default_reason="no generation on the building",
            ),
            Param(
                "nearby_generation",
                "Renewable power generated around the building in a year.",
                unit="kW*h",
                symbol="E_rd",
                hard_min=0.0,
                hard_max=1e9,
                default=0.0,
                default_reason="no generation around the building",
            ),
            Param(
                "area",
                "Reference area: the area inside the flat for a dwelling, the floor area for anything else.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e7,
                default=1.0,
                default_reason="one m², to work in values that are already per m²",
            ),
            Param(
                "reference_value",
                "Energy of the reference building per m², to work out the saving rates of a public building. Leave it out not to work them out.",
                unit="kW*h/m**2",
                symbol="E_R",
                hard_min=0.0,
                hard_max=10000.0,
                required=False,
            ),
        ),
        outputs=(
            Output(
                "energy_value",
                "Energy of the building brought to one figure, with the power generated on and around it taken off.",
                "kW*h/m**2",
                "E",
            ),
            Output(
                "energy_without_generation", "The same figure with no generated power taken off.", "kW*h/m**2", "E_E"
            ),
            Output("renewable_ratio", "Share of the demand that renewable energy covers.", "1", "REP_p"),
            Output(
                "generation_credit", "Generated power, per m² and in the same units as the energy.", "kW*h/m**2", "E_g"
            ),
            Output(
                "envelope_saving",
                "Saving rate of the building itself, which leaves the generated power out.",
                "1",
                "η_e",
            ),
            Output("overall_saving", "Saving rate of the building in all.", "1", "η_p"),
            Output("renewable_supply", "Renewable energy the building uses and generates in a year.", "kW*h", "EP_t"),
            Output("total_demand", "Demand the renewable share is measured against.", "kW*h", "Q_t"),
        ),
        formulas=(
            "E_E = (E_h·f_h + E_c·f_c + E_l·f_e + E_w·f_w + E_e·f_e)/A",
            "E = E_E − (E_r·f_e + E_rd·f_e)/A",
            "REP_p = (EP_h + EP_c + EP_w + (E_r + E_rd)·f_e)/(Q_h + Q_c + Q_w + (E_l + E_e)·f_e)",
            "η_e = |E_E − E_R|/E_R, η_p = |E − E_R|/E_R",
        ),
        assumptions=(
            (
                "The yearly energies come from a calculation that follows clause A.1.1 of the standard: a monthly "
                "dynamic method, with the weather and the use that annex A sets."
            ),
            "The energy of cooking, of the sockets and of the appliances is left out, as the standard says.",
            (
                "The heat a ground source or air source heat pump takes from the ground or the air counts as "
                "renewable on the heating side only."
            ),
        ),
        limitations=(
            (
                "The standard sets the limits a nearly zero energy building has to meet; this works the indicators "
                "out but does not judge them against the limits."
            ),
            (
                "The saving rates need the reference building of clause A.1.4, which is the same building with the "
                "envelope and the plant of the codes of 2016, turned to four directions and averaged. Working that "
                "out is a separate calculation."
            ),
            (
                "The conversion factors are the ones of table A.1.11, which come from the coal a power station burns. "
                "They are not the primary energy factors used in Europe or in the United States."
            ),
            "Where the energies are already per m², leave the area at 1 m² and read the results as they stand.",
        ),
        sources=(GBT_51350,),
        related=(
            "mechanical/N-2301",
            "mechanical/N-5213",
            "mechanical/N-8303",
            "mechanical/N-1001",
        ),
        formula=_formula,
    )
)
