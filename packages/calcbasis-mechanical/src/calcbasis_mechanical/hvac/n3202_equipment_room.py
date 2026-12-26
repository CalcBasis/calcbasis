"""mechanical/N-3202 — ventilation of an equipment room."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736, missing, scope_error

CALC_ID = "mechanical/N-3202"


def _formula(v, ctx):
    out, flows = {}, []
    if v["heat"] > 0.0:
        cold, warm = v["supply_temperature"], v["exhaust_temperature"]
        if cold is None:
            raise missing(CALC_ID, "the heat needs the temperature of the air that enters.", "Give supply_temperature.")
        if warm <= cold:
            raise scope_error(CALC_ID, "the air enters as warm as it may leave.", "Use a cooling unit.")
        if warm - cold < 5.0:
            ctx.warn("small_difference", "Less than 5 K are left to carry off heat: compare with a cooling unit.")
        out["heat_flow"] = 3600.0 * v["heat"] / (1.01 * v["density"] * (warm - cold))
        flows.append(out["heat_flow"])
    if v["air_changes"] is not None:
        if v["volume"] is None:
            raise missing(CALC_ID, "air changes need the volume.", "Give volume.")
        out["change_flow"] = v["air_changes"] * v["volume"]
        flows.append(out["change_flow"])
    if not flows:
        raise missing(CALC_ID, "neither heat nor air changes are given.", "Give one of them.")
    exhaust = max(flows)
    burnt = 7.0 * v["engine_power"] + v["combustion_air"]
    out |= {"exhaust_flow": exhaust, "supply_flow": exhaust + burnt, "combustion_flow": burnt}
    if v["opening_velocity"] is not None:
        out["free_area"] = (exhaust + burnt) / (3600.0 * v["opening_velocity"])
    if v["volume"] is not None:
        out["resulting_changes"] = exhaust / v["volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equipment room: ventilation for transformers, pumps, boilers and generators",
        version="1.0.0",
        summary=(
            "Exhaust and supply air of a room with electrical or mechanical equipment: from its heat and the "
            "allowed temperature, from air changes, and with the air that engines or burners take from the room."
        ),
        keywords=(
            "equipment room ventilation",
            "transformer room ventilation",
            "electrical room cooling air",
            "generator room ventilation",
            "pump room air changes",
            "设备机房通风",
            "变配电室通风",
            "柴油发电机房",
            "水泵房换气次数",
            "电梯机房",
        ),
        inputs=(
            Param(
                "heat",
                "Heat that the equipment gives to the room.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                default=0.0,
                default_reason="not known: the air changes count",
            ),
            Param(
                "supply_temperature",
                "Temperature of the air that enters, in summer.",
                unit="degC",
                symbol="t_j",
                hard_min=-40.0,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "exhaust_temperature",
                "Highest temperature of the air that leaves.",
                unit="degC",
                symbol="t_p",
                hard_min=-20.0,
                hard_max=80.0,
                soft_max=40.0,
                range_reason="at most 40 °C for transformer and switch rooms",
                default=40.0,
                default_reason="limit of the code for transformer and switch rooms",
            ),
            Param(
                "volume",
                "Volume of the room.",
                unit="m**3",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "air_changes",
                "Air changes per hour for this kind of room; the code has 4 for clean water pumps up to 12 for sewage pumps and heat stations.",
                unit="1/h",
                symbol="n_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "engine_power",
                "Rated power of diesel engines that take their air from the room.",
                unit="kW",
                symbol="P_e",
                hard_min=0.0,
                default=0.0,
                default_reason="no engine",
            ),
            Param(
                "combustion_air",
                "Other combustion air taken from the room.",
                unit="m**3/h",
                symbol="L_o",
                hard_min=0.0,
                default=0.0,
                default_reason="no burners",
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
            Param(
                "opening_velocity",
                "Velocity in the free area of the supply openings.",
                unit="m/s",
                symbol="v_o",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("exhaust_flow", "Exhaust air.", "m**3/h", "L_p"),
            Output("supply_flow", "Supply air: exhaust and combustion air.", "m**3/h", "L_j"),
            Output("heat_flow", "Air for the heat.", "m**3/h", "L_q"),
            Output("change_flow", "Air by air changes.", "m**3/h", "L_n"),
            Output("combustion_flow", "Combustion air of engines and burners.", "m**3/h", "L_c"),
            Output("free_area", "Free area of the supply openings.", "m**2", "F_o"),
            Output("resulting_changes", "Air changes by the exhaust.", "1/h", "n_p"),
        ),
        formulas=(
            "L_q = 3600·Q/[1.01·ρ·(t_p − t_j)]",
            "L_n = n_a·V_r",
            "L_p = max(L_q, L_n)",
            "L_c = 7·P_e + L_o",
            "L_j = L_p + L_c",
            "F_o = L_j/(3600·v_o), n_p = L_p/V_r",
        ),
        assumptions=(
            "The density counts for the air flow through the fans.",
            "A diesel engine takes 7 m³/h of air per kW of rated power, from the explanation of the code.",
        ),
        limitations=(
            "When the air outdoors is nearly as warm as allowed, use a cooling unit instead.",
            "Radiators of generators blow much more air through the room; use the data of the maker.",
            "Emergency ventilation for gas is a separate check, see mechanical/N-3113.",
        ),
        sources=(GB_50736,),
        related=(
            "mechanical/Q-8207",
            "mechanical/H-9106",
            "mechanical/N-3201",
        ),
        formula=_formula,
    )
)
