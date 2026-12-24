"""mechanical/C-8115 — Distance of the natural frequencies of a machine foundation from resonance (IS 2974)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, is2974_1, is2974_4, positive
from ._machine import SCOPE_FREE

CALC_ID = "mechanical/C-8115"


def _formula(v, ctx):
    low = v["lowest_speed"] / 60.0
    high = low if v["highest_speed"] is None else v["highest_speed"] / 60.0
    if high < low:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: highest_speed is below lowest_speed.",
            hint="Give twice the speed of the machine as highest_speed when second order forces act.",
        )
    first = v["rule"] == "is2974_1"
    worst = None
    failed = 0
    for row in v["natural_frequencies"]:
        f = row["frequency"]
        if f <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a natural frequency must be above zero.",
                hint="Give all natural frequencies in Hz.",
            )
        if f > high:
            ratio, use = high / f, (high / f) / (0.4 if first else 0.8)
        elif f < low:
            ratio, use = low / f, (1.5 if first else 1.25) / (low / f)
        else:
            ratio, use = 1.0, math.inf
        failed += use > 1.0 + 1e-9
        distance = abs(math.log(ratio))
        if worst is None or (use, -distance) > worst[0]:
            worst = (use, -distance), f, ratio
    if failed:
        ctx.warn(
            "near_resonance",
            f"{failed} of the natural frequencies lie too close to the exciting frequencies. Change them, or show that the amplitude stays small.",
        )
    return {
        "worst_natural_frequency": worst[1],
        "worst_ratio": worst[2],
        "modes_too_close": float(failed),
        "lowest_exciting_frequency": low,
        "highest_exciting_frequency": high,
        "free_below": low / (1.5 if first else 1.25),
        "free_above": high / (0.4 if first else 0.8),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Distance of the natural frequencies of a machine foundation from resonance (IS 2974)",
        version="1.0.0",
        summary="Comparison of the natural frequencies of a machine foundation with the lowest and highest frequency of the exciting forces, by the rules of IS 2974 Part 1 or Part 4.",
        keywords=(
            "machine foundation",
            "frequency ratio",
            "resonance",
            "natural frequency",
            "high-tuned",
            "low-tuned",
            "动力机器基础",
            "频率比",
            "共振",
            "共振区",
            "固有频率",
            "高调谐",
            "低调谐",
            "避开共振",
            "IS 2974",
        ),
        inputs=(
            Param(
                "natural_frequencies",
                "Natural frequencies of the foundation, one row for each mode.",
                kind="table",
                min_rows=1,
                max_rows=50,
                fields=(Param("frequency", "Natural frequency.", unit="Hz", symbol="f_i", hard_min=0.0),),
            ),
            positive("lowest_speed", "Lowest speed of the machine.", "rpm", "n_1"),
            positive(
                "highest_speed",
                "Highest speed of the exciting forces. For second order forces twice the speed of the machine.",
                "rpm",
                "n_2",
                False,
            ),
            Param(
                "rule",
                "is2974_1: natural frequencies at least 2.5 times the exciting frequency or at most 1/1.5 of it. is2974_4: not within 20 % of the operating speed.",
                kind="choice",
                choices=("is2974_1", "is2974_4"),
                default="is2974_1",
                default_reason="the stricter rule",
            ),
        ),
        outputs=(
            Output("modes_too_close", "Number of natural frequencies that break the rule.", "1", "k"),
            Output("worst_natural_frequency", "Natural frequency that is most critical.", "Hz", "f_w"),
            Output("worst_ratio", "Exciting frequency over this natural frequency.", "1", "r"),
            Output("free_below", "Natural frequencies up to this value are fine.", "Hz", "f_b"),
            Output("free_above", "Natural frequencies from this value on are fine.", "Hz", "f_a"),
            Output("lowest_exciting_frequency", "Lowest exciting frequency.", "Hz", "f_1"),
            Output("highest_exciting_frequency", "Highest exciting frequency.", "Hz", "f_2"),
        ),
        formulas=(
            "f_1 = n_1/60, f_2 = n_2/60",
            "is2974_1: f_i ≤ f_b = f_1/1.5 or f_i ≥ f_a = f_2/0.4",
            "is2974_4: f_i ≤ f_b = f_1/1.25 or f_i ≥ f_a = f_2/0.8",
            "r = f_2/f_w above, f_1/f_w below, 1 inside the range",
        ),
        assumptions=(
            "The text of IS 2974-1 says that the ratio for stiff foundations shall not be less than 0.4. A smaller ratio is further from resonance, so it is read here as not more than 0.4.",
            "For IS 2974-4 the 20 % are taken as a ratio of 0.8 to 1.25 between the exciting and the natural frequency.",
        ),
        limitations=(
            SCOPE_FREE,
            "A mode near resonance may stay when its amplitude is below the limit (IS 2974-1, 5.2). Check it with C-8101 or C-8103.",
            "GB 50040 gives no such ratio for block foundations. It checks the vibration itself.",
        ),
        sources=(
            is2974_1("5.2", "Frequency ratios of high-tuned and low-tuned foundations."),
            is2974_4("5.3", "Distance of 20 percent between natural frequency and speed."),
            gb50040("3.3.6, 5.1.3", "Checks the vibration instead of the frequency."),
        ),
        related=(
            "mechanical/C-8101",
            "mechanical/C-8103",
            "mechanical/C-8102",
            "mechanical/C-8008",
        ),
        formula=_formula,
    )
)
