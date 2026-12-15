"""mechanical/P-228 — stored energy of a pneumatic pressure test and blast safe distances."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-228"
TNT_ENERGY = 4266920.0  # J per kg of TNT
ENERGY_LIMIT = 271.0e6  # J

PCC2 = Source(
    title="ASME PCC-2, Article 501 (pressure and tightness testing), appendices on stored energy and safe distance",
    license_status="method_cited",
    note="E = (1/(k − 1))·p_at·V·(1 − (p_a/p_at)^((k − 1)/k)) with absolute pressures (2.5·p_at·V·(1 − "
    "(p_a/p_at)^0.286) for air or nitrogen); TNT equivalent = E/4,266,920 J/kg; distance R = R_scaled·TNT^(1/3) "
    "with R_scaled = 20 m/kg^(1/3) as the usual minimum, and 12 and 6 as thresholds of more severe blast "
    "effects. The 271 MJ recommended ceiling and the 8-diameter volume for piping (2022 edition) were "
    "confirmed from a public discussion quoting the standard. On 2026-12-15 the energy formula (PCC-2 eq. "
    "II-2), the TNT constant 4,266,920 J/kg (eq. II-3), R = R_scaled·TNT^(1/3) with R_scaled = 20 m/kg^(1/3) as "
    "the minimum (eq. III-1) and the 8-diameter volume were checked against a piping reference site quoting "
    "the standard (piping-world.com, 'Pneumatic Testing - Safe Distances from Stored Energy Calculations'). "
    "The thresholds 12 and 6 m/kg^(1/3) and their effects are from memory and were not confirmed; the "
    "standard itself was not consulted.",
    url="https://www.piping-world.com/pneumatic-testing-safe-distances-from-stored-energy-calculations",
)


def _formula(v, ctx):
    volume, d = v["volume"], v["inside_diameter"]
    if (volume is None) == (d is None):
        raise CalcError(
            "missing_input" if volume is None else "invalid_value",
            f"{CALC_ID}: give either volume (the whole test volume) or inside_diameter (to use a volume of "
            "8 pipe diameters of length), " + ("neither was given." if volume is None else "not both."),
            hint="For vessels and for a conservative piping figure give the total volume (mechanical/P-231).",
        )
    if volume is None:
        d_m = d * 1e-3
        volume = math.pi / 4.0 * d_m**2 * 8.0 * d_m
    p_a = v["atmospheric_pressure"] * 1e3
    p_at = v["test_pressure"] * 1e3 + p_a
    k = v["heat_capacity_ratio"]
    energy = p_at * volume / (k - 1.0) * (1.0 - (p_a / p_at) ** ((k - 1.0) / k))
    tnt = energy / TNT_ENERGY
    root = tnt ** (1.0 / 3.0)
    if energy > ENERGY_LIMIT:
        ctx.warn(
            "energy_above_recommended_limit",
            f"The stored energy ({energy / 1e6:.0f} MJ) is above 271 MJ, the ceiling ASME PCC-2 recommends for a "
            "pneumatic test. Divide the system into smaller test sections, test hydrostatically, or apply the "
            "additional precautions the standard requires.",
        )
    return {
        "stored_energy": energy / 1e6,
        "tnt_equivalent": tnt,
        "safe_distance": 20.0 * root,
        "distance_scaled_12": 12.0 * root,
        "distance_scaled_6": 6.0 * root,
        "test_volume": volume,
        "absolute_test_pressure": p_at / 1e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic test stored energy and safe distance",
        version="1.0.0",
        summary=(
            "Energy stored in the gas of a pneumatic pressure test, E = (1/(k − 1))·p_at·V·(1 − (p_a/p_at)^((k − "
            "1)/k)), its TNT equivalent (4.27 MJ/kg) and the blast distances R = R_scaled·TNT^(1/3) for scaled "
            "distances of 20, 12 and 6 m/kg^(1/3), following the method of ASME PCC-2 Article 501. The volume is "
            "the whole test volume, or 8 diameters of pipe length when only a pipe size is given."
        ),
        keywords=(
            "pneumatic test stored energy",
            "pneumatic test safe distance",
            "exclusion zone pressure test",
            "TNT equivalent pressure test",
            "ASME PCC-2 Article 501",
            "气压试验储能",
            "气压试验安全距离",
            "试压隔离区",
        ),
        inputs=(
            Param(
                "test_pressure",
                "Pneumatic test pressure, gauge (mechanical/P-227 gives it from the design pressure).",
                unit="kPa",
                symbol="p_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volume",
                "Volume of gas under test: the whole test section for vessels and for a conservative piping "
                "figure. Give this or inside_diameter.",
                unit="m**3",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inside_diameter",
                "Pipe inside diameter; the volume is then taken as 8 diameters of pipe length, the single-failure "
                "volume the 2022 edition of PCC-2 allows for piping. Give this or volume.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_capacity_ratio",
                "Ratio of specific heats k of the test gas.",
                symbol="k",
                default=1.4,
                default_reason="air and nitrogen, the usual test gases; helium is 1.67",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1.7,
            ),
            Param(
                "atmospheric_pressure",
                "Absolute atmospheric pressure at the test site.",
                unit="kPa",
                symbol="p_a",
                default=101.325,
                default_reason="standard atmosphere at sea level",
                hard_min=50.0,
                hard_max=110.0,
            ),
        ),
        outputs=(
            Output("stored_energy", "Energy released by expansion of the gas to atmospheric pressure.", "MJ", "E"),
            Output("tnt_equivalent", "Mass of TNT with the same energy.", "kg"),
            Output(
                "safe_distance",
                "Distance for a scaled distance of 20 m/kg^(1/3), the usual minimum for personnel.",
                "m",
                "R",
            ),
            Output(
                "distance_scaled_12",
                "Distance for a scaled distance of 12 m/kg^(1/3); inside it eardrum rupture is possible.",
                "m",
            ),
            Output(
                "distance_scaled_6",
                "Distance for a scaled distance of 6 m/kg^(1/3); inside it lung damage is possible.",
                "m",
            ),
            Output("test_volume", "Volume used.", "m**3", "V", intermediate=True),
            Output("absolute_test_pressure", "Absolute test pressure.", "kPa", "p_at", intermediate=True),
        ),
        formulas=(
            "E = (1/(k − 1))·p_at·V·(1 − (p_a/p_at)^((k − 1)/k))",
            "TNT = E/(4.26692 MJ/kg)",
            "R = R_scaled·TNT^(1/3)",
            "V = (π/4)·d²·8·d (piping, single failure)",
        ),
        assumptions=(
            "Ideal gas expanding isentropically to atmospheric pressure; all of the energy goes into the blast.",
            "Blast effects only: fragments can travel much further than these distances.",
        ),
        limitations=(
            "The biological effects named for the scaled distances are from memory of the PCC-2 table; use the "
            "standard and the site procedure for the actual exclusion zone, barriers and minimum distances.",
            "Does not cover brittle fracture risk, which governs whether a pneumatic test is acceptable at all.",
            "Liquid-filled (hydrostatic) tests store far less energy; this calculation is for gas only.",
        ),
        sources=(PCC2,),
        related=("mechanical/P-227", "mechanical/P-231", "mechanical/P-401"),
        formula=_formula,
    )
)
