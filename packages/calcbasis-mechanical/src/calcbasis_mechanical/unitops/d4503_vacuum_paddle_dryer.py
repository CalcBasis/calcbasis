"""mechanical/D-4503 — size and drying time of a horizontal vacuum dryer."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, IF97, bisect, condensation_temperature, latent_heat, positive, scope_error, share

CALC_ID = "mechanical/D-4503"


def _formula(v, ctx):
    x1, x2 = v["initial_moisture"], v["final_moisture"]
    if x2 >= x1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the final moisture must be lower than the initial one.",
            hint="Both are on wet basis: water over the wet mass.",
        )
    fill = v["fill_share"]
    if not 0.0 < fill < 1.0:
        raise scope_error(CALC_ID, "the vessel must be partly filled.", "Give fill_share between 0 and 1.")
    boiling = condensation_temperature(v["vacuum_pressure"])
    if v["wall_temperature"] <= boiling:
        raise scope_error(
            CALC_ID,
            f"water boils at {boiling:.4g} °C at this pressure, no colder than the wall.",
            "Use a better vacuum or a hotter wall.",
        )
    volume = v["charge_mass"] / v["bulk_density"] / fill
    diameter = (4.0 * volume / (math.pi * v["length_ratio"])) ** (1.0 / 3.0)
    length = v["length_ratio"] * diameter
    angle = bisect(lambda a: (a - math.sin(a)) / (2.0 * math.pi) - fill, 0.0, 2.0 * math.pi)
    area = 0.5 * angle * diameter * length + v["extra_area"]
    water = v["charge_mass"] * (x1 - x2) / (1.0 - x2)
    heat = water * latent_heat(boiling)
    duty = v["coefficient"] * area * (v["wall_temperature"] - boiling) / 1000.0
    time = heat / duty / 3600.0
    return {
        "drying_time": time,
        "vessel_volume": volume,
        "vessel_diameter": 1000.0 * diameter,
        "vessel_length": 1000.0 * length,
        "wetted_area": area,
        "water_removed": water,
        "mean_evaporation": water / time,
        "boiling_temperature": boiling,
        "bed_depth": 500.0 * diameter * (1.0 - math.cos(0.5 * angle)),
        "area_per_volume": area / volume,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Horizontal vacuum dryer: size, wetted wall and drying time",
        version="1.0.0",
        summary=(
            "Volume and size of a horizontal vacuum dryer with a paddle or rake for a batch, the heated wall that "
            "the material covers, and the drying time from the vacuum and the heat transfer coefficient."
        ),
        keywords=(
            "vacuum paddle dryer",
            "rake dryer",
            "vacuum batch dryer",
            "contact drying time",
            "horizontal vacuum dryer",
            "耙式真空干燥机",
            "真空干燥时间",
            "卧式真空干燥",
            "装料系数",
            "真空耙式",
        ),
        inputs=(
            positive("charge_mass", "Wet material of a batch.", "kg", "m_c"),
            positive("bulk_density", "Bulk density of the wet material.", "kg/m**3", "ρ_b"),
            share("initial_moisture", "Moisture at the start, on wet basis.", "x_1"),
            share("final_moisture", "Moisture at the end, on wet basis.", "x_2"),
            share("fill_share", "Share of the vessel volume that the material fills.", "y_f"),
            positive("length_ratio", "Length of the cylinder over its diameter.", "1", "R_L"),
            Param(
                "vacuum_pressure",
                "Absolute pressure in the vessel.",
                unit="kPa",
                symbol="p",
                hard_min=0.7,
                hard_max=1000.0,
            ),
            Param(
                "wall_temperature",
                "Temperature of the heated wall.",
                unit="degC",
                symbol="t_W",
                hard_min=0.0,
                hard_max=300.0,
            ),
            positive(
                "coefficient",
                "Mean heat transfer coefficient from the wall to the moving material, from a test.",
                "W/(m**2*K)",
                "U",
            ),
            Param(
                "extra_area",
                "Heated surface of the shaft and paddles in the material.",
                unit="m**2",
                symbol="A_e",
                required=False,
                default=0.0,
                default_reason="only the shell is heated",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("drying_time", "Drying time, without filling and heating up.", "hour", "t_d"),
            Output("vessel_volume", "Volume of the cylinder.", "m**3", "V"),
            Output("vessel_diameter", "Inner diameter.", "mm", "d_i"),
            Output("vessel_length", "Length of the cylinder.", "mm", "L"),
            Output("wetted_area", "Heated surface that the material touches.", "m**2", "A"),
            Output("water_removed", "Water removed.", "kg", "m_v"),
            Output("mean_evaporation", "Mean evaporation.", "kg/h", "G_v"),
            Output("boiling_temperature", "Boiling point of water at this pressure.", "degC", "t_v"),
            Output("bed_depth", "Depth of the material at rest.", "mm", "h_b"),
            Output("area_per_volume", "Wetted surface per volume of the vessel.", "1/m", "a_v"),
        ),
        formulas=(
            "V = m_c/(ρ_b·y_f), d_i = 1000·[4·V/(π·R_L)]^(1/3), L = R_L·d_i",
            "(θ − sin θ)/(2·π) = y_f",
            "A = θ/2·d_i·L/10⁶ + A_e, a_v = A/V",
            "h_b = d_i/2·[1 − cos(θ/2)]",
            "m_v = m_c·(x_1 − x_2)/(1 − x_2)",
            "t_d = 1000·m_v·r(t_v)/[3600·U·A·(t_W − t_v)], t_v = t_s(p)",
            "G_v = m_v/t_d",
        ),
        assumptions=(
            ("The liquid is water and boils at the temperature that belongs to the vacuum."),
            ("The material lies level as at rest, and the heads are not counted as heated."),
        ),
        limitations=(
            ("The coefficient falls as the material dries. Take its mean over the whole batch from a test."),
            ("Bound water boils at a higher temperature and takes longer."),
        ),
        sources=(
            IF97,
            BALANCE,
        ),
        related=(
            "mechanical/D-4210",
            "mechanical/D-2309",
            "mechanical/D-4508",
        ),
        formula=_formula,
    )
)
