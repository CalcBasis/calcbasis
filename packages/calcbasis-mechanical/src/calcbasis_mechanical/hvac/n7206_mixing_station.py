"""mechanical/N-7206 — a mixing station on a heating circuit."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-7206"


def _formula(v, ctx):
    primary, supply, back = v["primary_temperature"], v["secondary_supply"], v["secondary_return"]
    if supply <= back:
        raise CalcError(
            "out_of_scope",
            "The circuit is not fed warmer than it comes back.",
            hint="Give a secondary return below the secondary supply.",
        )
    if primary <= supply:
        raise CalcError(
            "out_of_scope",
            "The hot side is not warmer than the circuit is to be fed, so mixing cannot reach that temperature.",
            hint="Mixing can only lower the temperature; give a primary temperature above the secondary supply.",
        )
    ratio = (primary - supply) / (supply - back)
    secondary = v["load"] / (1.163 * (supply - back))
    first = secondary / (1.0 + ratio)
    mixed = secondary - first
    if ratio > 10.0:
        ctx.warn(
            "large_ratio",
            "More than ten parts are mixed back for one drawn from the hot side, which leaves the valve of the hot side very small.",
        )
    return {
        "mixing_ratio": ratio,
        "mixed_share": mixed / secondary,
        "secondary_flow": secondary,
        "primary_flow": first,
        "recirculated_flow": mixed,
        "pump_flow": secondary if v["pump"] == "secondary" else mixed,
        "primary_difference": primary - back,
        "secondary_difference": supply - back,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mixing station: the mixing ratio, the flows of both sides and the pump",
        version="1.0.0",
        summary=(
            "Mixing station that brings hot water from a network or a boiler down to the temperature a floor "
            "heating or a low temperature circuit wants: the mixing ratio from the three temperatures, the flow "
            "of the circuit from its load, the flow drawn from the hot side, the water that is mixed back, and "
            "what the mixing pump has to move."
        ),
        keywords=(
            "mixing station",
            "mixing ratio",
            "injection circuit",
            "mixing pump flow",
            "floor heating mixing",
            "混水装置",
            "混合比",
            "混水泵",
            "混水比",
            "二次侧流量",
        ),
        inputs=(
            Param("load", "Heat the circuit carries.", unit="kW", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "primary_temperature",
                "Temperature of the water coming from the hot side.",
                unit="degC",
                symbol="t_1",
                hard_min=20.0,
                hard_max=150.0,
            ),
            Param(
                "secondary_supply",
                "Temperature the circuit is to be fed at.",
                unit="degC",
                symbol="t_2",
                hard_min=10.0,
                hard_max=100.0,
            ),
            Param(
                "secondary_return",
                "Temperature coming back from the circuit.",
                unit="degC",
                symbol="t_3",
                hard_min=5.0,
                hard_max=95.0,
            ),
            Param(
                "pump",
                "secondary: the pump moves the whole flow of the circuit. mixing_only: it moves only the water that is mixed back.",
                kind="choice",
                choices=("secondary", "mixing_only"),
                default="secondary",
                default_reason="the usual arrangement of a floor heating station",
            ),
        ),
        outputs=(
            Output("mixing_ratio", "Water mixed back for every part drawn from the hot side.", "1", "u"),
            Output("mixed_share", "Share of the circuit flow that is mixed back.", "1", "x_u"),
            Output("secondary_flow", "Water the circuit carries.", "m**3/h", "G_2"),
            Output("primary_flow", "Water drawn from the hot side.", "m**3/h", "G_1"),
            Output("recirculated_flow", "Water mixed back from the return of the circuit.", "m**3/h", "G_u"),
            Output("pump_flow", "Water the mixing pump has to move.", "m**3/h", "G_p"),
            Output("primary_difference", "Difference the hot side works at.", "K", "Δt_1"),
            Output("secondary_difference", "Difference the circuit works at.", "K", "Δt_2"),
        ),
        formulas=(
            "u = (t_1 − t_2)/(t_2 − t_3)",
            "G_2 = Q/[1.163·(t_2 − t_3)]",
            "G_1 = G_2/(1 + u)",
            "G_u = G_2 − G_1 = u·G_1",
        ),
        assumptions=(
            "The mixing is adiabatic: the two streams only mix, and the station itself loses nothing.",
            (
                "Water has 1000 kg/m³ and 4.1868 kJ/(kg·K), and the specific heat is the same on both sides of the "
                "mixing point."
            ),
            "The whole flow of the circuit passes the mixing point.",
        ),
        limitations=(
            (
                "The temperature the circuit is fed at has to lie between its return and the hot side. Where it does "
                "not, the station cannot do it by mixing."
            ),
            (
                "The heat the hot side gives up is the heat of the circuit, so the hot side works at a larger "
                "difference and a smaller flow. A hot side that has to keep a set return temperature may need a "
                "different arrangement."
            ),
            (
                "The head of the mixing pump follows from the circuit it serves, not from the mixing. Work it out "
                "with the pipe calculations."
            ),
            (
                "A two port valve on the hot side and a three port valve in the mixing point behave differently at "
                "part load; this is the design point only."
            ),
        ),
        sources=(
            own(
                "Balance of a mixing point",
                "The two streams mix adiabatically, so the mixing ratio follows from the three temperatures and the flows from the heat. No empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/N-7201",
            "mechanical/N-7202",
            "mechanical/N-7001",
            "mechanical/N-7111",
        ),
        formula=_formula,
    )
)
