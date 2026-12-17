"""mechanical/V-1002 — liquid static head and the pressure at a vessel component."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1002"

G = 9.80665  # m/s², standard gravity

HYDROSTATICS = Source(
    title="Hydrostatic pressure of a liquid column, p = ρ·g·h (any fluid mechanics text); standard gravity "
    "9.806 65 m/s² (CGPM 1901)",
    license_status="public_domain",
)
UG22 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-21 and UG-22 (design pressure and "
    "loadings); GB/T 150.1, 4.3.3",
    license_status="method_cited",
    note="The codes require each component to be designed for the pressure at its location, which is the "
    "pressure at the top of the vessel plus the static head of the liquid above the component. Restated from "
    "general knowledge of the codes, not read against the current editions.",
)


def static_head(density: float, height_mm: float) -> float:
    """Static head in MPa of a liquid column (density in kg/m³, height in mm)."""
    return density * G * height_mm * 1e-9


def _formula(v, ctx):
    head = static_head(v["liquid_density"], v["liquid_height"])
    out = {"static_head": head, "component_pressure": v["top_pressure"] + head}
    out["static_head_fraction"] = head / out["component_pressure"] if out["component_pressure"] > 0.0 else 0.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Static head and pressure at a vessel component",
        version="1.0.0",
        summary=(
            "Pressure at a component of a liquid-filled vessel: the pressure at the top of the vessel plus the "
            "static head of the liquid column above the component, as the vessel codes require for the design "
            "and the test of each shell course, head and nozzle."
        ),
        keywords=(
            "static head",
            "hydrostatic head",
            "liquid column pressure",
            "design pressure at bottom",
            "UG-22",
            "液柱静压",
            "静压头",
            "计算压力",
            "液柱压力",
        ),
        inputs=(
            Param(
                "top_pressure",
                "Gauge pressure at the top of the vessel: the design pressure, the MAWP or the test pressure. "
                "Give 0 for the static head alone.",
                unit="MPa",
                symbol="P_top",
                hard_min=0.0,
            ),
            Param(
                "liquid_density",
                "Density of the liquid; for a hydrostatic test, of the test water. No default.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=3000.0,
                range_reason="process liquids are rarely heavier than 3000 kg/m³; check the units",
            ),
            Param(
                "liquid_height",
                "Height of the liquid surface above the component, measured vertically; for a full vessel, "
                "from the top of the vessel down to the lowest point of the component.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("component_pressure", "Pressure at the component: top pressure plus static head.", "MPa", "P_c"),
            Output("static_head", "Static head of the liquid column.", "MPa", "P_s"),
            Output(
                "static_head_fraction",
                "Static head as a fraction of the pressure at the component.",
                "1",
                "f_s",
                intermediate=True,
            ),
        ),
        formulas=("P_s = ρ·g·h", "P_c = P_top + P_s"),
        assumptions=(
            "Liquid at rest, uniform density, standard gravity 9.806 65 m/s².",
            "The gas space above the liquid is at the top pressure.",
        ),
        limitations=(
            "No sloshing, acceleration or flow pressure drop.",
            "Which liquid level to assume (normal, full, or full of test water) is a design decision; the "
            "codes ask for the highest that can occur in the condition considered.",
        ),
        sources=(HYDROSTATICS, UG22),
        related=("mechanical/V-2002", "mechanical/V-1301", "mechanical/V-1013"),
        formula=_formula,
    )
)
