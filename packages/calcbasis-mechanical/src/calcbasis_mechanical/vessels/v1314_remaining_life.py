"""mechanical/V-1314 — corrosion rate, remaining life and inspection interval of a vessel in service."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1314"

API510 = Source(
    title="API 510, Pressure Vessel Inspection Code: In-service Inspection, Rating, Repair, and Alteration, "
    "sections on corrosion rate, remaining life and inspection intervals",
    license_status="method_cited",
    note="Short-term rate = (previous − actual thickness)/time between the two readings; long-term rate = "
    "(initial − actual)/time in service; remaining life = (actual − required thickness)/rate. The internal or "
    "on-stream inspection interval is at most half the remaining life or 10 years, whichever is less; when the "
    "remaining life is under 4 years the interval may be the full remaining life up to 2 years. Restated from "
    "memory; the code was not read, and its edition-specific rules (risk-based intervals, external inspection, "
    "relief devices) are not covered.",
)


def _formula(v, ctx):
    actual, required = v["actual_thickness"], v["required_thickness"]
    if v["previous_thickness"] < actual:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the previous thickness ({v['previous_thickness']:g} mm) is less than the actual thickness "
            f"({actual:g} mm).",
            hint="Readings that grow point to a measurement problem; check the readings and their location.",
        )
    short = (v["previous_thickness"] - actual) / v["years_between_readings"]
    out = {"short_term_rate": short}
    rate = short
    if (v["initial_thickness"] is None) != (v["years_in_service"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: initial_thickness and years_in_service go together.",
            hint="Give both for the long-term rate, or neither.",
        )
    if v["initial_thickness"] is not None:
        long = (v["initial_thickness"] - actual) / v["years_in_service"]
        out["long_term_rate"] = long
        rate = max(short, long)
    out["governing_rate"] = rate
    out["remaining_allowance"] = actual - required
    if actual <= required:
        ctx.warn(
            "below_required_thickness",
            f"The actual thickness ({actual:g} mm) is not above the required thickness ({required:g} mm): no "
            "remaining life. Re-rate, repair or assess fitness for service.",
        )
        out["remaining_life"] = 0.0
        out["inspection_interval"] = 0.0
        return out
    if rate <= 0.0:
        ctx.warn(
            "no_measurable_corrosion",
            "No metal loss between the readings: the remaining life is not limited by corrosion, and the "
            "interval is the 10-year maximum.",
        )
        out["inspection_interval"] = 10.0
        return out
    life = (actual - required) / rate
    out["remaining_life"] = life
    out["inspection_interval"] = min(life, 2.0) if life < 4.0 else min(life / 2.0, 10.0)
    if life < 4.0:
        ctx.warn("short_remaining_life", f"Remaining life {life:.1f} years is under 4 years.")
    return out


def _thickness(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_min=0.0, hard_min_exclusive=True, required=required)


register(
    Calculation(
        id=CALC_ID,
        name="In-service corrosion rate, remaining life and inspection interval",
        version="1.0.0",
        summary=(
            "Short-term and long-term corrosion rate from thickness readings, remaining life down to the "
            "required thickness, and the longest internal or on-stream inspection interval by the half-life and "
            "10-year rule of API 510."
        ),
        keywords=(
            "remaining life",
            "corrosion rate",
            "inspection interval",
            "API 510",
            "thickness measurement",
            "minimum required thickness",
            "剩余寿命",
            "腐蚀速率",
            "检验周期",
            "在役容器",
            "测厚",
        ),
        inputs=(
            _thickness("actual_thickness", "Thickness measured at the latest inspection.", "t_a"),
            _thickness("previous_thickness", "Thickness measured at the previous inspection, same location.", "t_p"),
            Param(
                "years_between_readings",
                "Time between the previous and the latest reading.",
                unit="year",
                symbol="Δτ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _thickness(
                "required_thickness",
                "Minimum required thickness of the component for its design condition, without corrosion "
                "allowance (from the thickness calculation).",
                "t_r",
            ),
            _thickness("initial_thickness", "Thickness when new (optional; for the long-term rate).", "t_0", False),
            Param(
                "years_in_service",
                "Time since the initial thickness applied (needed with it).",
                unit="year",
                symbol="τ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("remaining_life", "Time until the required thickness is reached.", "year", "RL"),
            Output(
                "inspection_interval", "Longest interval to the next internal or on-stream inspection.", "year", "I"
            ),
            Output("governing_rate", "Corrosion rate used (the larger of the two).", "mm/year", "CR"),
            Output("short_term_rate", "Rate between the last two readings.", "mm/year", "CR_s"),
            Output("long_term_rate", "Rate since new (with the initial thickness).", "mm/year", "CR_l"),
            Output("remaining_allowance", "Actual less required thickness.", "mm", "t_a − t_r"),
        ),
        formulas=(
            "CR_s = (t_p − t_a)/Δτ, CR_l = (t_0 − t_a)/τ",
            "RL = (t_a − t_r)/CR",
            "I = min(RL/2, 10 years);  RL < 4 years: I = min(RL, 2 years)",
        ),
        assumptions=(
            "Uniform metal loss at a constant rate; readings at the same location with the same method.",
            "The larger of the short-term and long-term rates governs; the inspector may choose otherwise.",
        ),
        limitations=(
            "No localised corrosion, pitting, cracking or creep damage, which need a fitness-for-service "
            "assessment; no risk-based intervals; national rules may set other intervals.",
        ),
        sources=(API510,),
        related=("mechanical/V-1309", "mechanical/V-1003", "mechanical/V-2002"),
        formula=_formula,
    )
)
