"""mechanical/Y-7210 — deflection of a mould support plate."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BEAM, FORCE_AREA, rectangle_inertia, scope_error

CALC_ID = "mechanical/Y-7210"


def _formula(v, ctx):
    span, part, deep = v["span"], v["loaded_length"], v["thickness"]
    if part > span * (1.0 + 1e-12):
        raise scope_error(CALC_ID, "the cavity is wider than the gap.", "Use the part of the load over the gap.")
    if 100.0 * v["projected_area"] > part * v["plate_width"] * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the projected area does not fit on the loaded strip.", "Check the sizes.")
    load = 100.0 * v["pressure"] * v["projected_area"]
    inertia = rectangle_inertia(v["plate_width"], deep)
    shape = 8.0 * span**3 - 4.0 * span * part**2 + part**3
    sag = load * shape / (384.0 * 1000.0 * v["elastic_modulus"] * inertia)
    use = sag / v["allowed_deflection"]
    if use > 1.0:
        ctx.warn("bends_too_much", "The plate bends more than allowed: use a thicker plate or support pillars.")
    if span < 5.0 * deep:
        ctx.warn("short_beam", "The span is less than five thicknesses; shear adds to the deflection.")
    return {
        "deflection": sag,
        "needed_thickness": deep * use ** (1.0 / 3.0),
        "bending_stress": 6.0 * load / 4.0 * (span - 0.5 * part) / (v["plate_width"] * deep**2),
        "load": load / 1000.0,
        "deflection_use": use,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Deflection of a mould support plate",
        version="1.0.0",
        summary="Deflection and bending stress of the plate over the gap between the spacer blocks under the cavity pressure, and the thickness for an allowed deflection.",
        keywords=(
            "support plate",
            "mould deflection",
            "plate thickness",
            "flash",
            "spacer blocks",
            "支承板",
            "模板挠度",
            "动模垫板",
            "模板厚度",
        ),
        inputs=(
            Param(
                "span",
                "Distance between the spacer blocks.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plate_width",
                "Length of the plate along the blocks.",
                unit="mm",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the plate.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "loaded_length",
                "Size of the cavity across the gap, in its middle.",
                unit="mm",
                symbol="l_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "projected_area",
                "Projected area under pressure.",
                unit="cm**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("pressure", "Pressure in the cavity.", unit="MPa", symbol="p", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "allowed_deflection",
                "Largest deflection.",
                unit="mm",
                symbol="f_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of the plate.",
                unit="GPa",
                symbol="E",
                required=False,
                default=210.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("deflection", "Deflection in the middle.", "mm", "f"),
            Output("needed_thickness", "Thickness for the allowed deflection.", "mm", "h_n"),
            Output("bending_stress", "Largest bending stress.", "MPa", "σ_b"),
            Output("load", "Load on the plate.", "kN", "F"),
            Output("deflection_use", "Deflection over the allowed one.", "1", "u"),
        ),
        formulas=(
            "F = p·A",
            "f = F·(8·L³ − 4·L·l_c² + l_c³)/(384·E·I), I = B·h³/12",
            "σ_b = 6/(B·h²)·F/4·(L − l_c/2), h_n = h·(f/f_a)^(1/3)",
        ),
        assumptions=(
            "The plate works as a beam across the gap and rests freely on the blocks.",
            "The load is spread evenly over the loaded length and the whole width of the plate.",
        ),
        limitations=(
            "The cavity plate above adds stiffness that is not counted.",
            "Shear deflection is not included.",
            "Support pillars in the gap reduce the span; use the distance between block and pillar.",
        ),
        sources=(
            BEAM,
            FORCE_AREA,
        ),
        related=(
            "mechanical/Y-7103",
            "mechanical/G-9202",
        ),
        formula=_formula,
    )
)
