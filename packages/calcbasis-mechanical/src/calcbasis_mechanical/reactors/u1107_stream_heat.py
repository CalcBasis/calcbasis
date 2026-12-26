"""mechanical/U-1107 — heat to warm or cool the streams of a reactor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, missing, nonnegative, own, positive, temperature

CALC_ID = "mechanical/U-1107"


def _formula(v, ctx):
    heats = []
    for r in v["streams"]:
        rise = r["end"] - r["start"]
        latent = r["phase_share"] * r["latent_heat"]
        heats.append(r["mass_flow"] * (r["specific_heat"] * rise + (latent if rise >= 0.0 else -latent)) / 3600.0)
        if r["phase_share"] > 0.0 and r["latent_heat"] == 0.0:
            raise missing(CALC_ID, "a stream that changes phase needs its heat of evaporation.", "Give latent_heat.")
    heating, cooling = sum(q for q in heats if q > 0.0), -sum(q for q in heats if q < 0.0)
    out = {
        "heating": heating,
        "cooling": cooling,
        "net": heating - cooling - v["reaction_heat"],
        "first_stream": heats[0],
    }
    if heating > 0.0:
        out["covered_share"] = min(1.0, cooling / heating)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat to warm the feed and cool the products of a reactor",
        version="1.0.0",
        summary=(
            "Heat that each stream around a reactor takes up or gives off between two temperatures, with "
            "evaporation or condensation, the sums for heating and cooling, and the balance with the heat of the "
            "reaction."
        ),
        keywords=(
            "sensible heat of feed",
            "preheat duty",
            "product cooling duty",
            "reactor heat balance streams",
            "feed preheating",
            "进料预热",
            "产物冷却",
            "显热",
            "进出料热量",
            "反应器热负荷",
        ),
        inputs=(
            Param(
                "streams",
                "Streams, one row for each stretch of temperature.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    positive("mass_flow", "Mass flow.", "kg/h", "m_i"),
                    positive("specific_heat", "Mean specific heat capacity over the stretch.", "kJ/(kg*K)", "c_i"),
                    temperature("start", "Temperature at the start.", "t_1"),
                    temperature("end", "Temperature at the end.", "t_2"),
                    fraction(
                        "phase_share",
                        "Share that evaporates if the stream is warmed, or condenses if it is cooled.",
                        "x_i",
                        required=False,
                        default=0.0,
                        default_reason="no change of phase",
                    ),
                    nonnegative(
                        "latent_heat",
                        "Heat of evaporation.",
                        "kJ/kg",
                        "h_i",
                        required=False,
                        default=0.0,
                        default_reason="no change of phase",
                    ),
                ),
            ),
            Param(
                "reaction_heat",
                "Heat that the reaction releases; negative if it takes up heat.",
                unit="kW",
                symbol="Q_r",
                required=False,
                default=0.0,
                default_reason="streams only",
                hard_min=-1e7,
                hard_max=1e7,
            ),
        ),
        outputs=(
            Output("heating", "Heat for all streams that are warmed.", "kW", "Q_h"),
            Output("cooling", "Heat given off by all streams that are cooled.", "kW", "Q_c"),
            Output("net", "Heat to supply from outside, with the reaction; negative: heat to remove.", "kW", "Q_n"),
            Output("first_stream", "Heat of the first stream, positive if it takes up heat.", "kW", "Q_1"),
            Output(
                "covered_share",
                "Share of the heating that the cooling streams could cover at most, by their heat alone.",
                "1",
                "f_c",
            ),
        ),
        formulas=(
            "Q_i = m_i·[c_i·(t_2 − t_1) ± x_i·h_i]/3600, + if t_2 ≥ t_1",
            "Q_h = Σ Q_i (Q_i > 0), Q_c = −Σ Q_i (Q_i < 0)",
            "Q_n = Q_h − Q_c − Q_r, f_c = min(1, Q_c/Q_h)",
        ),
        assumptions=("Constant heat capacity in each row and constant pressure.",),
        limitations=(
            (
                "Whether the products can really warm the feed depends on their temperatures as well: that takes a "
                "heat exchanger calculation."
            ),
            "Split a stream into rows if its heat capacity changes much.",
        ),
        sources=(
            own(
                "Heat balance of the streams",
                "Sensible and latent heat of the streams added up; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-5001",
            "mechanical/U-1105",
            "mechanical/U-1101",
        ),
        formula=_formula,
    )
)
