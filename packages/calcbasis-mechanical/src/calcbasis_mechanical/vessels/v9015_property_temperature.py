"""mechanical/V-9015 — temperatures at which to take fluid properties, and the viscosity correction."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9015"

REFERENCE_TEMPERATURES = Source(
    title="Sieder, E. N. and Tate, G. E., Heat transfer and pressure drop of liquids in tubes, Ind. Eng. Chem. "
    "28 (1936), 1429-1435; Kern, D. Q., Process Heat Transfer, 1950, chapter 5 (caloric temperature)",
    license_status="method_cited",
    note="Properties are taken at the mean bulk temperature of the stream, and the change of viscosity towards the "
    "wall is allowed for by (μ/μ_w)^0.14 on the film coefficient (Sieder and Tate). For friction the same "
    "ratio is used with the exponent −0.14 in turbulent flow and −0.25 in laminar flow (Kern). Kern's caloric "
    "temperature is counted from the cold end of the stream, T_c = T_low + F_c·(T_high − T_low), whether the "
    "stream is cooled or heated, with the caloric fraction F_c read from his chart; the chart is not "
    "reproduced and F_c is an input. This form was checked on 2026-12-22 against published solutions of the "
    "examples in his book (FOSSEE textbook companion, examples 5.6, 11.1 and 11.2). The film temperature is "
    "the mean of bulk and wall temperatures. The viscosity exponents are restated from memory; neither source "
    "was read.",
)


def _formula(v, ctx):
    t_in, t_out = v["inlet_temperature"], v["outlet_temperature"]
    mean = (t_in + t_out) / 2.0
    out = {"mean_bulk_temperature": mean}
    fc = v["caloric_fraction"]
    if fc is not None:
        low, high = min(t_in, t_out), max(t_in, t_out)
        out["caloric_temperature"] = low + fc * (high - low)
    wall = v["wall_temperature"]
    if wall is not None:
        out["film_temperature"] = (mean + wall) / 2.0
    mu, mu_w = v["bulk_viscosity"], v["wall_viscosity"]
    if (mu is None) != (mu_w is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give both viscosities or neither.",
            hint="bulk_viscosity at the bulk temperature and wall_viscosity at the wall temperature.",
        )
    if mu is not None:
        ratio = mu / mu_w
        out["viscosity_ratio"] = ratio
        out["heat_transfer_correction"] = ratio**0.14
        out["friction_correction_turbulent"] = ratio**-0.14
        out["friction_correction_laminar"] = ratio**-0.25
        if not 0.004 <= ratio <= 10.0:
            ctx.warn(
                "viscosity_ratio_outside_data",
                f"μ/μ_w = {ratio:.3g} is outside the range usually quoted for the correction (about 0.004 to 10).",
            )
    return out


def _temp(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit="degC", symbol=symbol, required=required, hard_min=-273.15, hard_max=2000.0)


def _viscosity(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mPa*s", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Property reference temperatures and viscosity correction",
        version="1.1.0",
        summary=(
            "Temperatures at which fluid properties are evaluated for an exchanger stream (mean bulk, film and "
            "Kern's caloric temperature) and the wall viscosity correction factors for the film coefficient "
            "and the friction factor."
        ),
        keywords=(
            "caloric temperature",
            "film temperature",
            "bulk temperature",
            "viscosity correction",
            "Sieder-Tate",
            "wall viscosity",
            "定性温度",
            "膜温",
            "粘度修正",
            "壁温粘度",
            "平均温度",
        ),
        inputs=(
            _temp("inlet_temperature", "Stream inlet temperature.", "T_in"),
            _temp("outlet_temperature", "Stream outlet temperature.", "T_out"),
            _temp(
                "wall_temperature",
                "Tube wall temperature on this stream's side (optional; mechanical/V-9012).",
                "T_w",
                False,
            ),
            Param(
                "caloric_fraction",
                "Kern's caloric fraction F_c from his chart, counted from the colder end of the stream (optional; "
                "0.5 gives the mean temperature).",
                unit="1",
                symbol="F_c",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            _viscosity("bulk_viscosity", "Viscosity at the bulk temperature (optional, with the wall one).", "μ"),
            _viscosity("wall_viscosity", "Viscosity at the wall temperature (optional, with the bulk one).", "μ_w"),
        ),
        outputs=(
            Output("mean_bulk_temperature", "Mean of inlet and outlet.", "degC", "T_m"),
            Output("film_temperature", "Mean of bulk and wall (with the wall temperature).", "degC", "T_f"),
            Output(
                "caloric_temperature",
                "Kern's caloric temperature (with F_c), from the colder end of the stream.",
                "degC",
                "T_c",
            ),
            Output("heat_transfer_correction", "Factor on the film coefficient.", "1", "φ_h"),
            Output("friction_correction_turbulent", "Factor on the friction factor, turbulent.", "1", "φ_f,t"),
            Output("friction_correction_laminar", "Factor on the friction factor, laminar.", "1", "φ_f,l"),
            Output("viscosity_ratio", "Bulk over wall viscosity.", "1", "μ/μ_w", intermediate=True),
        ),
        formulas=(
            "T_m = (T_in + T_out)/2, T_f = (T_m + T_w)/2, T_c = T_low + F_c·(T_high − T_low)",
            "φ_h = (μ/μ_w)^0.14",
            "φ_f = (μ/μ_w)^−0.14 (turbulent), (μ/μ_w)^−0.25 (laminar)",
        ),
        assumptions=("Liquids; for gases the viscosity correction is usually left out.",),
        limitations=(
            "The correlations in mechanical/V-9102, V-9201 and V-9601 already apply the correction to the film "
            "coefficient; do not apply it twice.",
            "Where the overall coefficient varies strongly along the exchanger, divide it into zones "
            "(mechanical/V-9014) instead of using one reference temperature.",
        ),
        sources=(REFERENCE_TEMPERATURES,),
        related=("mechanical/V-9102", "mechanical/V-9012", "mechanical/V-9014", "mechanical/V-9103"),
        formula=_formula,
    )
)
