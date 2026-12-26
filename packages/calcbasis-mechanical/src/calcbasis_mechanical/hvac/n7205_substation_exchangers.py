"""mechanical/N-7205 — heat exchangers of a substation."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_EXCHANGER

CALC_ID = "mechanical/N-7205"


def _formula(v, ctx):
    system = v["system"]
    bands = {"heating": (1.10, 1.15), "cooling": (1.05, 1.10), "heat_pump": (1.15, 1.25)}
    low, high = bands[system]
    factor = v["factor"]
    if factor is None:
        factor = low
    elif factor < low or factor > high:
        ctx.warn("factor_outside", "The factor is outside the band that table 8.11.3 gives for this kind of system.")
    number = int(v["number"])
    if number < 2:
        ctx.warn("one_exchanger", "Clause 8.11.3 asks for at least two exchangers in a system that runs all year.")
    if number > 4:
        ctx.warn("many_exchangers", "Clause 8.11.3 sets four exchangers as the most.")
    total = factor * v["design_load"]
    shared = total / number
    shares = {"severe_cold": 0.70, "cold": 0.65, "other": 0.0}
    required_share = shares[v["climate"]] if system == "heating" else 0.0
    required = shared
    if required_share > 0.0 and number > 1:
        required = max(shared, required_share * v["design_load"] / (number - 1))
    out = {
        "factor_used": factor,
        "total_capacity": total,
        "unit_capacity": shared,
        "required_unit": required,
        "remaining_capacity": (number - 1) * required,
        "remaining_share": (number - 1) * required / v["design_load"],
    }
    if required_share > 0.0:
        out["required_share"] = required_share
    if v["temperature_difference"] is not None:
        out["water_flow"] = v["design_load"] / (1.163 * v["temperature_difference"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat exchangers of a substation: the factor on the load, the number and what is left when one stops",
        version="1.0.0",
        summary=(
            "Choosing the heat exchangers of a substation after clause 8.11.3 of GB 50736: the design load raised "
            "by the factor that belongs to the kind of system, shared over two to four exchangers, and the check "
            "that the ones left over still carry enough heat when one of them stops."
        ),
        keywords=(
            "heat exchanger of a substation",
            "added factor of table 8.11.3",
            "number of heat exchangers",
            "one exchanger out of service",
            "district heating substation",
            "换热站",
            "换热器选型",
            "附加系数",
            "台数",
            "一台停运",
        ),
        inputs=(
            Param(
                "design_load",
                "Design heat load of the system the exchangers serve.",
                unit="kW",
                symbol="Q_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "system",
                "heating: heating or hot water from a heat network. cooling: chilled water. heat_pump: the water side of a water source heat pump.",
                kind="choice",
                choices=("heating", "cooling", "heat_pump"),
                default="heating",
                default_reason="a substation of a heat network",
            ),
            Param(
                "factor",
                "Factor put on the design load. Table 8.11.3 gives 1.1 to 1.15 for heating, 1.05 to 1.1 for cooling and 1.15 to 1.25 for a water source heat pump. Left out, the lower end of the band is used.",
                unit="1",
                symbol="k",
                hard_min=1.0,
                hard_max=1.5,
                required=False,
            ),
            Param(
                "number",
                "Number of exchangers. Clause 8.11.3 asks for at least two and at most four.",
                symbol="n",
                hard_min=1.0,
                hard_max=6.0,
                whole=True,
                default=2.0,
                default_reason="the least the clause allows",
            ),
            Param(
                "climate",
                "severe_cold: 70 % of the heat has to be left. cold: 65 %. other: no share is set, so only the capacity is reported.",
                kind="choice",
                choices=("severe_cold", "cold", "other"),
                default="cold",
                default_reason="the zone the clause names first",
            ),
            Param(
                "temperature_difference",
                "Difference between the supply and the return on the side that is served, to report the water flow.",
                unit="K",
                symbol="Δt",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                required=False,
            ),
        ),
        outputs=(
            Output("factor_used", "Factor the capacity was worked out with.", "1", "k"),
            Output("total_capacity", "Capacity all of the exchangers together have to have.", "kW", "Q"),
            Output("unit_capacity", "Capacity of one exchanger when the total is shared evenly.", "kW", "Q_i"),
            Output("required_unit", "Capacity one exchanger has to have so that both rules hold.", "kW", "Q_r"),
            Output("remaining_capacity", "Heat the others carry when one of them stops.", "kW", "Q_n"),
            Output("remaining_share", "That heat over the design load.", "1", "x"),
            Output("required_share", "Share the code asks for in this climate.", "1", "x_0"),
            Output("water_flow", "Water the exchangers carry on the side that is served.", "m**3/h", "G"),
        ),
        formulas=(
            "Q = k·Q_0, with k from table 8.11.3",
            "Q_i = Q/n",
            "Q_r = max(Q/n, x_0·Q_0/(n − 1)) for a heating system",
            "Q_n = (n − 1)·Q_r",
            "G = Q_0/[1.163·Δt]",
        ),
        assumptions=(
            "The exchangers are all of the same size.",
            (
                "The factor stands for the working point drifting away from the one the exchanger was chosen at: "
                "fouling, a water temperature that moves, a flow that is not what was planned."
            ),
            "Water has 1000 kg/m³ and 4.1868 kJ/(kg·K), which make 1.163 Wh/(kg·K).",
        ),
        limitations=(
            (
                "The share that has to be left is for heating. Clause 8.11.3 does not ask it of a cooling system, "
                "because cooling is not about safety."
            ),
            (
                "Where the rule about one exchanger stopping already makes the exchangers larger than the factor "
                "does, the explanation says the factor is not put on top of it, which is how the capacity is worked "
                "out here."
            ),
            (
                "The factor is a band. The lower end belongs to a system whose working point is known well; the upper "
                "end to one where the water quality or the water temperature is not."
            ),
            (
                "What the exchanger itself has to be, its area and its plates, follows from the temperatures and the "
                "fouling. Use mechanical/V-9501 and the exchanger calculations for that."
            ),
        ),
        sources=(GB_50736_EXCHANGER,),
        related=(
            "mechanical/N-7201",
            "mechanical/N-7202",
            "mechanical/N-7110",
            "mechanical/V-9501",
        ),
        formula=_formula,
    )
)
