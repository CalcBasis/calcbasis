"""mechanical/P-421 — temperature change of a gas on throttling (Joule-Thomson)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-421"

JOULE_THOMSON = Source(
    title="Isenthalpic throttling with a mean Joule-Thomson coefficient",
    license_status="own_derivation",
    note="Throttling through a valve, orifice or leak is close to isenthalpic, and the temperature change is "
    "the integral of the Joule-Thomson coefficient μ_JT = (∂T/∂p)_h over the pressure drop. With a mean "
    "coefficient over the range, ΔT = μ_JT·Δp. The coefficient is a property of the gas and its state and "
    "must come from property data or an equation of state; the typical figures in the input description "
    "are indicative values from memory, not checked against a table.",
)


def _formula(v, ctx):
    p1, p2 = v["upstream_pressure"], v["downstream_pressure"]
    if p2 >= p1:
        raise CalcError(
            "invalid_value",
            "The downstream pressure must be below the upstream pressure.",
            hint="Throttling lowers the pressure; check the two pressures.",
        )
    dp = (p1 - p2) / 100.0  # bar
    mu = v["joule_thomson_coefficient"]
    t2 = v["upstream_temperature"] - mu * dp
    if t2 < 0.0 and v["upstream_temperature"] >= 0.0:
        ctx.warn(
            "below_freezing",
            f"The gas cools to {t2:.1f} °C. Check for hydrate formation in wet natural gas, ice, and the "
            "minimum design temperature of the downstream piping.",
        )
    if dp > 50.0:
        ctx.warn(
            "large_pressure_drop",
            f"A pressure drop of {dp:.0f} bar is large: the Joule-Thomson coefficient changes over it, so a "
            "single mean value is approximate. Integrate with property data in steps.",
        )
    return {"downstream_temperature": t2, "temperature_change": -mu * dp, "pressure_drop": dp * 100.0}


register(
    Calculation(
        id=CALC_ID,
        name="Joule-Thomson temperature change on throttling",
        version="1.0.0",
        summary=(
            "Temperature of a gas after throttling through a valve, orifice or leak, from the pressure drop "
            "and a mean Joule-Thomson coefficient: T₂ = T₁ − μ_JT·(p₁ − p₂). A positive coefficient (most "
            "gases at ordinary conditions) cools the gas."
        ),
        keywords=(
            "Joule-Thomson",
            "throttling temperature drop",
            "pressure reduction cooling",
            "JT effect natural gas",
            "isenthalpic expansion",
            "节流温降",
            "焦耳-汤姆逊效应",
            "调压降温",
        ),
        inputs=(
            Param(
                "upstream_pressure",
                "Absolute pressure before the throttle.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "downstream_pressure",
                "Absolute pressure after the throttle.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upstream_temperature",
                "Gas temperature before the throttle.",
                unit="degC",
                symbol="T_1",
                hard_min=-200.0,
                hard_max=800.0,
            ),
            Param(
                "joule_thomson_coefficient",
                "Mean Joule-Thomson coefficient over the pressure range, in kelvin per bar. No default: it "
                "depends on gas and state. Indicative figures near ambient temperature and moderate pressure: "
                "natural gas about 0.4 to 0.6, air and nitrogen about 0.2 to 0.25, carbon dioxide about 1; "
                "hydrogen and helium are negative (they warm).",
                unit="K/bar",
                symbol="μ_JT",
                hard_min=-1.0,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("downstream_temperature", "Gas temperature after the throttle.", "degC", "T_2"),
            Output("temperature_change", "T₂ − T₁; negative when the gas cools.", "delta_degC", "ΔT"),
            Output("pressure_drop", "p₁ − p₂.", "kPa", "Δp", intermediate=True),
        ),
        formulas=("ΔT = −μ_JT·(p₁ − p₂)", "T₂ = T₁ + ΔT"),
        assumptions=(
            "Adiabatic throttling with negligible change in kinetic energy, so the enthalpy is unchanged.",
            "A single-phase gas; no condensation of liquids, which would release latent heat.",
            "A constant mean coefficient over the pressure range.",
        ),
        limitations=(
            "The coefficient varies with pressure and temperature and changes sign at the inversion "
            "temperature; for large drops integrate with an equation of state.",
            "Immediately downstream of a valve the gas is fast and its static temperature lower; the result "
            "is the temperature once the velocity has decayed.",
            "Does not predict hydrate, ice or liquid dropout; check those separately.",
        ),
        sources=(JOULE_THOMSON,),
        related=("mechanical/P-401", "mechanical/P-412", "mechanical/P-419"),
        formula=_formula,
    )
)
