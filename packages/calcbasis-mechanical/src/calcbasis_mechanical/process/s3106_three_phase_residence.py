"""mechanical/S-3106 — residence times of oil and water in a horizontal separator."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import MECHANICS, positive, segment_area

CALC_ID = "mechanical/S-3106"


def _formula(v, ctx):
    d, length = v["vessel_diameter"] / 1000.0, v["effective_length"] / 1000.0
    level, interface = v["liquid_level"] / 1000.0, v["interface_level"] / 1000.0
    if not interface < level <= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the interface must be below the liquid level, and that within the vessel.",
            hint="Both levels count from the lowest point of the shell.",
        )
    water_area = segment_area(d, interface)
    oil_area = segment_area(d, level) - water_area
    shell = math.pi * d**2 / 4.0
    oil_time = oil_area * length / v["oil_flow"] * 60.0
    water_time = water_area * length / v["water_flow"] * 60.0
    out = {
        "oil_time": oil_time,
        "water_time": water_time,
        "oil_volume": oil_area * length,
        "water_volume": water_area * length,
        "oil_velocity": v["oil_flow"] / 3600.0 / oil_area * 1000.0,
        "water_velocity": v["water_flow"] / 3600.0 / water_area * 1000.0,
        "gas_share": 1.0 - (oil_area + water_area) / shell,
    }
    needs = []
    if v["required_oil_time"] is not None:
        needs.append(v["required_oil_time"] / oil_time)
        if needs[-1] > 1.0:
            ctx.warn("oil_too_short", "The oil leaves before the required time.")
    if v["required_water_time"] is not None:
        needs.append(v["required_water_time"] / water_time)
        if needs[-1] > 1.0:
            ctx.warn("water_too_short", "The water leaves before the required time.")
    if needs:
        out["required_length"] = max(needs) * length * 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Oil and water retention times in a three-phase separator",
        version="1.0.0",
        summary=(
            "Time that oil and water each stay in a lying three-phase separator, from its diameter, effective "
            "length, oil level and oil-water interface, compared with the times you require. Gives the length "
            "that meets both."
        ),
        keywords=(
            "three phase separator retention time",
            "oil retention time",
            "water retention time",
            "free water knockout",
            "interface level separator",
            "三相分离器停留时间",
            "油相停留时间",
            "水相停留时间",
            "卧式三相分离器",
            "游离水脱除器",
        ),
        inputs=(
            positive("vessel_diameter", "Inside diameter of the vessel.", "mm", "D"),
            positive(
                "effective_length",
                "Length in which the liquids settle, from the inlet zone to the oil weir.",
                "mm",
                "L_e",
            ),
            positive("liquid_level", "Height of the oil surface.", "mm", "h_l"),
            positive("interface_level", "Height of the oil-water interface.", "mm", "h_w"),
            positive("oil_flow", "Flow of the oil.", "m**3/h", "Q_o"),
            positive("water_flow", "Flow of the water.", "m**3/h", "Q_w"),
            positive(
                "required_oil_time",
                "Time the oil needs, from a bottle test or a standard.",
                "min",
                "t_ro",
                required=False,
            ),
            positive("required_water_time", "Time the water needs.", "min", "t_rw", required=False),
        ),
        outputs=(
            Output("oil_time", "Residence time of the oil.", "min", "t_o"),
            Output("water_time", "Residence time of the water.", "min", "t_w"),
            Output("oil_volume", "Oil in the effective length.", "m**3", "V_o"),
            Output("water_volume", "Water in the effective length.", "m**3", "V_w"),
            Output("oil_velocity", "Mean velocity of the oil.", "mm/s", "u_o"),
            Output("water_velocity", "Mean velocity of the water.", "mm/s", "u_w"),
            Output("gas_share", "Share of the cross-section left for gas.", "1", "x_g"),
            Output("required_length", "Effective length that meets the required times.", "mm", "L_n"),
        ),
        formulas=(
            "S(h) = R²·arccos[(R − h)/R] − (R − h)·√(2·R·h − h²), R = D/2",
            "A_w = S(h_w), A_o = S(h_l) − S(h_w)",
            "V_o = A_o·L_e, V_w = A_w·L_e",
            "t_o = V_o/Q_o, t_w = V_w/Q_w",
            "u_o = Q_o/A_o, u_w = Q_w/A_w",
            "x_g = 1 − 4·(A_o + A_w)/(π·D²)",
            "L_n = L_e·max(t_ro/t_o, t_rw/t_w)",
        ),
        assumptions=(
            ("Each liquid fills its layer evenly and flows without short cuts."),
            ("The heads and the space behind the oil weir are left out."),
        ),
        limitations=(
            ("The required times are not built in; they depend on the oil, the temperature and the emulsion."),
            ("Real vessels have dead zones, so the shortest path takes less time than the mean."),
            (
                "Also check that droplets can settle through each layer (mechanical/S-3001) and that the gas has "
                "room (mechanical/S-2102)."
            ),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/S-3105",
            "mechanical/S-3001",
            "mechanical/S-2102",
            "mechanical/S-3002",
        ),
        formula=_formula,
    )
)
