"""mechanical/N-6107 — displacement ventilation."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FLOW_ELEMENTS, GB_50736_AIR, scope_error
from ._smoke import AIR

CALC_ID = "mechanical/N-6107"


def _formula(v, ctx):
    top, height, floor = v["clean_height"], v["room_height"], v["floor_area"]
    if top >= height:
        raise scope_error(CALC_ID, "the clean height is not below the ceiling.", "Lower clean_height.")
    flow = 0.0
    for source in v["sources"]:
        rise = top - source["top_height"]
        if rise > 0.0:
            plume = 0.006 * source["convective_heat"] ** (1 / 3) * (rise + source["virtual_origin"]) ** (5 / 3)
            flow += 3600.0 * source["number"] * plume
    if flow <= 0.0:
        raise scope_error(CALC_ID, "no source lies below the clean height.", "Give the sources in the occupied zone.")
    out = {"flow": flow, "specific_flow": flow / floor, "air_changes": flow / (floor * height)}
    if height <= 2.7:
        ctx.warn("low_room", "Clause 7.4.7 asks for a clear height above 2.7 m.")
    if top < 1.1 * (1.0 - 1e-9):
        ctx.warn("low_clean_zone", "The clean zone should reach at least 1.1 m, the head of a sitting person.")
    supply, load = v["supply_temperature"], v["sensible_load"]
    if supply is not None and supply < 18.0:
        ctx.warn("cold_supply", "Clause 7.4.7 asks for supply air of at least 18 °C.")
    if load is not None:
        out["specific_load"] = 1000.0 * load / floor
        if out["specific_load"] > 120.0 * (1.0 + 1e-9):
            ctx.warn("high_load", "Clause 7.4.7 allows up to 120 W/m² for displacement ventilation.")
        if supply is not None:
            exhaust = supply + 3600.0 * load / (v["air_density"] * 1.01 * flow)
            if exhaust > 60.0:
                raise scope_error(
                    CALC_ID,
                    f"the exhaust air would reach {exhaust:.0f} °C.",
                    "The flow of the plumes cannot carry this load: check the sources and the load.",
                )
            out["exhaust_temperature"] = exhaust
    if v["vertical_difference"] is not None:
        out["dissatisfied"] = 100.0 / (1.0 + math.exp(5.76 - 0.856 * v["vertical_difference"]))
        if v["vertical_difference"] > 3.0 + 1e-9:
            ctx.warn("vertical_difference", "Clause 7.4.7 allows 3 °C between 0.1 m and 1.1 m.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Displacement ventilation: air flow for a clean occupied zone",
        version="1.0.0",
        summary=(
            "Supply air that keeps the warm, used air above a chosen height in a room with displacement "
            "ventilation, from the thermal plumes of persons and machines, with the exhaust temperature and the "
            "checks of clause 7.4.7 of GB 50736."
        ),
        keywords=(
            "displacement ventilation",
            "stratification height",
            "thermal plume",
            "clean zone",
            "vertical temperature difference",
            "low velocity supply",
            "置换通风",
            "热分层高度",
            "置换送风量",
            "烟羽流量",
            "垂直温差",
        ),
        inputs=(
            Param(
                "sources",
                "Kinds of heat sources.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    Param(
                        "number",
                        "Number of these sources, standing apart.",
                        symbol="n_j",
                        hard_min=1.0,
                        hard_max=1000.0,
                        whole=True,
                    ),
                    Param(
                        "convective_heat",
                        "Heat that one source gives to the air.",
                        unit="W",
                        symbol="Φ_j",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("top_height", "Height of its top above the floor.", unit="m", symbol="h_j", hard_min=0.0),
                    Param(
                        "virtual_origin",
                        "Virtual origin below the top, about twice the width of the source.",
                        unit="m",
                        symbol="y_j",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "clean_height",
                "Height up to which the air shall stay clean: 1.1 m for sitting, 1.8 m for standing persons.",
                unit="m",
                symbol="h_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "room_height", "Clear height of the room.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("floor_area", "Floor area.", unit="m**2", symbol="A_f", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "sensible_load",
                "Sensible cooling load of the room.",
                unit="kW",
                symbol="Q_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "supply_temperature",
                "Temperature of the supply air.",
                unit="degC",
                symbol="t_s",
                hard_min=5.0,
                hard_max=40.0,
                required=False,
            ),
            Param(
                "vertical_difference",
                "Air at 1.1 m above that at 0.1 m.",
                unit="delta_degC",
                symbol="Δt_v",
                hard_min=0.0,
                hard_max=8.0,
                required=False,
            ),
            AIR,
        ),
        outputs=(
            Output("flow", "Supply air.", "m**3/h", "V"),
            Output("specific_flow", "Supply air per floor area.", "m**3/(h*m**2)", "q_f"),
            Output("air_changes", "Air changes per hour.", "1/h", "N"),
            Output("specific_load", "Cooling load per floor area.", "W/m**2", "q_s"),
            Output("exhaust_temperature", "Temperature of the exhaust air.", "degC", "t_e"),
            Output("dissatisfied", "Persons dissatisfied with the vertical temperature difference.", "percent", "PD"),
        ),
        formulas=(
            "V = 3600·Σ n_j·0.006·Φ_j^(1/3)·(h_s − h_j + y_j)^(5/3), for sources with h_j < h_s",
            "q_f = V/A_f",
            "N = V/(A_f·H)",
            "q_s = 1000·Q_s/A_f",
            "t_e = t_s + 3600·Q_s/(ρ·c_p·V), c_p = 1.01 kJ/(kg·K)",
            "PD = 100/(1 + exp(5.76 − 0.856·Δt_v))",
        ),
        assumptions=(
            (
                "The supply air enters slowly near the floor. The clean zone ends where the plumes carry as much air "
                "as is supplied."
            ),
            ("The plumes rise freely and apart from each other in air of one temperature. Φ is in W and lengths in m."),
        ),
        limitations=(
            "The clean height is a mean: cold walls and moving persons mix the zones.",
            (
                "Give the heat to the air only, not radiation. The source gives 40 to 60 % for small devices and 30 "
                "to 50 % for large machines."
            ),
            "The plume equation is valid from a height of 2 to 3 widths above the source.",
            (
                "Clause 7.4.7 also asks for pollutants that come from the warm sources and no other air streams in "
                "the room."
            ),
        ),
        sources=(
            FLOW_ELEMENTS,
            GB_50736_AIR,
        ),
        related=(
            "mechanical/N-6111",
            "mechanical/N-6103",
            "mechanical/N-6108",
        ),
        formula=_formula,
    )
)
