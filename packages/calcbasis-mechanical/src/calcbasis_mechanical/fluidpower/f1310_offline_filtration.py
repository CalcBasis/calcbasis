"""mechanical/F-1310 — time to clean the oil of a tank with an offline filter."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-1310"

DILUTION = Source(
    title="CalcBasis derivation from the particle balance of a mixed tank",
    license_status="own_derivation",
    note="V·dN/dt = q_in − Q·η·N, with the oil in the tank evenly mixed.",
)
ROLL_OFF = Source(
    title="Roll-off cleanliness of hydraulic systems",
    publisher="Machinery Lubrication",
    license_status="method_cited",
    url="https://www.machinerylubrication.com/Articles/Print/447?id=447",
    note="Read for the assumptions: even distribution, a constant β ratio and no new dirt during the cleaning. The "
    "equations on the page are pictures and were not read.",
)
RULE_OF_SEVEN = Source(
    title="The filter cart rule of seven",
    publisher="Power & Motion",
    license_status="method_cited",
    url="https://www.powermotiontech.com/hydraulics-at-work/article/21887252/the-filter-cart-rule-of-seven",
    note="Read for the rule that seven tank volumes equal one pass, and its example: 50 gal at 5 gpm take 70 minutes.",
)


def _formula(v, ctx):
    share = 1.0 - 1.0 / v["beta_ratio"]
    turnover = v["tank_volume"] / v["filter_flow"]  # min
    constant = turnover / share
    out = {"turnover_time": turnover, "seven_passes_time": 7.0 * turnover, "time_constant": constant}
    start = v["start_count"]
    floor = 0.0
    if v["ingression_rate"] is not None:
        floor = v["ingression_rate"] / (share * v["filter_flow"] * 1000.0)  # particles/mL
        out["steady_count"] = floor
    if v["target_count"] is None and v["filter_time"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give target_count, filter_time or both.",
            hint="target_count returns the time, filter_time the particle count that is reached.",
        )
    if v["target_count"] is not None:
        target = v["target_count"]
        if target >= start:
            out["cleaning_time"] = 0.0
        elif target <= floor:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: with the dirt that comes in, the oil settles at {floor:.4g} particles per mL and never "
                f"reaches {target:.4g}. No result is returned.",
                hint="Raise the filter flow, take a finer element, or keep the dirt out.",
            )
        else:
            out["cleaning_time"] = constant * math.log((start - floor) / (target - floor))
    if v["filter_time"] is not None:
        out["count_after_time"] = floor + (start - floor) * math.exp(-v["filter_time"] / constant)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Offline (kidney loop) filtration: time to clean a hydraulic tank",
        version="1.0.0",
        summary=(
            "How long a filter cart or an offline filter has to run until the oil of a tank reaches a wanted particle "
            "count, or how clean the oil is after a given time, with the β ratio of the element and the dirt that "
            "keeps coming in."
        ),
        keywords=(
            "offline filter",
            "kidney loop",
            "filter cart",
            "oil cleaning time",
            "roll-off cleanliness",
            "rule of seven",
            "contamination control",
            "离线过滤",
            "循环过滤",
            "滤油车",
            "净化时间",
            "油液清洁度",
            "旁路过滤",
        ),
        inputs=(
            positive("tank_volume", "Oil in the tank and the system that is mixed with it.", "L", "V"),
            positive("filter_flow", "Flow through the filter.", "L/min", "Q"),
            Param(
                "beta_ratio",
                "Filtration ratio β of the element for the particle size you count; see mechanical/F-1305.",
                symbol="β",
                hard_min=1.0,
                hard_min_exclusive=True,
            ),
            positive("start_count", "Particles of this size and larger at the start.", "1/mL", "N_0"),
            positive("target_count", "Wanted particle count.", "1/mL", "N_t", required=False),
            positive("filter_time", "Running time, to get the count that is reached.", "min", "t", required=False),
            Param(
                "ingression_rate",
                "Particles of this size that come into the oil per minute. Left out means none.",
                unit="1/min",
                symbol="R",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("cleaning_time", "Running time to the wanted particle count.", "min", "t_c"),
            Output("count_after_time", "Particle count after the given time.", "1/mL", "N"),
            Output("steady_count", "Count at which filter and incoming dirt balance.", "1/mL", "N_s"),
            Output("turnover_time", "Time in which one tank volume passes the filter.", "min", "t_V"),
            Output("seven_passes_time", "Time for seven tank volumes, a rule of thumb.", "min", "t_7"),
            Output("time_constant", "Time constant of the cleaning.", "min", "τ", intermediate=True),
        ),
        formulas=(
            "η = 1 − 1/β",
            "t_V = V/Q, t_7 = 7·t_V",
            "τ = V/(Q·η)",
            "N_s = R/(Q·η)",
            "N = N_s + (N_0 − N_s)·e^(−t/τ)",
            "t_c = τ·ln((N_0 − N_s)/(N_t − N_s))",
        ),
        assumptions=(
            "The oil in the tank is always evenly mixed.",
            "The β ratio stays the same, and the filter gives off no dirt.",
        ),
        limitations=(
            "A corner of the tank where the oil does not move takes much longer.",
            "Particles that have settled on the bottom are not counted.",
        ),
        sources=(DILUTION, ROLL_OFF, RULE_OF_SEVEN),
        related=("mechanical/F-1305", "mechanical/F-1306", "mechanical/F-7002"),
        formula=_formula,
    )
)
