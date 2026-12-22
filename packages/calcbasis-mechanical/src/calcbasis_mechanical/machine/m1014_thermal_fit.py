"""mechanical/M-1014 — clearance or interference of a fit at operating temperature."""

from __future__ import annotations

from calcbasis import Calculation, Check, Output, Param, Source, register

from .m1003_fit_limits import NOMINAL_SIZE, fit_type

CALC_ID = "mechanical/M-1014"

EXPANSION = Source(
    title="Linear thermal expansion of two mating cylinders",
    license_status="public_domain",
    note="Each diameter grows by D·α·(t − t_ref); the clearance changes by the difference. Elementary.",
)
REFERENCE = Source(
    title="ISO 286-1:1988, ISO system of limits and fits - Part 1",
    publisher="ISO; read as the identical Indian Standard IS 919 (Part 1):1993",
    license_status="method_cited",
    section="7 (reference temperature)",
    url="https://law.resource.org/pub/in/bis/S01/is.919.1.1993.pdf",
    note="Dimensions of the ISO system of limits and fits are given at 20 °C, as laid down in ISO 1.",
)

_ALPHA = {
    "unit": "1/K",
    "hard_min": 0.0,
    "hard_max": 3e-4,
    "soft_min": 1e-6,
    "soft_max": 4e-5,
    "range_reason": "metals lie between about 1e-6 and 4e-5 1/K, plastics up to about 2e-4 1/K",
}


def _formula(v, ctx):
    d, ref = v["nominal_size"], v["reference_temperature"]
    hole = d * v["hole_expansion_coefficient"] * (v["hole_temperature"] - ref)
    shaft = d * v["shaft_expansion_coefficient"] * (v["shaft_temperature"] - ref)
    change = hole - shaft
    largest, smallest = v["max_clearance"] + change, v["min_clearance"] + change
    before, after = fit_type(v["min_clearance"], v["max_clearance"]), fit_type(smallest, largest)
    if after != before:
        names = {1.0: "a clearance fit", 2.0: "a transition fit", 3.0: "an interference fit"}
        ctx.warn(
            "fit_type_changes",
            f"At the reference temperature this is {names[before]}; at operating temperature it is {names[after]}.",
        )
    return {
        "max_clearance_operating": largest,
        "min_clearance_operating": smallest,
        "clearance_change": change,
        "fit_type_operating": after,
        "hole_growth": hole,
        "shaft_growth": shaft,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fit at operating temperature: change of clearance or interference",
        version="1.0.0",
        summary=(
            "Clearance or interference of a hole and shaft at operating temperature from the values at 20 °C, "
            "the expansion coefficients of the two materials and their temperatures. Shows whether a running "
            "fit seizes or a press fit loosens when the parts warm up or cool down."
        ),
        keywords=(
            "thermal expansion of a fit",
            "clearance at temperature",
            "interference loss",
            "dissimilar materials",
            "aluminium housing",
            "ISO 1 reference temperature",
            "温度对配合的影响",
            "热膨胀",
            "工作温度间隙",
            "过盈量损失",
            "异种材料配合",
        ),
        inputs=(
            NOMINAL_SIZE,
            Param(
                "max_clearance",
                "Largest clearance at the reference temperature; enter an interference as a negative value.",
                unit="mm",
                symbol="S_max",
            ),
            Param(
                "min_clearance",
                "Smallest clearance at the reference temperature; enter an interference as a negative value.",
                unit="mm",
                symbol="S_min",
            ),
            Param(
                "hole_expansion_coefficient",
                "Mean linear expansion coefficient of the part with the hole.",
                symbol="α_h",
                **_ALPHA,
            ),
            Param(
                "shaft_expansion_coefficient",
                "Mean linear expansion coefficient of the shaft.",
                symbol="α_s",
                **_ALPHA,
            ),
            Param(
                "hole_temperature",
                "Mean temperature of the part with the hole in operation.",
                unit="degC",
                symbol="t_h",
                hard_min=-273.15,
                hard_max=1200.0,
            ),
            Param(
                "shaft_temperature",
                "Mean temperature of the shaft in operation.",
                unit="degC",
                symbol="t_s",
                hard_min=-273.15,
                hard_max=1200.0,
            ),
            Param(
                "reference_temperature",
                "Temperature at which the given clearances apply.",
                unit="degC",
                symbol="t_ref",
                default=20.0,
                default_reason="reference temperature of the ISO system of limits and fits",
                hard_min=-273.15,
                hard_max=1200.0,
            ),
        ),
        outputs=(
            Output(
                "max_clearance_operating", "Largest clearance in operation; negative = interference.", "mm", "S_max,t"
            ),
            Output(
                "min_clearance_operating", "Smallest clearance in operation; negative = interference.", "mm", "S_min,t"
            ),
            Output("clearance_change", "Change of the clearance; positive = looser.", "mm", "ΔS"),
            Output("fit_type_operating", "1 clearance fit, 2 transition fit, 3 interference fit, in operation."),
            Output("hole_growth", "Growth of the hole diameter.", "mm", "ΔD_h", intermediate=True),
            Output("shaft_growth", "Growth of the shaft diameter.", "mm", "ΔD_s", intermediate=True),
        ),
        formulas=(
            "ΔD_h = D·α_h·(t_h − t_ref)",
            "ΔD_s = D·α_s·(t_s − t_ref)",
            "ΔS = ΔD_h − ΔD_s",
            "S_max,t = S_max + ΔS, S_min,t = S_min + ΔS",
        ),
        assumptions=(
            "Each part has one uniform temperature and expands freely.",
            "The expansion coefficients are mean values between the reference and the operating temperature.",
        ),
        limitations=(
            "Elastic deformation of an interference fit, centrifugal growth and pressure are not included.",
            "In a part with a temperature gradient the hole can shrink instead of grow; use a thermal analysis.",
        ),
        checks=(
            Check(
                "clearances_in_order",
                "hard",
                "The largest clearance must not be below the smallest one (S_max ≥ S_min).",
                lambda v: v["max_clearance"] >= v["min_clearance"],
                hint="An interference is a negative clearance: 0.02 to 0.05 mm interference is S_max = -0.02 mm, "
                "S_min = -0.05 mm.",
            ),
        ),
        sources=(EXPANSION, REFERENCE),
        related=("mechanical/M-1003", "mechanical/P-111"),
        formula=_formula,
    )
)
