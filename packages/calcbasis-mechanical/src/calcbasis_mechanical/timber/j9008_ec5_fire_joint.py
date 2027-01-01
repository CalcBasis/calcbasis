"""mechanical/J-9008 — timber joints in fire (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_FIRE_SCOPE, en1995_fire, scope_error, wrong

CALC_ID = "mechanical/J-9008"


# Table 6.3: parameter k in 1/min and longest period in min, without and with steel plates
_DECAY = {
    "nail": ((0.08, 20.0), (0.08, 20.0)),
    "screw": ((0.08, 20.0), (0.08, 20.0)),
    "bolt": ((0.065, 30.0), (0.085, 30.0)),
    "dowel": ((0.04, 40.0), (0.085, 30.0)),
    "connector": ((0.065, 30.0), (0.065, 30.0)),
}
_LEAST = {"nail": 2.8, "screw": 3.5}  # Table 6.1, least diameters


def _formula(v, ctx):
    kind, wood, plates = v["fastener"], v["side"] == "wood", v["plates"] == "steel"
    if not wood and not plates:
        raise wrong(CALC_ID, "steel on the outside means that the joint has steel plates.", "Set plates to steel.")
    size, side, need = v["diameter"], v["side_thickness"], v["required_time"]
    simple = 0.0
    if wood and not plates and (size >= _LEAST[kind] if kind in _LEAST else side >= 45.0):
        simple = 20.0 if kind == "dowel" else 15.0
    decay, longest = _DECAY[kind][1 if plates else 0]
    least = max(50.0, 50.0 + 1.25 * (size - 12.0)) if kind in ("bolt", "dowel") else 0.0
    if kind in ("bolt", "dowel") and size < 12.0:
        raise scope_error(CALC_ID, "the rules for bolts and dowels start at 12 mm.", "Take a thicker fastener.")
    cold = (1.15 if wood else 1.05) * v["capacity"] / v["safety_factor"]
    share = v["force"] / cold
    loaded = min(max(-math.log(share), 0.0) / decay, longest)
    if side < least * (1.0 - 1e-9):
        loaded = 0.0
        ctx.warn("thin_side", f"The outer timber is below {least:.0f} mm, so the reduced load method does not hold.")
    best = max(simple if share <= 1.0 else 0.0, loaded)
    left = math.exp(-decay * need)
    if best < need * (1.0 - 1e-9):
        ctx.warn("overloaded", "The bare joint does not reach the required time. Add timber or a cover.")
    if need > longest:
        ctx.warn("long_time", "The required time is beyond the tests behind the capacity left. Do not use that value.")
    extra = 0.0
    if need > best:
        extra = 1.5 * v["charring_rate"] * (need - best)
        if need > 30.0 and kind != "bolt":
            ctx.warn("above_30", "Extra timber alone counts for up to 30 minutes. Beyond that cover the fasteners too.")
    return {
        "simple_time": simple,
        "decay": decay,
        "load_time": loaded,
        "time_limit": longest,
        "fire_resistance": best,
        "conversion_factor": left,
        "fire_capacity": left * cold,
        "least_side": least,
        "extra_timber": extra,
        "cover_panel": max(need - 0.5 * best, 0.0),
        "cover_gypsum_f": max(need - 1.2 * best, 0.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber joints in fire (Eurocode 5)",
        version="1.0.0",
        summary="Fire resistance of joints with nails, screws, bolts, dowels or connectors, the capacity left after a given time, and the extra timber or boards they need.",
        keywords=(
            "fire resistance of connections",
            "dowel joint in fire",
            "bolted joint",
            "reduced load method",
            "boards over bolts",
            "连接抗火",
            "销连接",
            "螺栓连接",
            "耐火时间",
            "Eurocode 5",
            "EN 1995-1-2",
            "timber",
            "fire",
            "木结构",
            "抗火",
        ),
        inputs=(
            Param(
                "fastener",
                "nail, screw, bolt or dowel; connector: rings and plates of EN 912.",
                kind="choice",
                choices=("nail", "screw", "bolt", "dowel", "connector"),
            ),
            Param(
                "side",
                "Members on the outside: wood, or steel plates.",
                kind="choice",
                choices=("wood", "steel"),
                required=False,
                default="wood",
                default_reason="timber to timber, or plates inside",
            ),
            Param(
                "plates",
                "steel: the joint has steel plates inside or outside. none: wood to wood.",
                kind="choice",
                choices=("none", "steel"),
                required=False,
                default="none",
                default_reason="wood to wood",
            ),
            Param(
                "diameter",
                "Diameter of the fastener.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "side_thickness",
                "Thickness of the outer timber.",
                unit="mm",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "required_time",
                "Required fire resistance.",
                unit="min",
                symbol="t_req",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "capacity",
                "Characteristic capacity of the joint in the cold.",
                unit="kN",
                symbol="F_v,Rk",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "force", "Design force in the fire.", unit="kN", symbol="F_d,fi", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "charring_rate",
                "Notional charring rate in mm per minute, for example 0.7 for glulam and 0.8 for solid softwood.",
                unit="mm/min",
                symbol="β_n",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
                default=0.8,
                default_reason="solid softwood",
            ),
            Param(
                "safety_factor",
                "Partial factor in fire.",
                symbol="γ_M,fi",
                hard_min=1.0,
                required=False,
                default=1.0,
                default_reason="recommended",
            ),
        ),
        outputs=(
            Output(
                "simple_time", "Fire resistance by the simplified rules, 0 where they do not apply.", "min", "t_d,fi"
            ),
            Output("decay", "Parameter k of the reduced load method.", "1/min", "k"),
            Output("load_time", "Fire resistance by the reduced load method.", "min", "t_r"),
            Output("time_limit", "Longest time for which that method holds.", "min", "t_max"),
            Output("fire_resistance", "Larger of the two times.", "min", "t_fi"),
            Output("conversion_factor", "Share of the capacity left at the required time.", "1", "η"),
            Output("fire_capacity", "Design capacity at the required time.", "kN", "F_R,fi"),
            Output(
                "least_side",
                "Least thickness of the outer timber for bolts and dowels in the reduced load method.",
                "mm",
                "t_1,min",
            ),
            Output(
                "extra_timber",
                "Extra thickness, width and end distance to reach the required time, 0 if none is needed.",
                "mm",
                "a_fi",
            ),
            Output(
                "cover_panel",
                "Time to charring that a cover of wood panel or gypsum board A or H must give.",
                "min",
                "t_ch,1",
            ),
            Output("cover_gypsum_f", "The same for gypsum board F.", "min", "t_ch,2"),
        ),
        formulas=(
            "t_d,fi = 15 min; 20 min for dowels (Table 6.1)",
            "t_r = -ln(F_d,fi·γ_M,fi/(k_fi·F_v,Rk))/k ≤ t_max",
            "F_R,fi = η·k_fi·F_v,Rk/γ_M,fi, η = exp(-k·t_req), k_fi = 1.15 (wood), 1.05 (steel sides)",
            "t_1,min = max(50 mm, 50 mm + 1.25·(d - 12 mm))",
            "a_fi = β_n·1.5·(t_req - t_d,fi)",
            "t_ch ≥ t_req - 0.5·t_fi (panels, A, H), t_req - 1.2·t_fi (F)",
        ),
        assumptions=(
            "Standard fire curve, a symmetrical joint, and spacings, end and edge distances that meet EN 1995-1-1.",
            "With dowels there is one bolt for every four of them, and they stick out by at most 5 mm; otherwise choose bolt.",
        ),
        limitations=(
            EC5_FIRE_SCOPE,
            "Extra timber helps nails, screws and dowels whose heads do not stick out. Bolt heads need a cover of the same thickness.",
            "Steel plates inside the timber must also be wide enough or have covered edges (6.2.1.3), and plates outside need a check to EN 1993-1-2.",
            "The extra timber takes the factor 1.5 for the heat along the fastener. For nails and screws the reduced load method allows it without that factor.",
            "The gypsum board F must stay in place for the whole time, the other covers until charring starts.",
        ),
        sources=(en1995_fire("6.2.1, 6.2.2, Tables 2.1, 6.1 and 6.3", "Equations 6.1 to 6.7."),),
        related=(
            "mechanical/J-9012",
            "mechanical/J-9005",
            "mechanical/J-9007",
            "mechanical/J-7206",
        ),
        formula=_formula,
    )
)
