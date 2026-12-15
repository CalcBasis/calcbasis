"""mechanical/P-239 — corrosion rate and remaining life of a pipe from thickness measurements."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-239"

API570 = Source(
    title="API 570, 'Piping Inspection Code: In-service Inspection, Rating, Repair, and Alteration of Piping "
    "Systems' — corrosion rate and remaining life",
    license_status="method_cited",
    note="Remaining life = (t_actual − t_required)/corrosion rate, with a long-term rate from the initial "
    "thickness and a short-term rate from the previous measurement. Written from memory of the code's "
    "definitions; the code was not read. Its inspection-interval limits by piping class are not reproduced: "
    "half the remaining life is returned, and the code's maximum interval must be applied by the user.",
)


def _rate(earlier, years, name_thickness, name_years, actual):
    if (earlier is None) != (years is None):
        raise CalcError(
            "missing_input",
            f"{name_thickness} and {name_years} must be given together.",
            hint="Give both the earlier thickness and the time since it was measured.",
        )
    if earlier is None:
        return None
    return (earlier - actual) / years


def _formula(v, ctx):
    actual, required = v["actual_thickness"], v["required_thickness"]
    long_term = _rate(
        v["initial_thickness"], v["years_since_initial"], "initial_thickness", "years_since_initial", actual
    )
    short_term = _rate(
        v["previous_thickness"], v["years_since_previous"], "previous_thickness", "years_since_previous", actual
    )
    given = v["corrosion_rate"]
    rates = [r for r in (long_term, short_term, given) if r is not None]
    if not rates:
        raise CalcError(
            "missing_input",
            "Give a corrosion_rate, or an earlier thickness with the time since it was measured.",
            hint="Use initial_thickness with years_since_initial, previous_thickness with years_since_previous, "
            "or both.",
        )
    out = {"corrosion_allowance_remaining": actual - required}
    if long_term is not None:
        out["long_term_rate"] = long_term
    if short_term is not None:
        out["short_term_rate"] = short_term
    if any(r < 0.0 for r in rates):
        ctx.warn(
            "thickness_increased",
            "A measurement is thicker than an earlier one, which gives a negative rate. Check the readings and "
            "measurement locations; negative rates are ignored.",
        )
    rate = max(rates)
    out["governing_rate"] = max(rate, 0.0)
    if actual <= required:
        ctx.warn(
            "below_required_thickness",
            f"The actual thickness ({actual:g} mm) is not above the required thickness ({required:g} mm): there "
            "is no remaining life. Repair, replace, re-rate or carry out a fitness-for-service assessment.",
        )
        out["remaining_life"] = 0.0
        out["half_remaining_life"] = 0.0
        return out
    if rate <= 0.0:
        ctx.warn(
            "no_measurable_corrosion",
            "No metal loss is indicated, so the remaining life is not limited by corrosion and is not returned. "
            "The inspection interval is then set by the code's maximum.",
        )
        return out
    life = (actual - required) / rate
    out["remaining_life"] = life
    out["half_remaining_life"] = life / 2.0
    if long_term is not None and short_term is not None and long_term > 0.0 and short_term > 2.0 * long_term:
        ctx.warn(
            "corrosion_accelerating",
            f"The short-term rate ({short_term:.3f} mm/year) is more than twice the long-term rate "
            f"({long_term:.3f} mm/year). Look for a change in service or a local mechanism before relying on "
            "the remaining life.",
        )
    return out


def _thickness(name, description, symbol, **kw):
    return Param(name, description, unit="mm", symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kw)


def _years(name, description, symbol):
    return Param(name, description, unit="year", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Corrosion rate and remaining life of piping",
        version="1.0.0",
        summary=(
            "Long-term and short-term corrosion rates from thickness measurements, and the remaining life "
            "(t_actual − t_required)/rate of a pipe with the governing (higher) rate, with half the remaining "
            "life as the basis for the next inspection date."
        ),
        keywords=(
            "remaining life piping",
            "corrosion rate calculation",
            "API 570 remaining life",
            "minimum required thickness",
            "thickness monitoring",
            "管道剩余寿命",
            "腐蚀速率",
            "最小要求壁厚",
        ),
        inputs=(
            _thickness("actual_thickness", "Thickness measured at the most recent inspection.", "t_act"),
            _thickness(
                "required_thickness",
                "Minimum required thickness at that location: the larger of the pressure design thickness "
                "(mechanical/P-201, without corrosion allowance) and the structural minimum of the owner.",
                "t_req",
            ),
            _thickness(
                "initial_thickness",
                "Thickness at installation, or at the start of the present corrosion environment. Optional, "
                "with years_since_initial, for the long-term rate.",
                "t_init",
                required=False,
            ),
            _years("years_since_initial", "Time between the initial and the most recent measurement.", "Δt_LT"),
            _thickness(
                "previous_thickness",
                "Thickness at the previous inspection. Optional, with years_since_previous, for the short-term rate.",
                "t_prev",
                required=False,
            ),
            _years("years_since_previous", "Time between the previous and the most recent measurement.", "Δt_ST"),
            Param(
                "corrosion_rate",
                "A corrosion rate set in another way (similar service, published data, probes). Optional; if "
                "given with measurements, the highest rate governs.",
                unit="mm/year",
                symbol="CR",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("remaining_life", "Time until the required thickness is reached.", "year", "RL"),
            Output("half_remaining_life", "Half the remaining life.", "year", "RL/2"),
            Output("governing_rate", "Corrosion rate used.", "mm/year", "CR_gov"),
            Output("long_term_rate", "Rate since the initial measurement.", "mm/year", "CR_LT"),
            Output("short_term_rate", "Rate since the previous measurement.", "mm/year", "CR_ST"),
            Output("corrosion_allowance_remaining", "Actual minus required thickness.", "mm", "t_act − t_req"),
        ),
        formulas=(
            "CR_LT = (t_init − t_act)/Δt_LT",
            "CR_ST = (t_prev − t_act)/Δt_ST",
            "RL = (t_act − t_req)/CR_gov,   CR_gov = max(CR_LT, CR_ST, CR)",
        ),
        assumptions=(
            "Metal loss is general and continues at a constant rate.",
            "All measurements are at the same location and are corrected for temperature and coatings.",
            "The higher of the available rates is used, which is the cautious choice; the inspector may select "
            "the rate that best reflects current conditions.",
        ),
        limitations=(
            "Not for pitting, cracking, erosion at one spot or corrosion under insulation, where one reading "
            "does not represent the component.",
            "The next inspection is due at the lesser of half the remaining life and the maximum interval the "
            "inspection code gives for the piping class; that maximum is not included here.",
            "Measurement error matters when the loss between readings is small: a 0.1 mm error over one year "
            "is a 0.1 mm/year error in the rate.",
        ),
        sources=(API570,),
        related=("mechanical/P-201", "mechanical/P-202", "mechanical/P-208"),
        formula=_formula,
    )
)
