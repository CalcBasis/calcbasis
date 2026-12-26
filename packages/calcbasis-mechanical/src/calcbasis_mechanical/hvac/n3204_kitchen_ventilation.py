"""mechanical/N-3204 — ventilation of a commercial kitchen."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736, MEASURES_2009, missing, scope_error

CALC_ID = "mechanical/N-3204"


def _formula(v, ctx):
    long, wide = max(v["hood_length"], v["hood_width"]), min(v["hood_length"], v["hood_width"])
    edge = {"free": 2.0 * (long + wide), "wall": long + 2.0 * wide, "corner": long + wide}[v["position"]]
    by_edge = 1000.0 * edge * v["height"]
    by_face = 3600.0 * v["face_velocity"] * long * wide
    hood = max(by_edge, by_face)
    out = {"hood_flow": hood, "edge_flow": by_edge, "face_flow": by_face}
    total = v["hoods"] * hood
    if v["heat"] > 0.0:
        cold, warm = v["supply_temperature"], v["exhaust_temperature"]
        if cold is None:
            raise missing(CALC_ID, "the heat needs the temperature of the make-up air.", "Give supply_temperature.")
        if warm <= cold:
            raise scope_error(CALC_ID, "the make-up air is not colder than the exhaust air.", "Cool the make-up air.")
        out["heat_flow"] = 3600.0 * v["heat"] / (1.01 * v["density"] * (warm - cold))
        if out["heat_flow"] > total:
            ctx.warn("heat_decides", "The heat of the kitchen needs more air than the hoods.")
        total = max(total, out["heat_flow"])
    inflow = (1.0 - v["makeup_share"]) * total
    out |= {"exhaust_flow": total, "makeup_flow": v["makeup_share"] * total, "inflow": inflow}
    if v["opening_area"] is not None:
        out["opening_velocity"] = inflow / (3600.0 * v["opening_area"])
        if out["opening_velocity"] > 1.0:
            ctx.warn("draught", "Air from the dining room enters faster than 1 m/s: give more make-up air.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Commercial kitchen: hood exhaust, room exhaust and make-up air",
        version="1.0.0",
        summary=(
            "Exhaust air of a kitchen hood from its open edge and its height above the stove and from the "
            "velocity in its face, the air that carries off the heat of the kitchen, and the make-up air that "
            "keeps the kitchen below the pressure of the dining room."
        ),
        keywords=(
            "kitchen hood exhaust",
            "commercial kitchen ventilation",
            "range hood air flow",
            "make-up air kitchen",
            "hood face velocity",
            "厨房排风量",
            "排油烟罩",
            "厨房补风",
            "罩口风速",
            "厨房通风",
        ),
        inputs=(
            Param("hood_length", "Length of the hood.", unit="m", symbol="l_h", hard_min=0.0, hard_min_exclusive=True),
            Param("hood_width", "Width of the hood.", unit="m", symbol="b_h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "position",
                "free: open on four sides. wall: one long side at a wall. corner: one long and one short side at walls.",
                kind="choice",
                choices=("free", "wall", "corner"),
                default="wall",
                default_reason="stoves mostly stand at a wall",
            ),
            Param(
                "height",
                "Height of the edge of the hood above the stove.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
                soft_max=1.0,
                range_reason="at most 1.0 m in the source",
            ),
            Param(
                "face_velocity",
                "Least mean velocity in the face of the hood; 0.5 m/s over stoves, 0.2 m/s in dish washing.",
                unit="m/s",
                symbol="v_f",
                hard_min=0.0,
                hard_max=3.0,
                default=0.5,
                default_reason="value of the source over stoves",
            ),
            Param(
                "hoods",
                "Number of equal hoods.",
                symbol="n_h",
                hard_min=1.0,
                whole=True,
                default=1,
                default_reason="one hood",
            ),
            Param(
                "heat",
                "Sensible heat of the kitchen that is not caught by the hoods or, for the whole kitchen, all of it.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                default=0.0,
                default_reason="not checked",
            ),
            Param(
                "exhaust_temperature",
                "Temperature of the exhaust air; 35 °C in summer and 15 °C in winter in the source.",
                unit="degC",
                symbol="t_p",
                hard_min=0.0,
                hard_max=60.0,
                default=35.0,
                default_reason="summer value of the source",
            ),
            Param(
                "supply_temperature",
                "Temperature of the make-up air.",
                unit="degC",
                symbol="t_j",
                hard_min=-40.0,
                hard_max=45.0,
                required=False,
            ),
            Param(
                "makeup_share",
                "Make-up air as share of the exhaust.",
                symbol="x_s",
                hard_min=0.0,
                hard_max=1.0,
                soft_min=0.8,
                soft_max=0.9,
                range_reason="0.8 to 0.9 in the code",
                default=0.85,
                default_reason="middle of the range of the code",
            ),
            Param(
                "opening_area",
                "Open area of doors and hatches towards the dining room.",
                unit="m**2",
                symbol="A_o",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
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
        ),
        outputs=(
            Output("exhaust_flow", "Exhaust air of the kitchen.", "m**3/h", "L_p"),
            Output("hood_flow", "Exhaust air of one hood.", "m**3/h", "L_1"),
            Output("edge_flow", "Flow of one hood by its open edge.", "m**3/h", "L_e"),
            Output("face_flow", "Flow of one hood by the velocity in its face.", "m**3/h", "L_f"),
            Output("heat_flow", "Air that carries off the heat.", "m**3/h", "L_q"),
            Output("makeup_flow", "Make-up air.", "m**3/h", "L_j"),
            Output("inflow", "Air drawn from the rooms around.", "m**3/h", "L_z"),
            Output("opening_velocity", "Velocity of this air in the openings.", "m/s", "v_o"),
        ),
        formulas=(
            "P_h = 2·(l_h + b_h) (free), l_h + 2·b_h (wall), l_h + b_h (corner)",
            "L_e = 1000·P_h·H",
            "L_f = 3600·v_f·l_h·b_h",
            "L_1 = max(L_e, L_f)",
            "L_q = 3600·Q/[1.01·ρ·(t_p − t_j)]",
            "L_p = max(n_h·L_1, L_q)",
            "L_j = x_s·L_p, L_z = L_p − L_j, v_o = L_z/(3600·A_o)",
        ),
        assumptions=(
            "The long side of the hood stands at the wall.",
            "L_e is in m³/h for lengths in m.",
        ),
        limitations=(
            (
                "Heat, steam and grease differ between cooking methods. The maker of the hood or a kitchen standard "
                "can ask for other flows."
            ),
            "Hoods that blow air along their edge need less exhaust.",
            "Air from the dining room should not enter faster than 1 m/s.",
            (
                "Grease filters, cleaning, fire dampers and the velocity in the duct (8 to 10 m/s in the source) are "
                "not checked."
            ),
        ),
        sources=(
            MEASURES_2009,
            GB_50736,
        ),
        related=(
            "mechanical/Q-6109",
            "mechanical/N-3001",
        ),
        formula=_formula,
    )
)
