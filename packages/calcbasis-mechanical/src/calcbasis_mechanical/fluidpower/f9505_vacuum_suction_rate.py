"""mechanical/F-9505 — suction rate of a vacuum ejector or pump."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._oil import positive
from ._vacuum import CUP_COUNT

CALC_ID = "mechanical/F-9505"

SCHMALZ_GENERATOR = Source(
    title="Vacuum knowledge, system design example: vacuum generator selection",
    publisher="J. Schmalz GmbH",
    license_status="method_cited",
    url="https://www.schmalz.com/en/vacuum-knowledge/the-vacuum-system-and-its-components/"
    "system-design-calculation-example/vacuum-generator-selection",
    note="Read for the suction rate per cup on smooth, tight parts (8.3 L/min up to 60 mm, 16.6 up to 120 mm, 33.3 up "
    "to 215 mm, 66.6 up to 450 mm) and for the example with six cups, 99.6 L/min.",
)
SMC_VACUUM = Source(
    title="Vacuum equipment, model selection",
    publisher="SMC Corporation",
    license_status="method_cited",
    url="https://www.smcworld.com/assets/products/pickup/en-jp/vacuum_device/select/6-4-p0033-vacuum_en.pdf",
    note="Read for the leakage 55.5 × the conductance in dm³/(s·bar), the largest suction flow of 2 to 3 × the "
    "leakage, the mean flow V·60/T_1 + Q_L and T_2 = 3·T_1.",
)
CONDUCTANCE_FACTOR = 55.5


def _rate(diameter: float) -> float:
    # Suction rate in L/min of one cup on a smooth, tight part.
    for limit, rate in ((60.0, 8.3), (120.0, 16.6), (215.0, 33.3)):
        if diameter <= limit:
            return rate
    return 66.6


def _formula(v, ctx):
    count = v["cup_count"]
    tight = count * _rate(v["cup_diameter"])
    leak = 0.0
    if v["leakage_per_cup"] is not None:
        leak += count * v["leakage_per_cup"]
    if v["leakage_conductance"] is not None:
        leak += count * CONDUCTANCE_FACTOR * v["leakage_conductance"]
    out = {"tight_suction_rate": tight, "leakage": leak, "leakage_suction_rate": v["leakage_factor"] * leak}
    need = max(tight, v["leakage_factor"] * leak)
    if v["system_volume"] is not None and v["suction_time"] is not None:
        # suction_time is T₂ = 3·T₁
        mean = 60.0 * v["system_volume"] / (v["suction_time"] / 3.0) + leak
        out["mean_flow_for_time"] = mean
        need = max(need, 2.0 * mean)
    out["suction_rate"] = need
    if leak > tight:
        ctx.warn(
            "leaky_part",
            "The part leaks more than the rate for a tight surface: test the real part, and use cups with a flow "
            "limiter so that one lost cup does not empty all others.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vacuum ejector or pump size: suction rate for tight and leaky parts",
        version="1.0.0",
        summary=(
            "Suction rate a vacuum generator needs for a number of suction cups: the maker's rate per cup for "
            "smooth, tight parts, more for porous parts by their leakage, and more for a short suction time."
        ),
        keywords=(
            "vacuum generator selection",
            "ejector size",
            "vacuum pump suction rate",
            "porous workpiece leakage",
            "suction capacity",
            "真空发生器选型",
            "吸入流量",
            "漏气工件",
            "真空泵抽速",
            "透气工件吸盘",
            "抽气量",
        ),
        inputs=(
            CUP_COUNT,
            Param(
                "cup_diameter",
                "Diameter of a cup.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=450.0,
            ),
            positive(
                "leakage_per_cup",
                "Leakage through the part under one cup, measured as free air.",
                "L/min",
                "Q_L1",
                required=False,
            ),
            positive(
                "leakage_conductance",
                "Conductance of the leak under one cup, in place of a measured flow.",
                "L/(s*bar)",
                "C_L",
                required=False,
            ),
            Param(
                "leakage_factor",
                "Suction rate over the leakage.",
                symbol="k_L",
                required=False,
                default=3.0,
                default_reason="upper end of the 2 to 3 of SMC",
                hard_min=1.0,
            ),
            positive(
                "system_volume", "Volume of cups and tubing, to include the suction time.", "L", "V", required=False
            ),
            positive("suction_time", "Time to reach 95 % of the vacuum.", "s", "T_2", required=False),
        ),
        outputs=(
            Output("suction_rate", "Largest suction flow the generator should have.", "L/min", "Q_max"),
            Output("tight_suction_rate", "Rate for smooth, tight parts.", "L/min", "Q_S"),
            Output("leakage", "Leakage of all cups.", "L/min", "Q_L"),
            Output("leakage_suction_rate", "Rate that the leakage asks for.", "L/min", "Q_1"),
            Output("mean_flow_for_time", "Mean flow for the suction time, leakage included.", "L/min", "Q_t"),
        ),
        formulas=(
            "Q_S = z·Q_Z(d)",
            "Q_L = z·(Q_L1 + 55.5·C_L)",
            "Q_1 = k_L·Q_L",
            "Q_t = 3·V/T_2 + Q_L",
            "Q_max = max(Q_S, Q_1, 2·Q_t)",
        ),
        assumptions=(
            ("The rate per cup Q_Z is 8.3, 16.6, 33.3 or 66.6 L/min for cups up to 60, 120, 215 or 450 mm."),
            ("The mean suction flow of an ejector is about half of its largest one."),
        ),
        limitations=(
            (
                "The suction rate says nothing about the vacuum reached: take the generator's curve and read its "
                "vacuum at the leakage."
            ),
            ("Leakage through real parts varies widely: make a suction trial with the original part."),
        ),
        sources=(
            SCHMALZ_GENERATOR,
            SMC_VACUUM,
        ),
        related=(
            "mechanical/F-9503",
            "mechanical/F-9504",
            "mechanical/F-9502",
            "mechanical/F-9507",
        ),
        formula=_formula,
    )
)
