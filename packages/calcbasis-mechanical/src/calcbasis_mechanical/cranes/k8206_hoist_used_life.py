"""mechanical/K-8206 — used life of a hoist (ISO 12482-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import OLD_ISO, iso, positive

CALC_ID = "mechanical/K-8206"
HOURS = {"M1": 100.0, "M2": 200.0, "M3": 400.0, "M4": 800.0, "M5": 1600.0, "M6": 3200.0, "M7": 6300.0, "M8": 12500.0}


def _formula(v, ctx):
    limit = v["design_hours"]
    if limit is None:
        if v["group"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the design life is missing.",
                hint="Enter group from M1 to M8, or design_hours from the maker.",
            )
        limit = HOURS[v["group"]]
    plain = sum(row["spectrum"] * row["hours"] for row in v["periods"])
    used = sum(row["factor"] * row["spectrum"] * row["hours"] for row in v["periods"])
    left = max(limit - used, 0.0)
    if used >= limit * (1.0 - 1e-9):
        ctx.warn("life_used_up", "The design life is used up. The hoist needs a special assessment before more use.")
    out = {
        "design_life": limit,
        "plain_hours": plain,
        "used_hours": used,
        "used_share": 100.0 * used / limit,
        "left_hours": left,
    }
    if (v["yearly_hours"] is None) != (v["future_spectrum"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: yearly_hours and future_spectrum belong together.",
            hint="Enter both to get the years that are left, or leave both empty.",
        )
    if v["yearly_hours"] is not None:
        out["left_years"] = left / (v["future_factor"] * v["future_spectrum"] * v["yearly_hours"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Used life of a hoist (ISO 12482-1)",
        version="1.0.0",
        summary="Hours at full load that a serial hoist has used so far, from its log of running hours and load spectrum, against the design life of its group, and the years that are left.",
        keywords=(
            "remaining life hoist crane",
            "safe working period hoist general overhaul",
            "ISO 12482-1 design constraint hours",
            "hoist S.W.P. full load hours",
            "电动葫芦 剩余寿命",
            "起重机 安全使用周期 大修",
            "满载小时数 设计寿命",
        ),
        inputs=(
            Param(
                "group",
                "Group of the hoist mechanism by ISO 4301-1, M1 to M8.",
                kind="choice",
                choices=("M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8"),
                required=False,
            ),
            positive(
                "design_hours",
                "Design life in hours at full load from the maker. It replaces the value of the group.",
                "hour",
                "D_m",
                required=False,
            ),
            Param(
                "periods",
                "Periods of use so far.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param(
                        "factor",
                        "Factor for the record: 1 for an instrument that records load and time, 1.2 for a log book with a counter, 1.4 for a log book alone, 1.5 if the use is not known.",
                        symbol="F_i",
                        hard_min=1.0,
                    ),
                    Param(
                        "spectrum",
                        "Load spectrum factor, 1 if every lift is at full load.",
                        symbol="K_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=1.0,
                    ),
                    Param("hours", "Running hours of the hoist.", unit="hour", symbol="t_i", hard_min=0.0),
                ),
            ),
            positive("yearly_hours", "Running hours in a year from now on.", "hour", "t_a", required=False),
            Param(
                "future_spectrum",
                "Load spectrum factor from now on.",
                symbol="K_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "future_factor",
                "Factor for the record from now on.",
                symbol="F_a",
                default=1.4,
                default_reason="log book without a counter",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("used_share", "Used part of the design life.", "percent", "κ"),
            Output("used_hours", "Used hours at full load, with the factors for the record.", "hour", "S"),
            Output("plain_hours", "The same without these factors.", "hour", "S_0"),
            Output("design_life", "Design life in hours at full load.", "hour", "D"),
            Output("left_hours", "Hours at full load that are left.", "hour", "D_r"),
            Output("left_years", "Years that are left with the use from now on.", "1", "Y"),
        ),
        formulas=(
            "D = 100, 200, 400, 800, 1600, 3200, 6300, 12500 h for M1 to M8",
            "F_i = 1 (instrument), 1.2 (log book with counter), 1.4 (log book), 1.5 (not known)",
            "S_0 = Σ(K_i·t_i), S = Σ(F_i·K_i·t_i), κ = S/D",
            "D_r = max(D − S, 0), Y = D_r/(F_a·K_a·t_a)",
        ),
        assumptions=(
            "Hours count only while the hoist motor runs.",
            "The load spectrum factor is the mean of the cube of load over rated load, weighted with time.",
        ),
        limitations=(
            OLD_ISO,
            "ISO 12482-1 gives these numbers for serial hoists. The steel structure of a crane needs its own count of load cycles.",
            "For years without records annex A assumes a spectrum factor of 0.25 and one hour on each of 250 days a year, and for years out of use 0.125 and half an hour.",
            "If nothing is known about a hoist, annex A takes a design life of 50 h and asks for an assessment within 12 months.",
            "A hoist with a log book needs its assessment at the latest 10 years after it went to work, also if hours are left.",
        ),
        sources=(
            iso(
                "12482-1",
                1995,
                "Cranes: Condition monitoring, Part 1: General",
                "IS 14475 (Part 1):1997",
                "is.14475.1.1997",
                "annex A, table A.1",
                "Design life in hours, factors for the kind of record, and rules for hoists without records.",
            ),
        ),
        related=("mechanical/K-1001", "mechanical/K-2208", "mechanical/K-8210"),
        formula=_formula,
    )
)
