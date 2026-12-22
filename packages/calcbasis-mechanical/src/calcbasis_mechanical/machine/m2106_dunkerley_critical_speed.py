"""mechanical/M-2106 — first critical speed from partial critical speeds by the Dunkerley method."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._vibration import OPERATING_SPEED, compare_speed

CALC_ID = "mechanical/M-2106"

TRACE = Source(
    title="Lower bound of the first natural frequency from the trace of the dynamic matrix (Dunkerley)",
    license_status="own_derivation",
    note="For masses m_i on a shaft with influence numbers α_ij, the sum of 1/ω² over all natural frequencies is "
    "the trace Σ α_ii·m_i. Each term is 1/ω_i² of the shaft with only that mass. Leaving out the higher "
    "frequencies gives 1/ω_1² < Σ 1/ω_i², so the estimate is always on the low side.",
)


def _formula(v, ctx):
    terms = [row["critical_speed"] ** -2 for row in v["parts"]]
    critical = 1.0 / math.sqrt(sum(terms))
    out = {
        "critical_speed": critical,
        "natural_frequency": critical / 60.0,
        "largest_share": max(terms) / sum(terms) * 100.0,
    }
    compare_speed(ctx, out, v["operating_speed"], critical)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Critical speed from partial critical speeds (Dunkerley method)",
        version="1.0.0",
        summary=(
            "Estimate of the first critical speed of a shaft with several masses from the critical speeds the "
            "shaft would have with each mass alone, its own mass being one of them. The estimate is always on the "
            "low side."
        ),
        keywords=(
            "critical speed",
            "Dunkerley",
            "whirling speed",
            "lower bound",
            "multiple disks",
            "combine critical speeds",
            "临界转速",
            "邓克利法",
            "邓柯莱公式",
            "多圆盘轴",
        ),
        inputs=(
            Param(
                "parts",
                "Partial critical speeds, one row per mass: the shaft with only that mass (mechanical/M-2104), and "
                "the bare shaft with its own mass (mechanical/M-2107).",
                kind="table",
                fields=(
                    Param(
                        "critical_speed",
                        "First critical speed with this mass alone.",
                        unit="rpm",
                        symbol="n_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=2,
            ),
            OPERATING_SPEED,
        ),
        outputs=(
            Output("critical_speed", "First critical speed, lower bound.", "rpm", "n_c"),
            Output("speed_ratio", "Operating speed over critical speed.", "1", "n/n_c"),
            Output("natural_frequency", "First natural frequency in bending.", "Hz", "f_1"),
            Output("largest_share", "Share of the part that lowers the critical speed most.", "percent"),
        ),
        formulas=("1/n_c² = Σ 1/n_i²", "f_1 = n_c/60"),
        assumptions=(
            "All parts use the same shaft and bearings.",
            "Undamped bending vibration without gyroscopic effect.",
        ),
        limitations=(
            "The true critical speed is higher, by a few percent when one mass dominates and more when several "
            "masses count alike.",
            "It gives no information on the higher critical speeds.",
            "For a shaft that runs above the first critical speed a lower bound is not on the safe side.",
        ),
        sources=(TRACE,),
        related=("mechanical/M-2104", "mechanical/M-2105", "mechanical/M-2107"),
        formula=_formula,
    )
)
