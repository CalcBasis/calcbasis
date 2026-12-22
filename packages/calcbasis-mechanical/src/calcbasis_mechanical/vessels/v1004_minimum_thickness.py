"""mechanical/V-1004 — code minimum thickness of shells and heads (ASME VIII-1 UG-16(b), GB/T 150.1 5.3.6.4)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1004"

UG16 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 1, UG-16(b): minimum thickness of "
    "pressure-retaining components",
    license_status="method_cited",
    note="After forming and whatever the formulas give, shells and heads are at least 1.5 mm (1/16 in) thick "
    "exclusive of corrosion allowance; 2.5 mm (3/32 in) for carbon and low-alloy steel in compressed air, steam "
    "or water service; 6 mm (1/4 in) for unfired steam boilers. The rule does not apply to the plates of "
    "plate exchangers, to the inner pipe of double-pipe exchangers or to exchanger tubes and pipes of NPS 6 and "
    "smaller. The code text was not read; the values are restated from memory, and the 1/16 in and 3/32 in "
    "values agree with the description in the Hexagon CodeCalc help page on UG-16(b). On 2026-12-22 the 3/32 in "
    "(2.5 mm) value and the exception for the inner pipe of double-pipe exchangers and for enclosed tubes were "
    "also found quoted from UG-16(b) in an Eng-Tips forum thread; the 1/4 in value for unfired steam boilers "
    "was not found in a readable source.",
)
GB150 = Source(
    title="GB/T 150.1-2024 Pressure vessels, Part 1: General requirements, clause 5.3.6.4 (minimum thickness "
    "after forming; 4.3.7 in the 2011 edition)",
    license_status="method_cited",
    note="Shells of carbon steel and low-alloy steel are at least 3 mm thick after forming, and shells of "
    "high-alloy steel generally at least 2 mm, both exclusive of corrosion allowance. First restated from memory "
    "of the 2011 edition; checked on 2026-12-17 against clause 5.3.6.4 of the 2024 edition, which reads the same. EN 13445-3 is not covered.",
)

MINIMUM = {
    "asme_general": 1.5,
    "asme_air_steam_water_carbon_steel": 2.5,
    "asme_unfired_steam_boiler": 6.0,
    "gb_carbon_low_alloy_steel": 3.0,
    "gb_high_alloy_steel": 2.0,
}


def _formula(v, ctx):
    minimum = MINIMUM[v["rule"]]
    ca = v["corrosion_allowance"]
    out = {"minimum_thickness": minimum, "minimum_with_corrosion": minimum + ca}
    calculated = v["calculated_thickness"]
    governing = minimum
    if calculated is not None:
        governing = max(calculated, minimum)
        if calculated < minimum:
            ctx.warn(
                "code_minimum_governs",
                f"The calculated {calculated:.2f} mm is below the code minimum of {minimum:.1f} mm, which governs.",
            )
    required = governing + ca
    out["required_thickness"] = required
    nominal = v["nominal_thickness"]
    if nominal is not None:
        available = nominal - v["undertolerance"] - v["forming_allowance"]
        out["available_thickness"] = available
        out["thickness_ratio"] = available / required
        if available < required * (1.0 - 1.0e-9):
            ctx.warn(
                "plate_too_thin",
                f"The plate gives {available:.2f} mm after tolerance and forming, less than the {required:.2f} mm "
                "required.",
            )
    return out


def _mm(name: str, text: str, symbol: str, **kw) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_min=0.0, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Minimum thickness of shells and heads (UG-16(b), GB/T 150.1)",
        version="1.0.1",
        summary=(
            "Code minimum thickness of a shell or head after forming, exclusive of corrosion allowance, by ASME "
            "VIII-1 UG-16(b) or GB/T 150.1 clause 5.3.6.4, compared with the calculated thickness and with a chosen "
            "plate."
        ),
        keywords=(
            "minimum thickness",
            "UG-16",
            "minimum wall",
            "thickness after forming",
            "GB/T 150.1",
            "最小厚度",
            "壳体最小厚度",
            "成形后厚度",
        ),
        inputs=(
            Param(
                "rule",
                "Code and service: ASME general, ASME carbon or low-alloy steel in compressed air, steam or water "
                "service, ASME unfired steam boiler, GB carbon or low-alloy steel, GB high-alloy steel.",
                kind="choice",
                choices=tuple(MINIMUM),
            ),
            _mm("corrosion_allowance", "Corrosion allowance.", "c"),
            _mm(
                "calculated_thickness",
                "Thickness required by the design formulas, without corrosion allowance (optional).",
                "t_r",
                required=False,
            ),
            _mm(
                "nominal_thickness",
                "Nominal thickness of the chosen plate (optional).",
                "t_n",
                required=False,
                hard_min_exclusive=True,
            ),
            _mm(
                "undertolerance",
                "Mill under-tolerance of the plate.",
                "c_1",
                default=0.0,
                default_reason="plate ordered so that the under-tolerance needs no deduction",
            ),
            _mm(
                "forming_allowance",
                "Thinning in forming.",
                "c_f",
                default=0.0,
                default_reason="rolled cylinders thin negligibly; enter the thinning for pressed or spun heads",
            ),
        ),
        outputs=(
            Output("required_thickness", "Required thickness after forming, including corrosion allowance.", "mm", "t"),
            Output("thickness_ratio", "Available thickness over the required thickness.", "1", "t_av/t"),
            Output("minimum_thickness", "Code minimum without corrosion allowance.", "mm", "t_min"),
            Output("minimum_with_corrosion", "Code minimum plus corrosion allowance.", "mm", "t_min+c"),
            Output("available_thickness", "Chosen plate after tolerance and forming.", "mm", "t_av"),
        ),
        formulas=(
            "t = max(t_r, t_min) + c",
            "t_av = t_n - c_1 - c_f",
        ),
        assumptions=("The component is a shell or head to which the general minimum applies.",),
        limitations=(
            "Plate exchanger plates, the inner pipe of double-pipe exchangers and exchanger tubes are outside "
            "the ASME minimum.",
            "Stiffness for handling, transport and erection often asks for more than the code minimum; that is "
            "a separate judgement.",
            "EN 13445-3 is not covered.",
        ),
        sources=(UG16, GB150),
        related=("mechanical/V-1003", "mechanical/V-2002", "mechanical/V-4006"),
        formula=_formula,
    )
)
