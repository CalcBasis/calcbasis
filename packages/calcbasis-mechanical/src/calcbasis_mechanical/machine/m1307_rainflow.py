"""mechanical/M-1307 — rainflow counting of a load history."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-1307"
LOOPS = Source(
    title="Closed stress-strain loops of a load history",
    license_status="own_derivation",
    note="A swing closes a loop of the material when both neighbouring swings are at least as large. Closed loops are taken out one after the "
    "other, and the swings next to them join. In a history that repeats, read from its highest point, every swing belongs to a loop; in a "
    "single history the swings that are left over count as half cycles. Damage is added up linearly (Miner).",
)


def _turns(values: list[float]) -> list[float]:
    """Only the points where the direction changes."""
    turns: list[float] = []
    for value in values:
        if turns and value == turns[-1]:
            continue
        if len(turns) > 1 and (turns[-1] - turns[-2]) * (value - turns[-1]) > 0.0:
            turns[-1] = value
        else:
            turns.append(value)
    return turns


def _count(points: list[float]) -> tuple[list[tuple[float, float]], list[float]]:
    """(closed loops as (range, mean), points left over)."""
    loops, stack = [], []
    for point in points:
        stack.append(point)
        while len(stack) > 3:
            a, b, c, d = stack[-4:]
            if abs(b - c) > min(abs(a - b), abs(c - d)):
                break
            loops.append((abs(b - c), (b + c) / 2.0))
            del stack[-3:-1]
    return loops, stack


def _formula(v, ctx):
    values = [row["value"] for row in v["history"]]
    repeating = v["use"] == "repeating"
    if repeating:
        top = values.index(max(values))
        values = values[top:] + values[: top + 1]
    turns = _turns(values)
    if len(turns) < 2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the load history does not change.",
            hint="Give at least two different values, one after the other as in time.",
        )
    loops, rest = _count(turns)
    cycles = [(size, mean, 1.0) for size, mean in loops]
    if repeating:
        # what is left rises to and falls from the highest point: pairs of equal swings
        while len(rest) > 2:
            low = min(range(len(rest) - 1), key=lambda i: abs(rest[i + 1] - rest[i]))
            cycles.append((abs(rest[low + 1] - rest[low]), (rest[low] + rest[low + 1]) / 2.0, 1.0))
            rest = _turns(rest[:low] + rest[low + 2 :]) if 0 < low < len(rest) - 2 else rest[:1]
    else:
        cycles += [(abs(b - a), (a + b) / 2.0, 0.5) for a, b in zip(rest, rest[1:], strict=False)]
    total = sum(n for *_, n in cycles)
    k, m = v["life_exponent"], v["mean_sensitivity"]
    amplitudes = [(max(size / 2.0 + m * mean, 0.0), n) for size, mean, n in cycles]
    largest = max(cycles, key=lambda c: c[0])
    peak = max(a for a, _ in amplitudes)
    if peak <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: with this mean_sensitivity the compression takes away all of the damage.",
            hint="Give a smaller mean_sensitivity, 0 leaves the mean stress out.",
        )
    share = sum(n * (a / peak) ** k for a, n in amplitudes)
    out = {
        "cycles": total,
        "largest_range": largest[0],
        "largest_range_mean": largest[1],
        "smallest_range": min(size for size, *_ in cycles),
        "turning_points": float(len(turns) - (1 if repeating else 0)),
        "peak_amplitude": peak,
        "equivalent_amplitude": peak * (share / total) ** (1.0 / k),
        "peak_cycles": share,
    }
    if v["reference_amplitude"] is not None or v["reference_cycles"] is not None:
        need(CALC_ID, v, "the damage", "reference_amplitude", "reference_cycles")
        damage = share * (peak / v["reference_amplitude"]) ** k / v["reference_cycles"]
        out["damage"] = damage
        out["repeats"] = 1.0 / damage
        if damage >= 1.0:
            ctx.warn("fails_in_one_pass", "The part does not survive the history even once.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rainflow counting of a load history",
        version="1.0.0",
        summary="Cycles hidden in an irregular stress history, their ranges and means, the equivalent constant amplitude and the damage of one pass.",
        keywords=(
            "rainflow counting",
            "cycle counting",
            "load history fatigue",
            "irregular loading",
            "service load damage",
            "hysteresis loops counting",
            "雨流计数",
            "雨流法",
            "循环计数",
            "随机载荷疲劳",
            "载荷历程",
        ),
        inputs=(
            Param(
                "history",
                "Stress over time, one value after the other. Points between the turning points do no harm.",
                kind="table",
                min_rows=2,
                max_rows=1000,
                fields=(
                    Param("value", "Stress at this moment, tension positive.", unit="MPa", symbol="σ_j", required=True),
                ),
            ),
            positive("life_exponent", "Slope exponent of the S-N curve, N ~ σ_a^(−k).", None, "k", hard_max=30.0),
            Param(
                "mean_sensitivity",
                "Share of the mean stress that is added to the amplitude.",
                symbol="M",
                default=0.0,
                default_reason="mean stress left out",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "use",
                "repeating: the history runs again and again, every swing closes; single: it runs once, open swings count as half cycles.",
                kind="choice",
                choices=("repeating", "single"),
                default="repeating",
                default_reason="history of a machine that repeats its work",
            ),
            optional("reference_amplitude", "A stress amplitude on the S-N curve for zero mean stress.", "MPa", "σ_A"),
            optional("reference_cycles", "Number of cycles at this amplitude.", None, "N_A"),
        ),
        outputs=(
            Output("cycles", "Cycles in one pass of the history.", "1", "n"),
            Output("largest_range", "Range of the largest cycle.", "MPa", "Δ σ"),
            Output("largest_range_mean", "Mean stress of the largest cycle.", "MPa", "σ_m"),
            Output("smallest_range", "Range of the smallest cycle.", "MPa", "Δ σ_min"),
            Output("turning_points", "Turning points of the history.", "1", "z"),
            Output("peak_amplitude", "Largest amplitude, brought to zero mean stress.", "MPa", "σ_a1"),
            Output(
                "equivalent_amplitude", "Constant amplitude that does the same damage in as many cycles.", "MPa", "σ_eq"
            ),
            Output("peak_cycles", "Cycles of the largest amplitude that do the same damage.", "1", "n_1"),
            Output("damage", "Damage sum of one pass.", "1", "D"),
            Output("repeats", "Passes until the damage sum is 1.", "1", "L"),
        ),
        formulas=(
            "swing b–c between a–b and c–d is a cycle if |b − c| ≤ min(|a − b|, |c − d|)",
            "Δσ_i = |b − c|, σ_mi = (b + c)/2, n_i = 1, or 1/2 for an open swing",
            "σ_ai = max(Δσ_i/2 + M·σ_mi, 0), σ_a1 = max σ_ai",
            "n = Σ n_i, n_1 = Σ n_i·(σ_ai/σ_a1)^k, σ_eq = σ_a1·(n_1/n)^(1/k)",
            "D = Σ n_i·(σ_ai/σ_A)^k/N_A, L = 1/D",
        ),
        assumptions=(
            "Damage adds up linearly, and small cycles do harm along the same S-N line as large ones (no endurance limit).",
            "The order of the cycles does not matter.",
        ),
        limitations=(
            "The counting follows the closed-loop rule; the text of ASTM E1049 was not read, and its treatment of open ends can differ.",
            "Real damage sums at failure are often far from 1; use a margin.",
            "Stress in one direction only. For several stresses that change out of step the counting does not hold.",
        ),
        sources=(LOOPS,),
        related=("mechanical/M-1306", "mechanical/M-1308", "mechanical/M-1304"),
        formula=_formula,
    )
)
