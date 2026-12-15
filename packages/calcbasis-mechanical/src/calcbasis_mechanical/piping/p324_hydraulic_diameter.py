"""mechanical/P-324 — hydraulic diameter of non-circular ducts and annuli."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-324"

HYDRAULIC_DIAMETER = Source(
    title="Hydraulic diameter, D_h = 4·A/P",
    license_status="public_domain",
    note="Definition used in every fluid mechanics text to apply circular-pipe friction correlations to other "
    "cross-sections in turbulent flow.",
)

NEEDS = {
    "rectangle": ("width", "height"),
    "annulus": ("outer_diameter", "inner_diameter"),
    "general": ("flow_area", "wetted_perimeter"),
}


def _dimension(name: str, description: str, symbol: str, unit: str = "mm") -> Param:
    return Param(name, description, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, required=False)


def _formula(v, ctx):
    shape = v["shape"]
    missing = [name for name in NEEDS[shape] if v[name] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs {' and '.join(NEEDS[shape])} for shape '{shape}'; missing: {', '.join(missing)}.",
            hint="Give the dimensions that belong to the chosen shape.",
        )
    extra = [name for names in NEEDS.values() for name in names if name not in NEEDS[shape] and v[name] is not None]
    if extra:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {', '.join(extra)} does not belong to shape '{shape}'.",
            hint=f"For '{shape}' give only {' and '.join(NEEDS[shape])}.",
        )
    if shape == "rectangle":
        area = v["width"] * v["height"]
        perimeter = 2.0 * (v["width"] + v["height"])
    elif shape == "annulus":
        outer, inner = v["outer_diameter"], v["inner_diameter"]
        if inner >= outer:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: inner_diameter ({inner:g} mm) must be smaller than outer_diameter ({outer:g} mm).",
                hint="outer_diameter is the bore of the outer pipe; inner_diameter is the outside of the inner pipe.",
            )
        area = math.pi / 4.0 * (outer**2 - inner**2)
        perimeter = math.pi * (outer + inner)
    else:
        area, perimeter = v["flow_area"], v["wetted_perimeter"]
        if perimeter**2 < 4.0 * math.pi * area * (1.0 - 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a perimeter of {perimeter:g} mm cannot enclose {area:g} mm²; a circle of that area "
                f"already has a perimeter of {math.sqrt(4.0 * math.pi * area):.4g} mm.",
                hint="Check the units and values of flow_area and wetted_perimeter.",
            )
    hydraulic = 4.0 * area / perimeter
    out = {
        "hydraulic_diameter": hydraulic,
        "flow_area": area,
        "wetted_perimeter": perimeter,
        "equivalent_area_diameter": math.sqrt(4.0 * area / math.pi),
    }
    if v["volumetric_flow"] is not None:
        out["velocity"] = v["volumetric_flow"] / 3600.0 / (area * 1.0e-6)
    ctx.warn(
        "use_true_area_for_velocity",
        "Use the hydraulic diameter in the Reynolds number, relative roughness and L/D, but take the velocity "
        "from the true flow area, not from a circle of the hydraulic diameter.",
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic diameter of non-circular sections and annuli",
        version="1.0.0",
        summary=(
            "Hydraulic diameter 4A/P of a rectangular duct, an annulus between two pipes, or any section given "
            "by its flow area and wetted perimeter, for use in pipe friction calculations. Also gives the flow "
            "area and, with a flow rate, the velocity."
        ),
        keywords=(
            "hydraulic diameter",
            "annulus flow",
            "rectangular duct",
            "wetted perimeter",
            "non-circular duct",
            "水力直径",
            "当量直径",
            "环隙",
            "非圆截面",
        ),
        inputs=(
            Param(
                "shape",
                "Cross-section: rectangle (width and height), annulus (bore of the outer pipe and outside "
                "diameter of the inner pipe), or general (flow area and wetted perimeter).",
                kind="choice",
                choices=tuple(NEEDS),
            ),
            _dimension("width", "Inside width of a rectangular duct.", "a"),
            _dimension("height", "Inside height of a rectangular duct.", "b"),
            _dimension("outer_diameter", "Annulus: inside diameter of the outer pipe.", "D_o"),
            _dimension("inner_diameter", "Annulus: outside diameter of the inner pipe.", "D_i"),
            _dimension("flow_area", "General shape: cross-section open to flow.", "A", "mm**2"),
            _dimension("wetted_perimeter", "General shape: perimeter in contact with the fluid.", "P"),
            _dimension("volumetric_flow", "Flow rate, to get the mean velocity. Optional.", "Q", "m**3/h"),
        ),
        outputs=(
            Output("hydraulic_diameter", "Four times the flow area over the wetted perimeter.", "mm", "D_h"),
            Output("flow_area", "Cross-section open to flow.", "mm**2", "A"),
            Output("wetted_perimeter", "Perimeter in contact with the fluid.", "mm", "P", intermediate=True),
            Output(
                "equivalent_area_diameter",
                "Diameter of the circle with the same flow area (not for friction calculations).",
                "mm",
                intermediate=True,
            ),
            Output("velocity", "Mean velocity, when a flow rate is given.", "m/s", "v"),
        ),
        formulas=(
            "D_h = 4*A/P",
            "rectangle: A = a*b; P = 2*(a + b)",
            "annulus: A = pi/4*(D_o^2 - D_i^2); P = pi*(D_o + D_i), so D_h = D_o - D_i",
            "v = Q/A",
        ),
        assumptions=(
            "The section runs full, so the whole perimeter is wetted.",
            "Turbulent flow, where circular-pipe friction factors apply with D_h to within about 15 %.",
        ),
        limitations=(
            "In laminar flow the friction factor depends on the shape (for example 96/Re for a thin annulus or "
            "wide slot instead of 64/Re); D_h alone is not enough.",
            "Very flat or very narrow sections, and sections with sharp corners, deviate more.",
            "For heat transfer in an annulus the heated perimeter may be the relevant one, not the wetted one.",
        ),
        sources=(HYDRAULIC_DIAMETER,),
        related=("mechanical/P-301", "mechanical/P-303", "mechanical/P-304", "mechanical/P-308"),
        formula=_formula,
    )
)
