"""mechanical/N-3203 — ventilation of an underground garage."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736, JGJ_100, MEASURES_2009, missing, scope_error, share

CALC_ID = "mechanical/N-3203"


CHANGES = {"frequent": (6.0, 500.0), "ordinary": (5.0, 400.0), "rare": (4.0, 300.0)}


def _formula(v, ctx):
    changes, per_car = CHANGES[v["traffic"]]
    volume = v["floor_area"] * min(v["room_height"], 3.0)
    rule = changes * volume if v["parking"] == "single" else per_car * v["cars"]
    out = {"rule_flow": rule}
    flow = rule
    data = [v["use_rate"], v["running_time"], v["gas_concentration"]]
    if None not in data:
        if v["incoming"] >= v["allowed"]:
            raise scope_error(CALC_ID, "the air that enters has as much carbon monoxide as allowed.", "Check it.")
        rate, minutes, content = data
        emission = v["cars"] * rate * minutes * v["exhaust_gas"] * content  # mg/h
        out["emission"] = emission / 1000.0
        out["dilution_flow"] = emission / (v["allowed"] - v["incoming"])
        flow = max(rule, out["dilution_flow"])
        if flow > rule:
            ctx.warn("dilution_decides", "The carbon monoxide needs more air than the rule.")
    elif data != [None, None, None]:
        raise missing(CALC_ID, "the dilution needs more data.", "Give use_rate, running_time and gas_concentration.")
    else:
        ctx.warn("rule_only", "Only the rule was used. The code prefers to check the carbon monoxide as well.")
    return out | {
        "exhaust_flow": flow,
        "supply_flow": v["supply_share"] * flow,
        "air_changes": flow / volume,
        "flow_per_car": flow / v["cars"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Underground garage: exhaust air by air changes, per car and by carbon monoxide",
        version="1.0.0",
        summary=(
            "Exhaust and supply air of a closed garage: air changes with at most 3 m of height, flow per car for "
            "stacked parking, and dilution of the carbon monoxide of the running engines."
        ),
        keywords=(
            "garage ventilation",
            "car park ventilation",
            "underground parking exhaust",
            "carbon monoxide car park",
            "air changes garage",
            "汽车库通风",
            "地下车库排风量",
            "车库换气次数",
            "一氧化碳稀释",
            "机械停车库",
        ),
        inputs=(
            Param(
                "floor_area",
                "Floor area of the garage.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "room_height",
                "Clear height of the storey.",
                unit="m",
                symbol="H_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("cars", "Number of parking places.", symbol="n_k", hard_min=1.0, whole=True),
            Param(
                "traffic",
                "frequent: shops and the like. ordinary: other buildings. rare: dwellings.",
                kind="choice",
                choices=("frequent", "ordinary", "rare"),
                default="ordinary",
                default_reason="buildings that are neither shops nor dwellings",
            ),
            Param(
                "parking",
                "single: one car above each place on the floor. stacked: all or some places in two or more layers.",
                kind="choice",
                choices=("single", "stacked"),
                default="single",
                default_reason="no parking machines",
            ),
            share(
                "use_rate",
                "Cars that leave or enter in one hour, as share of the places; for the dilution.",
                "k_u",
                required=False,
            ),
            Param(
                "running_time",
                "Time that the engine of one car runs in the garage.",
                unit="min",
                symbol="t_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "exhaust_gas",
                "Exhaust gas of one running engine per minute.",
                unit="m**3/min",
                symbol="m_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_min=0.02,
                soft_max=0.025,
                range_reason="range of the code for passenger cars",
                default=0.025,
                default_reason="upper value of the code",
            ),
            Param(
                "gas_concentration",
                "Carbon monoxide in the exhaust gas, at the state for which the volume counts.",
                unit="mg/m**3",
                symbol="y_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "allowed",
                "Carbon monoxide allowed in the garage.",
                unit="mg/m**3",
                symbol="y_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=30.0,
                default_reason="limit for short stay named in the code",
            ),
            Param(
                "incoming",
                "Carbon monoxide in the air that enters.",
                unit="mg/m**3",
                symbol="y_o",
                hard_min=0.0,
                default=0.0,
                default_reason="clean air; streets have a few mg/m³",
            ),
            Param(
                "supply_share",
                "Supply air as share of the exhaust.",
                symbol="x_s",
                hard_min=0.0,
                hard_max=1.0,
                soft_min=0.8,
                soft_max=0.9,
                range_reason="0.8 to 0.9 in the code",
                default=0.85,
                default_reason="middle of the range of the code",
            ),
        ),
        outputs=(
            Output("exhaust_flow", "Exhaust air.", "m**3/h", "L_p"),
            Output("supply_flow", "Supply air.", "m**3/h", "L_j"),
            Output("rule_flow", "Flow by air changes or per car.", "m**3/h", "L_r"),
            Output("dilution_flow", "Flow that dilutes the carbon monoxide.", "m**3/h", "L_g"),
            Output("emission", "Carbon monoxide set free.", "g/h", "G_c"),
            Output("air_changes", "Air changes of the counted volume.", "1/h", "n_a"),
            Output("flow_per_car", "Exhaust per parking place.", "m**3/h", "L_k"),
        ),
        formulas=(
            "V_c = A_f·min(H_r, 3 m)",
            "L_r = n·V_c, n = 6 (frequent), 5 (ordinary), 4 (rare) (single)",
            "L_r = q·n_k, q = 500 (frequent), 400 (ordinary), 300 (rare) (stacked)",
            "G_c = n_k·k_u·t_r·m_g·y_g",
            "L_g = G_c/(y_a − y_o)",
            "L_p = max(L_r, L_g), L_j = x_s·L_p",
            "n_a = L_p/V_c, L_k = L_p/n_k",
        ),
        assumptions=(
            "The gas mixes with the whole air of the garage.",
            "Carbon monoxide decides: when it is diluted enough, so are the other parts of the exhaust gas.",
        ),
        limitations=(
            (
                "The code prefers the dilution method. Its result depends on the carbon monoxide of the cars: old "
                "values are far too high for cars with a catalyst."
            ),
            "Volume and concentration of the exhaust gas must belong to the same temperature.",
            "Smoke exhaust in a fire is a separate requirement and often larger.",
            "Electric cars set free no carbon monoxide but still need smoke exhaust and air.",
        ),
        sources=(
            JGJ_100,
            GB_50736,
            MEASURES_2009,
        ),
        related=(
            "mechanical/N-3113",
            "mechanical/N-1203",
        ),
        formula=_formula,
    )
)
