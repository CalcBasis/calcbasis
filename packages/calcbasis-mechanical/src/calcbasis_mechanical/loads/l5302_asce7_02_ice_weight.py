"""mechanical/L-5302 — ice weight and wind area of iced members, ASCE 7-02 10.4.1 and 10.5."""

from __future__ import annotations

from math import pi

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-5302"

G = 9.80665


def _formula(v, ctx):
    warn_edition(ctx)
    t, shape, size = v["ice_thickness"] / 1000.0, v["shape"], v["size"]
    gamma = v["ice_density"] * G / 1000.0  # kN/m³
    if shape == "member":
        area = pi * t * (size + t)
        out = {"ice_weight_per_length": gamma * area, "ice_area": area * 1.0e6}
        width = (v["projected_width"] if v["projected_width"] is not None else size) + 2.0 * t
        out["iced_width"] = width * 1000.0
        if v["length"] is not None:
            out["ice_weight"] = gamma * area * v["length"]
        return out
    if shape == "sphere_or_dome":
        surface, factor = pi * size**2, 1.0
    else:
        if v["plate_area"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: a plate needs its area.", hint="Give plate_area, one side.")
        surface, factor = v["plate_area"], 0.8 if shape == "vertical_plate" else 0.6
    return {"ice_weight": gamma * pi * t * surface * factor}


register(
    Calculation(
        id=CALC_ID,
        name="Weight of ice on members, plates and spheres (ASCE 7-02)",
        version="1.0.0",
        summary="Weight of glaze ice on structural shapes, pipes, cables, flat plates, domes and spheres to ASCE 7-02, and the larger width that the wind acts on.",
        keywords=(
            "ASCE 7-02",
            "ice weight",
            "ice load on pipe",
            "ice on cables",
            "ice on structural shapes",
            "wind on ice covered structure",
            "circumscribing cylinder",
            "覆冰重量",
            "覆冰荷载",
            "裹冰",
            "美标覆冰",
        ),
        inputs=(
            Param(
                "shape",
                "Member (structural shape, pipe, cable), vertical or horizontal flat plate, or sphere_or_dome.",
                kind="choice",
                choices=("member", "vertical_plate", "horizontal_plate", "sphere_or_dome"),
            ),
            Param(
                "ice_thickness",
                "Design ice thickness (mechanical/L-5301).",
                unit="mm",
                symbol="t_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "size",
                "Member: diameter of the cylinder around the section. Sphere or dome: radius of its largest section. Not used for plates.",
                unit="m",
                symbol="D_c",
                default=0.0,
                default_reason="Plates do not need it.",
                hard_min=0.0,
            ),
            Param(
                "projected_width",
                "Width that the wind sees without ice; the diameter D_c when left out.",
                unit="m",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the member.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plate_area",
                "Area of one side of the plate.",
                unit="m^2",
                symbol="A_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ice_density",
                "Density of the ice; at least 900 kg/m³.",
                unit="kg/m^3",
                symbol="ρ_i",
                default=900.0,
                default_reason="Minimum of 10.4.1 (56 lb/ft³).",
                hard_min=900.0,
                hard_max=920.0,
            ),
        ),
        outputs=(
            Output("ice_weight", "Weight of the ice.", "kN", "W_i"),
            Output("ice_weight_per_length", "Weight of the ice per metre of member.", "kN/m", "w_i"),
            Output("ice_area", "Cross-section of the ice.", "mm^2", "A_i"),
            Output("iced_width", "Projected width with ice.", "mm", "b_i"),
        ),
        formulas=(
            "member: A_i = π t_d (D_c + t_d), w_i = ρ_i g A_i",
            "plate: V_i = π t_d A_s, times 0.8 (vertical) or 0.6 (horizontal)",
            "sphere, dome: V_i = π t_d A_s with A_s = π r²",
            "W_i = ρ_i g V_i",
            "b_i = b + 2 t_d",
        ),
        assumptions=("Ice covers all exposed surfaces with the same thickness.",),
        limitations=(
            "Check partial icing where it is worse, for example on one side of a mast.",
            "Wind on iced structures uses the concurrent wind speed and the force coefficients of 10.5.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "10.4.1, 10.5, 10.6, Eq. 10-1 to 10-3", "Ice area and volume, density, and the projected area with ice."
            ),
        ),
        related=("mechanical/L-5301",),
        formula=_formula,
    )
)
