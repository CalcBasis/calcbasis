"""mechanical/X-7204 — tray for the temperature control."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, scope_error, temperature

CALC_ID = "mechanical/X-7204"


SENSITIVITY = own(
    "Differences between temperature profiles",
    "A control tray must answer strongly and about equally to a change in both directions.",
)


def _formula(v, ctx):
    rows, step = v["trays"], v["step"]
    base = [row["base"] for row in rows]
    pairs = [((row["more"] - row["base"]) / step, (row["base"] - row["less"]) / step) for row in rows]
    small = [min(abs(a), abs(b)) if a * b > 0.0 else 0.0 for a, b in pairs]
    mean = [abs(a + b) / 2.0 for a, b in pairs]
    last = len(rows) - 1
    slopes = [base[min(i + 1, last)] - base[max(i - 1, 0)] for i in range(last + 1)]
    slopes = [k if i in (0, last) else k / 2.0 for i, k in enumerate(slopes)]
    best = small.index(max(small))
    if small[best] <= 0.0:
        raise scope_error(CALC_ID, "no tray answers in the same sense to both changes.", "Take smaller steps.")
    strong = mean.index(max(mean))
    steep = max(range(last + 1), key=lambda i: abs(slopes[i]))
    symmetry = small[best] / max(abs(x) for x in pairs[best])
    if symmetry < 0.5:
        ctx.warn("uneven", "Even the best tray answers unevenly: take a smaller step or use the mean of several trays.")
    return {
        "control_tray": best + 1,
        "control_gain": small[best],
        "symmetry": symmetry,
        "control_temperature": base[best],
        "sensitive_tray": strong + 1,
        "largest_gain": mean[strong],
        "steep_tray": steep + 1,
        "steepest_slope": slopes[steep],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tray for temperature control from three temperature profiles",
        version="1.0.0",
        summary=(
            "Finds the tray whose temperature tells most about the split of a column, from the calculated or "
            "measured temperatures at the normal draw and with a little more and a little less distillate."
        ),
        keywords=(
            "sensitive tray",
            "temperature control tray selection",
            "control tray location",
            "sensitivity analysis distillation tray",
            "灵敏板",
            "灵敏板 位置",
            "温度控制 塔板 选择",
            "灵敏度分析 塔板 温度",
        ),
        inputs=(
            Param(
                "trays",
                "Temperatures from the top down, one row for each tray.",
                kind="table",
                min_rows=3,
                max_rows=200,
                fields=(
                    temperature("base", "Temperature at the normal draw.", "t_i"),
                    temperature("more", "Temperature with more distillate.", "t_i+"),
                    temperature("less", "Temperature with less distillate.", "t_i-"),
                ),
            ),
            Param(
                "step",
                "Change of the distillate over its normal value, the same in both directions.",
                unit="%",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
        ),
        outputs=(
            Output("control_tray", "Tray to control, counted from the top.", "1", "n_C"),
            Output("control_gain", "Smaller of its two responses.", "K", "g_C"),
            Output("symmetry", "Smaller over larger response of this tray.", "1", "r_C"),
            Output("control_temperature", "Its temperature at the normal draw.", "degC", "t_C"),
            Output("sensitive_tray", "Tray with the largest mean response.", "1", "n_S"),
            Output("largest_gain", "Largest mean response.", "K", "g_S"),
            Output("steep_tray", "Tray with the steepest profile.", "1", "n_T"),
            Output("steepest_slope", "Change of the temperature per tray there.", "K", "k_T"),
        ),
        formulas=(
            "a_i = (t_i+ − t_i)/s, b_i = (t_i − t_i−)/s, for 1 % of distillate",
            "g_i = min(|a_i|, |b_i|) if both have the same sign, else 0",
            "n_C: tray with the largest g_i, r_C = g_i/max(|a_i|, |b_i|)",
            "n_S: tray with the largest |a_i + b_i|/2",
            "k_i = (t_(i+1) − t_(i−1))/2, one-sided at the ends",
            "n_T: tray with the largest |k_i|",
        ),
        assumptions=(
            "All three profiles belong to the same feed, pressure and heat input per distillate.",
            "The first of several equal trays is taken.",
        ),
        limitations=(
            "Take small steps, 0.1 to 1 %: with large ones the profile moves past the tray.",
            "Check the choice with a change of the feed as well.",
            "In a vacuum column or with a changing pressure correct the temperature: mechanical/X-7205.",
        ),
        sources=(SENSITIVITY,),
        related=(
            "mechanical/X-2012",
            "mechanical/X-7205",
            "mechanical/X-7206",
        ),
        formula=_formula,
    )
)
