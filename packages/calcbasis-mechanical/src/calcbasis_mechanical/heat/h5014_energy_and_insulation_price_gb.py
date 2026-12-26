"""mechanical/H-5014 — prices of heat, cold and insulation to GB 50264."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, positive, scope_error, temperature
from ._gb50264 import gb50264, missing

CALC_ID = "mechanical/H-5014"


PRICES = gb50264(
    "Clause 5.7 and its notes",
    "Read for the prices of heat and cold, the factors with their ranges and the price of finished insulation on pipes "
    "and equipment. In the equation of the price of deep cold the code prints the cold price of -39 °C and above plus the "
    "depreciation of the plant.",
)


def _need(v, *names):
    absent = [n for n in names if v[n] is None]
    if absent:
        raise missing(CALC_ID, f"{v['quantity']} needs {', '.join(absent)}.", "Give them, or choose another quantity.")


def _heat(v):
    if v["heat_price"] is not None:
        return v["heat_price"]
    _need(v, "fuel_price", "fuel_heat")
    gained = v["fuel_heat"] * v["boiler_efficiency"]
    return 1000.0 * v["operating_factor"] * v["exergy_factor"] * v["fuel_price"] / gained


def _formula(v, ctx):
    quantity = v["quantity"]
    if quantity == "insulation":
        _need(v, "material_price", "layer_labour", "jacket_price", "thickness")
        thick = v["thickness"] / 1000.0
        per_volume = 1.0 / thick
        if v["pipe_diameter"] is not None:
            bare = v["pipe_diameter"] / 1000.0
            per_volume = (bare + 2.0 * thick) / (thick * (bare + thick))
        jacket = v["jacket_factor"] * v["jacket_price"] + v["jacket_labour"] + v["other_layers"]
        jacket *= 1.0324 * per_volume
        material = v["material_factor"] * v["material_price"] + v["layer_labour"]
        return {"insulation_cost": material + jacket, "jacket_part": jacket}
    heat = _heat(v)
    out = {"heat_cost": heat}
    if quantity == "heat":
        return out
    if v["performance"] is not None:
        actual = v["performance"]
    else:
        _need(v, "cold_temperature", "ambient_temperature", "machine_efficiency")
        cold, air = v["cold_temperature"], v["ambient_temperature"]
        if not -273.0 < cold < air:
            raise scope_error(CALC_ID, "the medium is not colder than the air.", "Check the temperatures.")
        if quantity == "cold" and cold <= -40.0 or quantity == "deep_cold" and not -196.0 <= cold <= -39.0:
            raise scope_error(
                CALC_ID,
                "the temperature does not belong to this price.",
                "Choose cold at -39 °C and above and deep_cold from -40 to -196 °C.",
            )
        ideal = (273.0 + cold) / (air - cold)
        actual = ideal * v["machine_efficiency"]
        out["ideal_performance"] = ideal
        if actual <= 0.0:
            raise scope_error(CALC_ID, "machine_efficiency is zero.", "Give 0.23 to 0.8.")
    out["actual_performance"] = actual
    price = heat / (v["power_efficiency"] * actual * v["auxiliary_efficiency"]) + 62.0 * v["water_price"]
    if quantity == "deep_cold" and v["plant_investment"] is not None:
        _need(v, "depreciation_years", "cooling_capacity")
        price += v["plant_investment"] / (v["depreciation_years"] * v["operating_hours"] * v["cooling_capacity"])
    out["cold_cost"] = price
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Price of heat, of cold and of finished insulation (GB 50264)",
        version="1.0.0",
        summary=(
            "Price of heat from the fuel, price of cold from the price of heat and the refrigerating machine, and "
            "price of finished insulation per volume from materials and labour after GB 50264-2013, as inputs for "
            "the economic thickness."
        ),
        keywords=(
            "GB 50264 heat price",
            "price of cold refrigeration cost",
            "unit price of insulation structure",
            "热价计算",
            "冷价计算",
            "绝热结构单位造价",
            "能量价格",
            "㶲值系数",
            "GB 50264 5.7",
            "保温工程造价",
        ),
        inputs=(
            Param(
                "quantity",
                "heat: price of heat; cold: price of cold at -39 °C and above; deep_cold: price of cold from -40 to -196 °C; insulation: price of the finished insulation.",
                kind="choice",
                choices=("heat", "cold", "deep_cold", "insulation"),
            ),
            positive("fuel_price", "Price of the fuel delivered, in any currency.", "1/t", "P_F", required=False),
            positive("fuel_heat", "Net calorific value of the fuel as received.", "kJ/kg", "q_F", required=False),
            Param(
                "boiler_efficiency",
                "Efficiency of the boiler; 0.76 for small to 0.92 for large ones.",
                unit="1",
                symbol="η_B",
                hard_min=0.3,
                hard_max=1.0,
                default=0.84,
                default_reason="middle of the range of the code",
            ),
            Param(
                "operating_factor",
                "Factor C_1 for the other costs of the heat, 1.2 to 1.4.",
                unit="1",
                symbol="C_1",
                hard_min=1.0,
                hard_max=2.0,
                default=1.3,
                default_reason="middle of the range of the code",
            ),
            Param(
                "exergy_factor",
                "Factor C_2 for the worth of the steam: 1 for live steam, 0.75 for extraction steam, 0.5 for drains and blowdown, 0 for vents.",
                unit="1",
                symbol="C_2",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="live steam",
            ),
            positive("heat_price", "Price of heat per gigajoule, when it is known.", "1/GJ", "P_H", required=False),
            temperature("cold_temperature", "Temperature of the cold medium.", "T_0", required=False),
            temperature("ambient_temperature", "Temperature of the air.", "T_a", required=False),
            fraction(
                "machine_efficiency",
                "Efficiency of the refrigerating machine against the ideal cycle: 0.23 to 0.5 down to -39 °C, 0.8 below.",
                "η_m",
                required=False,
            ),
            positive(
                "performance",
                "Cold over shaft power from the maker's data, instead of the temperatures and the efficiency.",
                "1",
                "β_m",
                required=False,
            ),
            Param(
                "power_efficiency",
                "Heat to electricity, 0.39 to 0.47.",
                unit="1",
                symbol="η_SE",
                hard_min=0.1,
                hard_max=1.0,
                default=0.43,
                default_reason="middle of the range of the code",
            ),
            Param(
                "auxiliary_efficiency",
                "Factor for auxiliary drives, 0.87 to 0.92.",
                unit="1",
                symbol="η_A",
                hard_min=0.5,
                hard_max=1.0,
                default=0.9,
                default_reason="middle of the range of the code",
            ),
            Param(
                "water_price",
                "Price of the cooling water.",
                unit="1/m**3",
                symbol="P_w",
                hard_min=0.0,
                default=0.0,
                default_reason="not counted",
            ),
            positive(
                "plant_investment",
                "Investment of the refrigerating plant, for deep_cold; left out for a plant of carbon steel.",
                "1",
                "F",
                required=False,
            ),
            positive("depreciation_years", "Years of depreciation of the plant.", "1", "n", required=False),
            positive(
                "operating_hours",
                "Hours of operation in a year.",
                "h",
                "t",
                default=8000.0,
                default_reason="plants that run all year",
            ),
            positive("cooling_capacity", "Cold that the plant makes per hour.", "GJ/h", "Q_R", required=False),
            positive("material_price", "Price of the insulation at the works.", "1/m**3", "P_i", required=False),
            Param(
                "material_factor",
                "Factor for waste and taxes on it, 1.10 to 1.13.",
                unit="1",
                symbol="F_i",
                hard_min=1.0,
                hard_max=1.5,
                default=1.12,
                default_reason="within the range of the code",
            ),
            Param(
                "layer_labour",
                "Labour for the insulation per volume.",
                unit="1/m**3",
                symbol="F_ia",
                hard_min=0.0,
                required=False,
            ),
            positive("jacket_price", "Price of the jacket per area.", "1/m**2", "P_9", required=False),
            Param(
                "jacket_factor",
                "Factor for waste and overlaps of the jacket, 1.20 to 1.30.",
                unit="1",
                symbol="F_9",
                hard_min=1.0,
                hard_max=2.0,
                default=1.25,
                default_reason="middle of the range of the code",
            ),
            Param(
                "jacket_labour",
                "Labour for the jacket per area.",
                unit="1/m**2",
                symbol="F_91",
                hard_min=0.0,
                default=0.0,
                default_reason="not counted",
            ),
            Param(
                "other_layers",
                "Vapour barrier and other layers with their labour per area.",
                unit="1/m**2",
                symbol="F_93",
                hard_min=0.0,
                default=0.0,
                default_reason="none",
            ),
            positive(
                "pipe_diameter", "Outer diameter of the pipe; left out for equipment.", "mm", "D_0", required=False
            ),
            positive("thickness", "Thickness of the insulation.", "mm", "δ", required=False),
        ),
        outputs=(
            Output("heat_cost", "Price of heat.", "1/GJ", "P_Hc"),
            Output("ideal_performance", "Performance of the ideal cycle.", "1", "β"),
            Output("actual_performance", "Cold over shaft power.", "1", "β_a"),
            Output("cold_cost", "Price of cold.", "1/GJ", "P_c"),
            Output("insulation_cost", "Price of the finished insulation per volume.", "1/m**3", "P_T"),
            Output("jacket_part", "Part of the jacket and the other layers in it.", "1/m**3", "P_J"),
        ),
        formulas=(
            "P_Hc = 1000·C_1·C_2·P_F/(q_F·η_B), or P_H",
            "β = (273 + T_0)/(T_a − T_0), β_a = β·η_m, or β_m",
            "cold: P_c = P_Hc/(η_SE·β_a·η_A) + 62·P_w",
            "deep_cold: P_c = P_Hc/(η_SE·β_a·η_A) + 62·P_w + F/(n·t·Q_R)",
            (
                "insulation, pipe: P_T = F_i·P_i + F_ia + P_J, P_J = 1.0324·4·D_1/(D_1² − D_0²)·(F_9·P_9 + F_91 + "
                "F_93), D_1 = D_0 + 2·δ"
            ),
            "insulation, equipment: P_T = F_i·P_i + F_ia + P_J, P_J = 1.0324/δ·(F_9·P_9 + F_91 + F_93)",
        ),
        assumptions=(
            "All prices are in one currency.",
            "The cooling water of a refrigerating plant is 62 m³ for a gigajoule of cold, as the code sets it.",
        ),
        limitations=(
            ("Take real prices where they are known: the code gives these relations for the case that they are not."),
            "The labour rates of annex F of the code are from 2013 and are not built in.",
            "The price of the insulation depends on the thickness that it is used to find: repeat once.",
            "P_F is per tonne: enter the price of a gas per tonne too.",
        ),
        sources=(PRICES,),
        related=(
            "mechanical/H-5001",
            "mechanical/H-5002",
            "mechanical/P-806",
        ),
        formula=_formula,
    )
)
