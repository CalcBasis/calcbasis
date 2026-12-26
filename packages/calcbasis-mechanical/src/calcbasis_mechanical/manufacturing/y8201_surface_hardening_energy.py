"""mechanical/Y-8201 — power and speed in induction or laser hardening."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SURFACE_HEAT, need, one_of, reject_unused, scope_error

CALC_ID = "mechanical/Y-8201"


def _formula(v, ctx):
    depth = v["depth"]
    if v["shape"] == "flat":
        need(CALC_ID, v, ("width",), "a flat track")
        reject_unused(CALC_ID, v, ("diameter",), "a flat track")
        around, area = v["width"], v["width"] * depth
    else:
        need(CALC_ID, v, ("diameter",), "a shaft")
        reject_unused(CALC_ID, v, ("width",), "a shaft")
        if depth > 0.5 * v["diameter"]:
            raise scope_error(CALC_ID, "the depth is larger than the radius.", "Check depth and diameter.")
        around, area = math.pi * v["diameter"], math.pi * (v["diameter"] - depth) * depth
    rise = v["mean_temperature"] - v["start_temperature"]
    if rise <= 0.0:
        raise scope_error(CALC_ID, "the layer does not get hotter.", "Check the temperatures.")
    # J per mm of track
    heat = v["density"] * 1e-9 * area * v["heat_capacity"] * rise
    share = v["useful_share"] / 100.0
    if one_of(CALC_ID, v, ("power", "speed")) == "power":
        power = v["power"]
        speed = 1000.0 * power * share / heat
    else:
        speed = v["speed"]
        power = heat * speed / share / 1000.0
    out = {
        "speed_result": speed,
        "power_result": power,
        "useful_power": power * share,
        "track_energy": 1000.0 * power / speed,
    }
    if v["heated_length"] is not None:
        out["heating_time"] = v["heated_length"] / speed
        out["power_density"] = 1000.0 * power / (v["heated_length"] * around)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Power and speed in induction or laser hardening",
        version="1.0.0",
        summary="Power for a hardened track at a given speed, or the speed at a given power, from the heat of the layer and the share of the power that reaches it, for flat tracks and round shafts.",
        keywords=(
            "induction hardening",
            "laser hardening",
            "scanning speed",
            "surface hardening power",
            "感应淬火",
            "激光淬火",
            "扫描速度",
            "表面淬火功率",
        ),
        inputs=(
            Param(
                "shape",
                "Flat track, or shaft hardened around its circumference.",
                kind="choice",
                choices=("flat", "shaft"),
            ),
            Param(
                "width",
                "Width of the flat track.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter",
                "Diameter of the shaft.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth heated above the hardening temperature.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_temperature",
                "Temperature before.",
                unit="degC",
                symbol="T_0",
                required=False,
                default=20.0,
                default_reason="cold part",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "mean_temperature",
                "Mean temperature of the heated layer.",
                unit="degC",
                symbol="T_m",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "density", "Density of the metal.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "heat_capacity",
                "Mean specific heat with the transformation.",
                unit="J/(kg*K)",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "useful_share",
                "Share of the power that stays in the layer: coupling times losses to the core.",
                unit="percent",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "power",
                "Power of the generator or the beam.",
                unit="kW",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Speed of the track.",
                unit="mm/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heated_length",
                "Length of the coil or the beam along the track.",
                unit="mm",
                symbol="l_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("speed_result", "Speed.", "mm/s", "v_r"),
            Output("power_result", "Power.", "kW", "P_r"),
            Output("useful_power", "Power that heats the layer.", "kW", "P_u"),
            Output("track_energy", "Energy drawn per length of track.", "kJ/m", "E_l"),
            Output("heating_time", "Time under the coil or the beam.", "s", "t_h"),
            Output("power_density", "Power over the heated surface.", "W/mm**2", "q"),
        ),
        formulas=(
            "P·η = ρ·A·v·c·(T_m − T_0)",
            "A = b·s, A = π·(D − s)·s (shaft)",
            "E_l = P/v, t_h = l_h/v, q = P/(l_h·b)",
        ),
        assumptions=(
            "Steady movement; start and end of the track are not covered.",
            "The whole layer is counted with one mean temperature.",
        ),
        limitations=(
            "The useful share is the uncertain number: find it from a trial track and then scale.",
            "Whether the depth can be reached without melting the surface depends on heat conduction and, for induction, on the frequency (H-8204).",
            "The part must be able to quench itself or be sprayed.",
        ),
        sources=(SURFACE_HEAT,),
        related=(
            "mechanical/H-8204",
            "mechanical/Y-8005",
            "mechanical/Y-8001",
        ),
        formula=_formula,
    )
)
