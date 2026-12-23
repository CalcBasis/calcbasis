"""mechanical/A-7107 — fatigue under varying loads (IS 8147:1976)."""

from __future__ import annotations

from math import log

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, bad, positive
from ._is8147 import IS_NOTE, is8147

CALC_ID = "mechanical/A-7107"


def _formula(v, ctx):
    damage, ignored = 0.0, 0
    lives = []
    for row in v["groups"]:
        stress, first, middle = row["group_stress"], row["stress_first"], row["stress_middle"]
        if first <= middle * (1.0 + EPS):
            raise bad(
                "The stress at 100 000 cycles must be above that at 2 million cycles.",
                "Check stress_first and stress_middle.",
            )
        if row["ignore_stress"] is not None and stress <= row["ignore_stress"] * (1.0 + EPS):
            ignored += 1
            continue
        life = 2.0e6 * 20.0 ** (log(middle / stress) / log(first / middle))
        lives.append(life)
        damage += row["cycles"] / life
    out = {"damage": damage, "ignored_groups": float(ignored)}
    if lives:
        out["shortest_life"] = min(lives)
    if damage > 0.0:
        out["repetitions"] = 1.0 / damage
    if damage > 1.0 + EPS:
        ctx.warn("limit_exceeded", "The sum of the damage is above 1.")
    if len(v["groups"]) < 5:
        ctx.warn(
            "few_groups", "Without clear groups of cycles the code asks for at least five groups of equal stress steps."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue damage of aluminium members under varying loads (IS 8147)",
        version="1.0.0",
        summary=(
            "Damage sum of an aluminium member under groups of stress cycles of different size, with cycle "
            "numbers from the permissible stresses, by IS 8147."
        ),
        keywords=(
            "IS 8147 cumulative damage fatigue",
            "aluminium stress spectrum miner sum",
            "aluminium fatigue variable amplitude permissible cycles",
            "铝合金 印标 疲劳 累积损伤",
            "铝合金 IS 8147 变幅 应力谱",
        ),
        inputs=(
            Param(
                "groups",
                "Groups of stress cycles.",
                kind="table",
                symbol="i",
                min_rows=1,
                max_rows=60,
                fields=(
                    positive("cycles", "Number of cycles in the life.", "1", "n_i"),
                    positive("group_stress", "Largest stress of the cycle, as a positive number.", "MPa", "f_i"),
                    positive(
                        "stress_first",
                        "Permissible maximum stress at 100 000 cycles for the class and stress ratio.",
                        "MPa",
                        "p_A",
                    ),
                    positive("stress_middle", "Permissible maximum stress at 2 million cycles.", "MPa", "p_C"),
                    positive(
                        "ignore_stress",
                        (
                            "Permissible stress of class 9 at 100 million cycles for the same stress ratio; smaller cycles "
                            "do not count."
                        ),
                        "MPa",
                        "p_0",
                        required=False,
                    ),
                ),
            ),
        ),
        outputs=(
            Output("damage", "Sum of the damage; at most 1.", "1", "D"),
            Output("repetitions", "How many times the member can bear all groups.", "1", "m"),
            Output("shortest_life", "Smallest permissible number of cycles of a group.", "1", "N_min"),
            Output("ignored_groups", "Groups with stresses too small to count.", "1", "n_0"),
        ),
        formulas=(
            "log N_i = log 20·(log p_C − log f_i)/(log p_A − log p_C) + log(2·10⁶)",
            "D = Σ(n_i/N_i) ≤ 1",
            "m = 1/D",
            "f_i ≤ p_0: the group does not count",
        ),
        assumptions=("The stresses are principal stresses with all secondary stresses.",),
        limitations=(
            IS_NOTE,
            (
                "The code uses this formula below 10⁵ and above 10⁸ cycles and reads its curves between. The "
                "formula is used here for all, so results between can differ a little from the curves."
            ),
            "Read the permissible stresses for your class from tables 39 to 47 of the code.",
        ),
        sources=(is8147("10.3.3", "Non-uniform load fluctuations."),),
        related=(
            "mechanical/A-7106",
            "mechanical/A-7002",
            "mechanical/A-7108",
        ),
        formula=_formula,
    )
)
