"""mechanical/F-1305 — filtration ratio β and efficiency of a filter element."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/F-1305"

ML_BETA = Source(
    title="Understanding filter beta ratios",
    publisher="Machinery Lubrication",
    license_status="method_cited",
    url="https://www.machinerylubrication.com/Articles/Print/564?id=564",
    note="Read for the definition (particles upstream over particles downstream), the efficiency (β - 1)/β with the "
    "example β = 200 and 99.5 %, and the remark that the multi-pass test of ISO 16889 is meant for elements with a "
    "ratio of at least 75. ISO 16889 itself was not read.",
)


def _count(name: str, description: str, symbol: str) -> Param:
    return Param(name, description, unit="1/mL", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


def _formula(v, ctx):
    up, down = v["upstream_count"], v["downstream_count"]
    ways = [v["beta_ratio"] is not None, v["efficiency"] is not None, up is not None and down is not None]
    if sum(ways) != 1:
        raise CalcError(
            "missing_input" if sum(ways) == 0 else "invalid_value",
            f"{CALC_ID}: describe the element in exactly one way: beta_ratio, efficiency, or the particle counts on "
            "both sides.",
            hint="With beta_ratio or efficiency, one particle count may be added to get the other.",
        )
    if ways[0]:
        beta = v["beta_ratio"]
    elif ways[1]:
        beta = 1.0 / (1.0 - v["efficiency"])
    else:
        beta = up / down
        if beta < 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: more particles leave the filter than enter it. No result is returned.",
                hint="Check that the counts of the two sides were not swapped.",
            )
    out = {"filtration_ratio": beta, "separation_efficiency": 1.0 - 1.0 / beta, "passing_share": 1.0 / beta}
    if up is not None:
        out["count_downstream"], out["count_upstream"] = up / beta, up
    elif down is not None:
        out["count_downstream"], out["count_upstream"] = down, down * beta
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Filter beta ratio and filtration efficiency",
        version="1.0.0",
        summary=(
            "Converts between the filtration ratio β of a hydraulic filter element, its efficiency in percent and the "
            "particle counts before and behind the filter, for one particle size."
        ),
        keywords=(
            "beta ratio",
            "filtration ratio",
            "filter efficiency",
            "ISO 16889",
            "beta 200",
            "beta 1000",
            "multi-pass test",
            "particle count",
            "过滤比",
            "β值",
            "过滤效率",
            "过滤精度",
            "颗粒计数",
        ),
        inputs=(
            Param(
                "beta_ratio",
                "Filtration ratio β for the particle size, such as 200 for β_10(c) = 200.",
                symbol="β",
                required=False,
                hard_min=1.0,
            ),
            Param(
                "efficiency",
                "Share of the particles held back, below 1, or in percent with the unit %.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_max=0.999999,
            ),
            _count("upstream_count", "Particles of this size and larger before the filter.", "N_u"),
            _count("downstream_count", "Particles of this size and larger behind the filter.", "N_d"),
        ),
        outputs=(
            Output("filtration_ratio", "Filtration ratio.", "1", "β"),
            Output("separation_efficiency", "Share of the particles held back in one pass.", "1", "η"),
            Output("passing_share", "Share of the particles that pass.", "1", "x_p"),
            Output("count_upstream", "Particles before the filter.", "1/mL", "N_u"),
            Output("count_downstream", "Particles behind the filter after one pass.", "1/mL", "N_d"),
        ),
        formulas=("β = N_u/N_d", "η = (β − 1)/β", "x_p = 1/β"),
        assumptions=("All numbers belong to the same particle size, one pass and a steady flow.",),
        limitations=(
            "The ratio of a real element changes with the pressure drop, flow surges and the dirt it has taken up; the "
            "catalogue value is an average of a test at steady flow.",
            "It says nothing about how clean the oil of a system gets: that also depends on the dirt that comes in.",
        ),
        sources=(ML_BETA,),
        related=("mechanical/F-1306",),
        formula=_formula,
    )
)
