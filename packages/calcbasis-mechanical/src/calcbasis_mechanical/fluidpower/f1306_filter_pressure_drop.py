"""mechanical/F-1306 — pressure drop of a hydraulic filter with housing and clean element."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-1306"

MP_FILTRI = Source(
    title="Filter sizing",
    publisher="MP Filtri",
    license_status="method_cited",
    section="Corrective factor Y and calculation example, pages 21 and 22",
    url="https://www.mpfiltri.com/wp-content/uploads/2025/05/FilterSizing.pdf",
    note="Read for the relations: the drop of the element grows with flow and viscosity from a reference of 30 mm²/s, "
    "that of the housing with the density from 0.86 kg/dm³ (ISO 3968), for the allowed drops of clean filters and "
    "the worked example of 120 L/min at 46 mm²/s. The tables of the factors are not reproduced.",
)


def _formula(v, ctx):
    element = v["element_factor"] * v["flow"] / 1000.0 * v["kinematic_viscosity"] / v["reference_viscosity"]
    housing = v["housing_pressure_drop"] * v["density"] / v["housing_reference_density"]
    total = element + housing
    out = {"pressure_drop": total, "element_pressure_drop": element, "housing_drop": housing}
    if v["allowed_pressure_drop"] is not None:
        share = total / v["allowed_pressure_drop"]
        out["used_share"] = share
        if share > 1.0:
            ctx.warn(
                "filter_too_small",
                f"The clean filter takes {total:.3g} bar, more than the {v['allowed_pressure_drop']:.3g} bar allowed. "
                "Take a longer element, a larger filter or a coarser medium.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic filter pressure drop (housing and element, with viscosity)",
        version="1.0.0",
        summary=(
            "Pressure drop of a clean hydraulic filter at your flow and oil: the catalogue factor of the element "
            "corrected for the viscosity, and the catalogue drop of the housing corrected for the density, compared "
            "with the drop you allow."
        ),
        keywords=(
            "filter sizing",
            "filter pressure drop",
            "filter element",
            "filter housing",
            "return filter",
            "suction strainer",
            "clogging",
            "ISO 3968",
            "过滤器压降",
            "滤芯压差",
            "过滤器选型",
            "回油过滤器",
            "吸油过滤器",
        ),
        inputs=(
            positive("flow", "Largest flow through the filter.", "L/min", "Q"),
            positive("kinematic_viscosity", "Kinematic viscosity of the oil at this state.", "mm**2/s", "ν"),
            Param(
                "element_factor",
                "Factor of the clean element from the catalogue in mbar per L/min at the reference viscosity (Y at MP "
                "Filtri, gradient or SK at others). Write it as 2 mbar/(L/min).",
                unit="mbar/(L/min)",
                symbol="Y",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=500.0,
                range_reason="elements usually lie far below this; check the unit",
            ),
            Param(
                "housing_pressure_drop",
                "Drop of the empty housing at this flow, read from its curve.",
                unit="bar",
                symbol="Δp_c0",
                hard_min=0.0,
            ),
            positive(
                "reference_viscosity",
                "Viscosity for which the factor of the element holds.",
                "mm**2/s",
                "ν_0",
                required=False,
                default=30.0,
                default_reason="usual in filter catalogues",
            ),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=860.0,
                default_reason="mineral oil, the same as in the curve of the housing",
            ),
            positive(
                "housing_reference_density",
                "Density for which the curve of the housing holds.",
                "kg/m**3",
                "ρ_0",
                required=False,
                default=860.0,
                default_reason="oil of the catalogue curves",
            ),
            positive(
                "allowed_pressure_drop",
                "Largest drop you allow for the clean filter. MP Filtri advises 0.08 bar for suction, 0.5 bar for "
                "return and 1.5 bar for high-pressure filters.",
                "bar",
                "Δp_all",
                required=False,
            ),
        ),
        outputs=(
            Output("pressure_drop", "Pressure drop of the clean filter.", "bar", "Δp"),
            Output("element_pressure_drop", "Share of the element.", "bar", "Δp_e"),
            Output("housing_drop", "Share of the housing.", "bar", "Δp_c"),
            Output("used_share", "Drop over the allowed drop.", "1", "x"),
        ),
        formulas=("Δp_e = Y·Q·ν/ν_0", "Δp_c = Δp_c0·ρ/ρ_0", "Δp = Δp_e + Δp_c", "x = Δp/Δp_all"),
        assumptions=("Laminar flow through the element and turbulent flow through the housing.",),
        limitations=(
            "For a clean element. The drop rises as it fills with dirt, until the indicator or the bypass valve acts.",
            "Work it out again with the viscosity at a cold start: the bypass may open then.",
        ),
        sources=(MP_FILTRI,),
        related=("mechanical/F-1305", "mechanical/F-1103", "mechanical/F-5003", "mechanical/F-3004"),
        formula=_formula,
    )
)
