"""mechanical/M-3406 — plastic plain bearing on a steel shaft: temperature, permissible pv and running clearance."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-3406"
REXROTH = Source(
    title="Plastic plain bearings, catalog R999000490 (2003-04), calculation of the bearing load and the running clearance",
    publisher="Bosch Rexroth, reprinted by MEG Group",
    license_status="method_cited",
    section="Equations 1 to 6 and 10 to 12, tables 3 to 6, worked example",
    url="https://automation-control.meggroup.com.au/wp-content/uploads/sites/4/2023/11/Bosch-Rexroth-Plastic-Plain-Bearings-catalogue.pdf",
    note="Read on 2026-12-23. The numerical form of the permissible pv gives all 51 values of table 6 within one unit or 4 %, and the "
    "worked example. With the conductivities printed beside it, its leading number would be 36.1 instead of 37.3; the table follows 37.3.",
)
# Friction coefficients of polyamide on steel
FRICTION = {"dry": 0.35, "greased_once": 0.12, "greased_continuously": 0.09, "water": 0.04}
SWELLING = {"dry": 0.003, "greased_once": 0.003, "greased_continuously": 0.003, "water": 0.020}
# Heat that leaves per area d·l and kelvin: 373·(1/s + 8.33/l) W/(m²·K), s and l in mm
WALL, SHAFT = 373.0, 373.0 * 8.33
POLYAMIDE = 0.23
ROOM = 20.0


def _formula(v, ctx):
    bore, length, wall = v["bore"], v["length"], v["wall"]
    pressure = v["load"] / (bore * length)
    speed = math.pi * bore * v["speed"] / 60e3
    wet = v["lubrication"] == "water"
    friction = FRICTION[v["lubrication"]] if v["friction_coefficient"] is None else v["friction_coefficient"]
    power = friction * v["load"] * speed
    if v["highest_temperature"] <= v["ambient_temperature"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bearing cannot give off heat if the surroundings are as hot as it may become.",
            hint="Give an ambient_temperature below highest_temperature.",
        )
    out = {
        "pressure": pressure,
        "sliding_speed": speed,
        "pv": pressure * speed,
        "friction_result": friction,
        "friction_power": power,
        "pressure_use": pressure / v["permissible_pressure"],
    }
    hottest = v["ambient_temperature"]
    if not wet:
        transfer = WALL * v["thermal_conductivity"] / POLYAMIDE / wall + SHAFT / length  # W/(m²·K)
        rise = power / (transfer * bore * length * 1e-6)
        hottest += rise
        allowed = transfer * (v["highest_temperature"] - v["ambient_temperature"]) / friction / 1e6
        out |= {
            "temperature_rise": rise,
            "bearing_temperature": hottest,
            "permissible_pv": allowed,
            "pv_use": out["pv"] / allowed,
            "heat_transfer": transfer,
        }
        if out["pv_use"] > 1.0 + 1e-9:
            ctx.warn(
                "bearing_too_hot",
                f"The bearing reaches {hottest:.0f} °C, above {v['highest_temperature']:.0f} °C. Wear then grows fast. Use a longer "
                "bearing, a thinner wall, grease, or less speed.",
            )
    if out["pressure_use"] > 1.0 + 1e-9:
        ctx.warn("pressure_high", "The mean pressure is above the permissible one.")
    if hottest - ROOM > 200.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bearing would reach {hottest:.0f} °C. No common plastic works there.",
            hint="Reduce load or speed, or use a metal bearing.",
        )
    least = 0.004 * bore
    growth = 3.0 * wall * (SWELLING[v["lubrication"]] + v["expansion"] * 1e-6 * max(hottest - ROOM, 0.0))
    return out | {
        "least_clearance": least,
        "wall_growth": growth,
        "assembly_clearance": least + growth,
        "housing_bore": bore + 2.0 * wall + least + growth,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Plastic plain bearing: temperature, permissible pv and running clearance",
        version="1.0.0",
        summary="Pressure, sliding speed, friction heat and temperature of a polyamide bush on a steel shaft, the pv value it can take, "
        "and the clearance that it needs when it is fitted.",
        keywords=(
            "plastic plain bearing",
            "polymer bushing",
            "nylon bushing clearance",
            "plastic bushing pv limit",
            "polyamide plain bearing temperature",
            "VDI 2204",
            "plastic sleeve bearing",
            "塑料滑动轴承",
            "尼龙轴套 间隙",
            "塑料轴套 pv 值",
            "聚酰胺滑动轴承",
        ),
        inputs=(
            positive("load", "Radial load on the bearing.", "N", "F"),
            positive("bore", "Bore of the bearing, the shaft diameter.", "mm", "d"),
            positive("length", "Length of the bore that carries, without a flange.", "mm", "l"),
            positive("wall", "Wall thickness of the plastic.", "mm", "s"),
            Param(
                "speed",
                "Speed of the shaft, turning without a stop.",
                unit="rpm",
                symbol="n",
                hard_min=0.0,
            ),
            Param(
                "lubrication",
                "dry; greased_once: at assembly; greased_continuously: a grease store or oil mist; water: runs in water or oil. It sets "
                "the friction and the swelling.",
                kind="choice",
                choices=tuple(FRICTION),
            ),
            optional(
                "friction_coefficient",
                "Friction coefficient, if known. Left out: 0.35 dry, 0.12 greased once, 0.09 greased continuously, 0.04 in water.",
                None,
                "μ",
            ),
            Param(
                "ambient_temperature",
                "Temperature of the shaft and the housing away from the bearing.",
                unit="degC",
                symbol="θ_0",
                default=20.0,
                default_reason="room temperature",
                hard_min=-50.0,
                hard_max=150.0,
            ),
            Param(
                "highest_temperature",
                "Highest temperature for lasting service of the plastic.",
                unit="degC",
                symbol="θ_max",
                default=80.0,
                default_reason="polyamide, value of the catalog",
                hard_min=0.0,
                hard_max=250.0,
            ),
            positive(
                "permissible_pressure",
                "Permissible mean pressure at low speed.",
                "MPa",
                "p_max",
                required=False,
                default=25.0,
                default_reason="polyamide, value of the catalog",
            ),
            positive(
                "expansion",
                "Linear thermal expansion of the plastic.",
                "um/(m*K)",
                "α",
                required=False,
                default=70.0,
                default_reason="polyamide, value of the catalog",
            ),
            positive(
                "thermal_conductivity",
                "Thermal conductivity of the plastic.",
                "W/(m*K)",
                "λ",
                required=False,
                default=POLYAMIDE,
                default_reason="polyamide, value of the catalog",
            ),
        ),
        outputs=(
            Output("pressure", "Mean pressure on the projected area.", "MPa", "p"),
            Output("sliding_speed", "Sliding speed.", "m/s", "v"),
            Output("pv", "Pressure times sliding speed.", "MPa*m/s", "pv"),
            Output(
                "permissible_pv",
                "Value at which the bearing just reaches its highest temperature.",
                "MPa*m/s",
                "pv_max",
            ),
            Output("pv_use", "Value over the permissible one.", "1", "u_pv"),
            Output("pressure_use", "Mean pressure over the permissible one.", "1", "u_p"),
            Output("friction_power", "Friction heat.", "W", "Q"),
            Output("temperature_rise", "Rise of the bearing above the surroundings.", "delta_degC", "Δθ"),
            Output("bearing_temperature", "Temperature of the bearing.", "degC", "θ"),
            Output(
                "assembly_clearance",
                "Clearance on the diameter that the bearing needs when it is fitted dry and cool.",
                "mm",
                "h",
            ),
            Output("housing_bore", "Bore of the housing that gives this clearance.", "mm", "D"),
            Output("least_clearance", "Clearance that must remain in service.", "mm", "h_0"),
            Output("wall_growth", "Loss of clearance by swelling and heat.", "mm", "h_1"),
            Output("friction_result", "Friction coefficient used.", "1", "μ", True),
            Output("heat_transfer", "Heat that leaves per projected area and kelvin.", "W/(m**2*K)", "k", True),
        ),
        formulas=(
            "p = F/(d·l), v = π·d·n, Q = μ·F·v",
            "k = 373·(λ/0.23)/s + 373·8.33/l, k in W/(m²·K), s and l in mm",
            "Δθ = Q/(k·d·l), θ = θ_0 + Δθ, pv_max = k·(θ_max − θ_0)/μ",
            "h_0 = 0.004·d, h_1 = 3·s·(ε + α·(θ − 20 °C)), h = h_0 + h_1, D = d + 2·s + h",
        ),
        assumptions=(
            "The shaft is steel and turns; the bearing sits in a metal housing that carries the heat away.",
            "Swelling by moisture ε is 0.3 % in air and 2 % in water, values of the catalog for polyamide.",
            "The bush is held in the housing, so all growth of the wall goes into the bore.",
        ),
        limitations=(
            "The heat balance does not hold for bearings that run in water or oil. For these only pressure, speed and clearance are given.",
            "The numbers belong to polyamide. For another plastic give its friction, temperature, expansion, conductivity and pressure; its "
            "swelling is then only roughly right.",
            "For short runs with pauses the bearing stays cooler. Wear is not calculated.",
            "VDI 2204, which many makers quote, was not read.",
        ),
        sources=(REXROTH,),
        related=("mechanical/M-3404", "mechanical/M-3409", "mechanical/M-1108", "mechanical/M-3407"),
        formula=_formula,
    )
)
