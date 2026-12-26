"""mechanical/N-8309 — SCOP of the cold source."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50189_COLD, GRAVITY, scope_error

CALC_ID = "mechanical/N-8309"


def _formula(v, ctx):
    capacity = sum(c["number"] * c["capacity"] for c in v["chillers"])
    chillers = sum(c["number"] * c["power"] for c in v["chillers"])
    pumps = sum(
        p["number"] * 1000.0 * GRAVITY * p["flow"] * p["head"] / (3.6e6 * p["efficiency"]) for p in v["pumps"] or ()
    )
    towers = sum(t["number"] * t["fan_power"] for t in v["towers"] or ())
    if capacity / chillers > 30.0:
        raise scope_error(CALC_ID, "the chillers need too little power.", "Check the units of capacity and power.")
    if (pumps > 0.0) != (towers > 0.0):
        ctx.warn("incomplete", "A water-cooled plant has cooling water pumps and towers. One of them is missing.")
    total = chillers + pumps + towers
    out = {
        "scop": capacity / total,
        "capacity": capacity,
        "power": total,
        "chiller_cop": capacity / chillers,
        "pump_power": pumps,
        "tower_power": towers,
        "auxiliary_share": (pumps + towers) / total,
    }
    if v["required_scop"] is not None:
        out["utilization"] = v["required_scop"] * total / capacity
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("scop_below_limit", "The plant is below the value asked for.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="System coefficient of refrigeration performance (SCOP) of a chiller plant (GB 50189-2015)",
        version="1.0.0",
        summary=(
            "Refrigeration capacity of a chiller plant over the electric power of its chillers, cooling water "
            "pumps and cooling towers at rated conditions, as defined in GB 50189-2015."
        ),
        keywords=(
            "SCOP",
            "chiller plant efficiency",
            "system coefficient of refrigeration performance",
            "kW per ton of plant",
            "cooling water pump power",
            "cooling tower fan power",
            "电冷源综合制冷性能系数",
            "冷源系统能效",
            "冷却水泵耗电",
            "冷却塔风机功率",
            "冷水机房能效",
        ),
        inputs=(
            Param(
                "chillers",
                "Chillers that run at design load, one row for each kind.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    Param("number", "Number of these chillers.", symbol="n_i", hard_min=1.0, hard_max=50.0, whole=True),
                    Param(
                        "capacity",
                        "Rated refrigeration capacity of one chiller.",
                        unit="kW",
                        symbol="Q_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "power",
                        "Rated electric power of one chiller; for an air-cooled one with its fans.",
                        unit="kW",
                        symbol="P_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "pumps",
                "Cooling water pumps that run, one row for each kind.",
                kind="table",
                min_rows=1,
                max_rows=20,
                required=False,
                fields=(
                    Param("number", "Number of these pumps.", symbol="n_p", hard_min=1.0, hard_max=50.0, whole=True),
                    Param(
                        "flow",
                        "Design flow of one pump.",
                        unit="m**3/h",
                        symbol="G_p",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "head",
                        "Design head of the pump.",
                        unit="m",
                        symbol="H_p",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "efficiency",
                        "Efficiency of pump, motor and drive together.",
                        symbol="η_p",
                        hard_min=0.1,
                        hard_max=1.0,
                    ),
                ),
            ),
            Param(
                "towers",
                "Cooling towers that run, one row for each kind.",
                kind="table",
                min_rows=1,
                max_rows=20,
                required=False,
                fields=(
                    Param("number", "Number of these towers.", symbol="n_t", hard_min=1.0, hard_max=100.0, whole=True),
                    Param(
                        "fan_power",
                        "Electric power of the fans of one tower.",
                        unit="kW",
                        symbol="P_t",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "required_scop",
                "Least value of the code for this type, size and climate zone.",
                symbol="SCOP_r",
                hard_min=0.1,
                hard_max=30.0,
                required=False,
            ),
        ),
        outputs=(
            Output("scop", "System coefficient of refrigeration performance.", "1", "SCOP"),
            Output("capacity", "Refrigeration capacity.", "kW", "Q_c"),
            Output("power", "Electric power of the cold source.", "kW", "E_e"),
            Output("chiller_cop", "Coefficient of performance of the chillers alone.", "1", "COP"),
            Output("pump_power", "Electric power of the cooling water pumps.", "kW", "E_p"),
            Output("tower_power", "Electric power of the tower fans.", "kW", "E_t"),
            Output("auxiliary_share", "Share of pumps and towers in the power.", "1", "s_x"),
            Output("utilization", "Value asked for over the value reached.", "1", "u"),
        ),
        formulas=(
            "Q_c = Σ n_i·Q_i",
            "E_p = Σ n_p·ρ·g·G_p·H_p/(3.6·10^6·η_p), ρ = 1000 kg/m³",
            "E_t = Σ n_t·P_t",
            "E_e = Σ n_i·P_i + E_p + E_t",
            "SCOP = Q_c/E_e",
            "COP = Q_c/Σ n_i·P_i",
            "s_x = (E_p + E_t)/E_e",
            "u = SCOP_r/SCOP",
        ),
        assumptions=(
            ("All values are for rated conditions. A tower is rated at 28 °C wet bulb with water from 37 to 32 °C."),
            "Pumps and towers are those that run together with the chillers, without stand-by units.",
        ),
        limitations=(
            "Chilled water pumps do not count: the code limits them by the ratio of mechanical/N-7113.",
            (
                "The definition is not meant for plants that reach the ground, river or lake water through a heat "
                "exchanger."
            ),
            (
                "The limits of the code depend on type, size and climate zone, weighted by capacity for a mixed "
                "plant. They are not given here."
            ),
            "A high value at rated conditions does not prove a low use of energy over the year.",
        ),
        sources=(GB_50189_COLD,),
        related=(
            "mechanical/N-8301",
            "mechanical/N-7113",
            "mechanical/N-8310",
        ),
        formula=_formula,
    )
)
