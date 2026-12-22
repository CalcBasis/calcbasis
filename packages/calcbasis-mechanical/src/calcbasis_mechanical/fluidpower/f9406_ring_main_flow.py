"""mechanical/F-9406 — flow split in a ring main."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._air import GAS_CONSTANT, KELVIN, M_AIR, gauge
from ._oil import ATMOSPHERE, positive
from .f9201_pneumatic_valve_flow import T_REF

CALC_ID = "mechanical/F-9406"

RING_MAIN = Source(
    title="CalcBasis derivation: ring line of one bore with several consumers",
    license_status="own_derivation",
    note="From the feed to the point where both streams meet the pressure loss must be the same on both ways. The loss grows "
    "with the square of the flow; for air, the difference of the squared absolute pressures takes the place of the pressure "
    "loss.",
)


def _formula(v, ctx):
    length = v["ring_length"]
    rows = sorted(v["consumers"], key=lambda row: row["position"])
    if rows[-1]["position"] >= length:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a consumer lies beyond the end of the ring. No result is returned.",
            hint="Measure all positions from the feed in one direction, up to the length of the ring.",
        )
    places = [0.0, *(row["position"] for row in rows), length]
    parts = [b - a for a, b in zip(places, places[1:], strict=False)]
    total = sum(row["flow"] for row in rows)

    def flows(first: float) -> list[float]:
        out = [first]
        for row in rows:
            out.append(out[-1] - row["flow"])
        return out

    def around(first: float) -> float:
        return sum(part * q * abs(q) for part, q in zip(parts, flows(first), strict=True))

    low, high = 0.0, total
    for _ in range(200):
        middle = (low + high) / 2.0
        if around(middle) > 0.0:
            high = middle
        else:
            low = middle
    first = (low + high) / 2.0
    streams = flows(first)
    # the two streams meet at the consumer behind which the flow turns round
    meet = next(i for i, row in enumerate(rows) if streams[i + 1] <= 1e-9 * total or i == len(rows) - 1)
    loss = sum(part * q * abs(q) for part, q in zip(parts[: meet + 1], streams, strict=False))
    single = sum(part * q * q for part, q in zip(parts[:-1], flows(total), strict=False))
    out = {
        "first_arm_flow": first,
        "second_arm_flow": total - first,
        "total_flow": total,
        "meeting_point": rows[meet]["position"],
        "loss_against_open_line": loss / single if single > 0.0 else 1.0,
    }
    wanted = ("bore", "feed_pressure", "friction_factor")
    given = [v[n] is not None for n in wanted]
    if any(given):
        if not all(given):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the pressure needs bore, feed_pressure and friction_factor.",
                hint="Leave all three out when only the flows are wanted.",
            )
        gas = GAS_CONSTANT / M_AIR
        density = 1e5 / (gas * T_REF)  # reference state 1 bar, 20 °C
        patm = v["atmospheric_pressure"]
        # flow in L/min -> kg/s
        square = (density / 6e4) ** 2 * loss
        bore = v["bore"] / 1000.0
        drop2 = 16.0 * v["friction_factor"] * gas * (v["air_temperature"] + KELVIN) * square / (math.pi**2 * bore**5)
        feed = (v["feed_pressure"] + patm) * 1e5
        if drop2 >= feed**2 - (patm * 1e5) ** 2:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the ring cannot carry this flow, the pressure would fall below the atmosphere. No result is "
                "returned.",
                hint="Take a larger bore.",
            )
        lowest = math.sqrt(feed**2 - drop2) / 1e5 - patm
        out["lowest_pressure"] = lowest
        out["pressure_drop"] = v["feed_pressure"] - lowest
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compressed air ring main: flow in both arms and lowest pressure",
        version="1.0.0",
        summary=(
            "How the air splits in a ring main with several consumers, where the two streams meet, how much "
            "smaller the pressure loss is than in a single line of the same bore, and the lowest pressure in the "
            "ring."
        ),
        keywords=(
            "ring main compressed air",
            "ring line flow split",
            "loop pipe air network",
            "lowest pressure ring main",
            "two-way feed",
            "环状管网",
            "环形气管",
            "环网流量分配",
            "压缩空气环网",
            "环管最低压力",
        ),
        inputs=(
            positive("ring_length", "Length of the whole ring, from the feed around and back.", "m", "L"),
            Param(
                "consumers",
                "The consumers, one row each.",
                kind="table",
                fields=(
                    Param(
                        "position",
                        "Way from the feed, all in the same direction.",
                        unit="m",
                        symbol="x_i",
                        hard_min=0.0,
                    ),
                    positive("flow", "Flow of reference air (1 bar, 20 °C).", "L/min", "Q_i"),
                ),
                min_rows=1,
                max_rows=50,
            ),
            positive("bore", "Bore of the ring, to get the pressure.", "mm", "d", required=False),
            gauge("feed_pressure", "Pressure at the feed.", "p_1", required=False),
            positive(
                "friction_factor", "Darcy friction factor of the ring, see mechanical/P-303.", "1", "λ", required=False
            ),
            Param(
                "air_temperature",
                "Temperature of the air.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="reference temperature",
                hard_min=-KELVIN,
                hard_min_exclusive=True,
                soft_min=-40.0,
                soft_max=120.0,
                range_reason="usual limits of compressed air lines; check the unit",
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("first_arm_flow", "Flow that leaves the feed in the direction of the positions.", "L/min", "Q_a"),
            Output("second_arm_flow", "Flow that leaves the feed the other way.", "L/min", "Q_b"),
            Output("meeting_point", "Position where the streams meet and the pressure is lowest.", "m", "x_m"),
            Output("lowest_pressure", "Gauge pressure there.", "bar", "p_min"),
            Output("pressure_drop", "Pressure loss from the feed to there.", "bar", "Δp"),
            Output(
                "loss_against_open_line",
                "Loss in the ring over that of the same ring cut open before the feed.",
                "1",
                "r_L",
            ),
            Output("total_flow", "Flow of all consumers.", "L/min", "Q"),
        ),
        formulas=(
            "q_0 = Q_a, q_i = q_(i−1) − Q_i, Q = Σ Q_i, Q_b = Q − Q_a",
            "Q_a from Σ l_i·q_i·|q_i| = 0 over all sections l_i of the ring",
            "x_m: consumer behind which q_i ≤ 0, S = Σ l_i·q_i² up to there",
            "r_L = S/S_open, with S_open = Σ l_i·q_i² for Q_a = Q up to the last consumer",
            "p_min = √[(p_1 + p_atm)² − 16·λ·R·T·ρ_0²·S/(π²·d⁵)] − p_atm",
            "Δp = p_1 − p_min",
        ),
        assumptions=(
            ("One bore and one friction factor for the whole ring."),
            ("The temperature of the air stays the same, and the consumers draw their flow at the same time."),
        ),
        limitations=(
            ("Fittings, valves and branch lines are not included: add their equivalent lengths to the ring length."),
            ("A ring with cross connections needs a network calculation."),
        ),
        sources=(RING_MAIN,),
        related=(
            "mechanical/P-405",
            "mechanical/P-303",
            "mechanical/F-9201",
            "mechanical/F-9302",
        ),
        formula=_formula,
    )
)
