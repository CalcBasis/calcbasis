"""mechanical/K-8109 — pressure in a closed box girder and water that collects in it."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-8109"

GAS = Source(
    title="Air in a closed space and its flow through a small hole",
    license_status="own_derivation",
    note="Gas law at constant volume and the energy of the flow without friction, derived for this page.",
)
ZERO = 273.15  # K at 0 °C


def _formula(v, ctx):
    start, now = v["sealing_temperature"] + ZERO, v["air_temperature"] + ZERO
    if min(start, now) <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the temperature is below absolute zero.", hint="Check the values in °C."
        )
    inside = v["sealing_pressure"] * now / start
    over = inside - v["outside_pressure"]
    width, plate = v["panel_width"], v["plate"]
    load = abs(over) / 1000.0  # MPa
    modulus = v["elastic_modulus"] * 1000.0
    out = {
        "inside_pressure": inside,
        "over_pressure": over,
        "plate_stress": load * width**2 / (2.0 * plate**2),
        "plate_deflection": load * width**4 * (1.0 - 0.3**2) / (32.0 * modulus * plate**3),
    }
    if out["plate_deflection"] > plate / 2.0:
        ctx.warn(
            "large_deflection", "The plate moves more than half its thickness, so the plate formulas give too much."
        )
    depth, wide = v["water_depth"], v["box_width"]
    if depth > 0.0:
        if wide is None:
            raise CalcError("missing_input", f"{CALC_ID}: the width of the box is missing.", hint="Enter box_width.")
        line = v["water_density"] / 1000.0 * GRAVITY * depth / 1000.0 * wide
        out |= {"water_load": line, "water_pressure": v["water_density"] / 1000.0 * GRAVITY * depth / 1000.0}
        if v["water_length"] is not None:
            out["water_mass"] = line * v["water_length"] / GRAVITY
            if v["span"] is not None:
                if v["water_length"] > v["span"]:
                    raise CalcError(
                        "invalid_value", f"{CALC_ID}: the water is longer than the span.", hint="Lower water_length."
                    )
                out["water_moment"] = line * v["water_length"] * (2.0 * v["span"] - v["water_length"]) / 8.0
    vent = [v[k] for k in ("box_volume", "heating_rate", "vent_pressure", "flow_coefficient")]
    if all(x is not None for x in vent):
        volume, rate, drop, flow = vent
        stream = volume * rate / 3600.0 / now  # m³/s
        speed = math.sqrt(2.0 * drop * 1000.0 / v["air_density"])
        area = stream / (flow * speed)
        out |= {
            "vent_flow": stream * 60000.0,
            "vent_area": area * 1e6,
            "vent_diameter": math.sqrt(4.0 * area / math.pi) * 1000.0,
        }
    elif any(x is not None for x in vent):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the vent needs four values.",
            hint="Enter box_volume, heating_rate, vent_pressure and flow_coefficient.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Closed box girder: air pressure and water",
        version="1.0.0",
        summary="Pressure in an airtight box when the sun heats it, with the stress in its plates, the size of a vent hole, and the load from rain water that collects in a box.",
        keywords=(
            "sealed box girder pressure from sun heat",
            "airtight box girder vent hole size",
            "water inside crane box girder weight",
            "drain hole box girder",
            "箱形梁 密封 内压 温度",
            "箱体 通气孔 大小",
            "主梁 箱内 积水 重量",
            "密闭 箱梁 日晒 压力",
        ),
        inputs=(
            Param(
                "sealing_temperature",
                "Air temperature in the box when it was closed.",
                unit="degC",
                symbol="t_1",
                required=True,
            ),
            Param("air_temperature", "Air temperature in the box now.", unit="degC", symbol="t_2", required=True),
            positive("sealing_pressure", "Absolute air pressure when the box was closed.", "kPa", "p_1"),
            positive("outside_pressure", "Absolute air pressure outside now.", "kPa", "p_o"),
            positive("panel_width", "Shorter distance of the stiffeners of a plate.", "mm", "b"),
            positive("plate", "Thickness of this plate.", "mm", "t"),
            optional_zero("water_depth", "Depth of the water in the box.", "mm", "h", "dry box"),
            positive("box_width", "Clear width of the box.", "m", "B", required=False),
            positive(
                "water_length", "Length of the box with water, at the middle of the span.", "m", "l_w", required=False
            ),
            positive("span", "Span of the girder.", "m", "l", required=False),
            Param(
                "water_density",
                "Density of the water.",
                unit="kg/m**3",
                symbol="ρ_w",
                default=1000.0,
                default_reason="fresh water",
                hard_min=900.0,
                hard_max=1300.0,
            ),
            positive("box_volume", "Air volume of the box.", "m**3", "V", required=False),
            Param(
                "heating_rate",
                "How fast the air gets warmer, in kelvin for each hour.",
                unit="K/hour",
                symbol="r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "vent_pressure", "Pressure difference that is accepted at the vent.", "kPa", "Δp_v", required=False
            ),
            Param(
                "flow_coefficient",
                "Flow coefficient of the vent hole.",
                unit="1",
                symbol="C_d",
                required=False,
                hard_min=0.05,
                hard_max=1.0,
            ),
            Param(
                "air_density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                default=1.2,
                default_reason="air at about 20 °C and sea level",
                hard_min=0.5,
                hard_max=2.0,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="GPa",
                symbol="E",
                default=210.0,
                default_reason="structural steel",
                hard_min=1.0,
                hard_max=400.0,
            ),
        ),
        outputs=(
            Output("over_pressure", "Pressure inside less pressure outside.", "kPa", "Δp"),
            Output("inside_pressure", "Absolute pressure in the box.", "kPa", "p_2"),
            Output("plate_stress", "Bending stress of the plate at the stiffeners.", "MPa", "σ"),
            Output("plate_deflection", "Deflection of the plate.", "mm", "f"),
            Output("water_load", "Load of the water for each metre.", "kN/m", "q_w"),
            Output("water_pressure", "Pressure of the water on the bottom plate.", "kPa", "p_w"),
            Output("water_mass", "Mass of the water.", "t", "m_w"),
            Output("water_moment", "Extra bending moment at midspan.", "kN*m", "M"),
            Output("vent_flow", "Air that must leave the box.", "l/min", "Q"),
            Output("vent_area", "Smallest area of the vent.", "mm**2", "A"),
            Output("vent_diameter", "Diameter of one round hole with this area.", "mm", "d"),
        ),
        formulas=(
            "p_2 = p_1·(t_2 + 273.15)/(t_1 + 273.15), Δp = p_2 − p_o",
            "σ = |Δp|·b²/(2·t²), f = |Δp|·b⁴·(1 − 0.3²)/(32·E·t³)",
            "q_w = ρ_w·g·h·B, p_w = ρ_w·g·h",
            "m_w = q_w·l_w/g, M = q_w·l_w·(2·l − l_w)/8",
            "Q = V·r/(t_2 + 273.15)",
            "A = Q/(C_d·√(2·Δp_v/ρ)), d = √(4·A/π)",
        ),
        assumptions=(
            "The box is airtight and its volume stays the same.",
            "The plate acts as a strip that is held fast at two stiffeners. Long panels come close to that.",
            "The air leaves through the vent without friction, apart from the flow coefficient.",
        ),
        limitations=(
            "The temperature of the air in the box is not that of the weather. In the sun the plates can be much hotter.",
            "Air that is sucked in at night brings moisture. Drain holes at the lowest points and paint inside prevent rust and water.",
            "Add the stress to that of the wheel loads. Fatigue from the daily change is left out.",
            "Water that freezes needs more space and can bend the plates. This is not included.",
        ),
        sources=(
            GAS,
            STATICS,
        ),
        related=(
            "mechanical/K-2501",
            "mechanical/K-3007",
        ),
        formula=_formula,
    )
)
