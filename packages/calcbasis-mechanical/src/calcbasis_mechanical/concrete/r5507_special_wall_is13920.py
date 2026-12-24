"""mechanical/R-5507 — Special shear wall in an earthquake (IS 13920)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    BAR_STRENGTH,
    CUBE_STRENGTH,
    SCOPE_IS,
    check_range,
    is456,
    is13920,
    is_shear,
    is_shear_limit,
    sp16,
)

CALC_ID = "mechanical/R-5507"


def _formula(v, ctx):
    f, fy, thick = v["concrete_strength"], v["yield_strength"], v["thickness"]
    check_range("is456", f, min(fy, 500.0), CALC_ID)
    if fy > 550.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: IS 13920 allows bars up to grade 550.", hint="Enter the yield strength in MPa."
        )
    length = v["length"] * 1e3
    if length < 4.0 * thick * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a special wall is at least four times as long as thick (10.1.3).",
            hint="Design it as a column.",
        )
    least = 300.0 if v["coupled"] == "yes" else 150.0
    shape = v["height"] / v["length"]
    kind = 1.0 if shape < 1.0 else 2.0 if shape <= 2.0 else 3.0
    depth = 0.8 * length
    stress = v["shear"] * 1e3 / (thick * depth)
    limit = is_shear_limit(f)
    concrete = is_shear(f, v["vertical_ratio"])
    need = max(stress - concrete, 0.0) / (0.87 * min(fy, 415.0))
    ratio = max(100.0 * need, 0.25)
    area = thick * length
    pressure, bending = v["axial_force"] * 1e3 / area, 6.0 * v["moment"] * 1e6 / (thick * length**2)
    edge = pressure + bending
    boundary = edge > 0.2 * f * (1.0 + 1e-9)
    result = {
        "shear_stress": stress,
        "concrete_shear": concrete,
        "stress_limit": limit,
        "horizontal_ratio": ratio,
        "horizontal_steel": 10.0 * ratio * thick,
        "wall_kind": kind,
        "edge_stress": edge,
        "edge_limit": 0.2 * f,
        "end_stress": 0.15 * f,
        "least_thickness": least,
        "largest_bar": thick / 10.0,
        "spacing_limit": min(length / 5.0, 3.0 * thick, 450.0),
    }
    if thick < least * (1.0 - 1e-9):
        ctx.warn("too_thin", f"This wall must be at least {least:.0f} mm thick.")
    if stress > limit * (1.0 + 1e-9):
        ctx.warn(
            "wall_too_thin",
            "The shear stress is above the limit of the concrete, whatever the steel. Make the wall thicker or longer.",
        )
    if thick >= 200.0 * (1.0 - 1e-9) or stress > 0.25 * math.sqrt(f):
        ctx.warn("two_curtains", "The wall needs two curtains of bars.")
    if v["vertical_ratio"] < 0.25 * (1.0 - 1e-9):
        ctx.warn("little_steel", "The upright bars are below the least ratio of 0.25 %.")
    elif kind != 2.0 and max(v["vertical_ratio"], ratio) > 0.25 * (1.0 + 1e-9):
        ctx.warn(
            "read_table_1",
            "Squat and slender walls with more than 0.25 % in one direction need more in the other one too. Read Table 1 of IS 13920; this is not calculated here.",
        )
    if boundary:
        ctx.warn(
            "boundary_needed",
            "The stress at the edge is above 0.2 f_ck, so the wall needs boundary elements at its ends, or special links over the whole wall.",
        )
    if v["link_core"] is not None:
        spacing = v["link_spacing"]
        if spacing is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: link_core needs link_spacing.", hint="At most 100 mm in most cases."
            )
        if v["link_core"] > 300.0 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: link_core may be at most 300 mm.",
                hint="Add cross-ties and enter the longest distance between legs.",
            )
        result["link_area"] = 0.05 * spacing * v["link_core"] * f / fy
        if spacing > min(thick / 3.0, 100.0) * (1.0 + 1e-9):
            ctx.warn(
                "links_too_far",
                "The links must stand at most a third of the least width of the element and 100 mm apart. 150 mm is allowed if the legs are at most 200 mm apart.",
            )
    elif v["link_spacing"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: link_spacing needs link_core.",
            hint="Longer side of one link, to its outer face.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Special shear wall in an earthquake (IS 13920)",
        version="1.0.0",
        summary="Shear, least steel, edge stress and boundary elements of a rectangular special shear wall, to IS 13920:2016, clause 10.",
        keywords=(
            "special shear wall",
            "ductile detailing",
            "boundary element",
            "wall shear",
            "confining steel",
            "IS 13920",
            "印度规范",
            "延性剪力墙",
            "约束边缘构件",
            "剪力墙抗震",
        ),
        inputs=(
            positive("thickness", "Thickness of the wall.", "mm", "t_w"),
            positive("length", "Length of the wall.", "m", "L_w"),
            positive("height", "Height of the whole wall.", "m", "h_w"),
            Param(
                "coupled",
                "yes: the wall is joined to another one by coupling beams.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a single wall",
            ),
            CUBE_STRENGTH,
            BAR_STRENGTH,
            positive("shear", "Design shear force in the plane of the wall.", "kN", "V_u"),
            zero(
                "axial_force",
                "Axial compression with the earthquake, with load factors.",
                "kN",
                "P_u",
                "only for the stress at the edge",
            ),
            zero(
                "moment",
                "Bending moment in the plane of the wall, with load factors.",
                "kN*m",
                "M_u",
                "only for the stress at the edge",
            ),
            Param(
                "vertical_ratio",
                "Ratio of the upright bars in the web.",
                unit="percent",
                symbol="ρ_v",
                default=0.25,
                default_reason="the least ratio (10.1.6)",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "link_core", "Longer side of one link of the boundary element, to its outer face.", "mm", "h", False
            ),
            positive("link_spacing", "Spacing of these links.", "mm", "s_v", False),
        ),
        outputs=(
            Output("shear_stress", "Shear stress.", "MPa", "τ_v"),
            Output("concrete_shear", "Shear stress that the concrete takes.", "MPa", "τ_c"),
            Output("stress_limit", "Largest shear stress.", "MPa", "τ_max"),
            Output("horizontal_ratio", "Ratio of the horizontal bars that is needed.", "percent", "ρ_h"),
            Output("horizontal_steel", "Horizontal bars of all curtains.", "mm**2/m", "a_h"),
            Output("wall_kind", "Kind of the wall: 1 squat, 2 intermediate, 3 slender.", "1", "k_w"),
            Output("edge_stress", "Largest compression at the edge of the whole section.", "MPa", "σ_e"),
            Output("edge_limit", "Above this stress the wall needs boundary elements.", "MPa", "σ_1"),
            Output("end_stress", "Boundary elements may end where the stress falls below this.", "MPa", "σ_2"),
            Output("link_area", "Area of one leg of the links in the boundary element.", "mm**2", "A_sh"),
            Output("least_thickness", "Least thickness of the wall.", "mm", "t_min"),
            Output("largest_bar", "Largest diameter of the bars.", "mm", "d_max"),
            Output("spacing_limit", "Largest spacing of the bars.", "mm", "s_max"),
        ),
        formulas=(
            "τ_v = V_u/(t_w·0.8·L_w), τ_max from Table 20 of IS 456",
            "τ_c = 0.85·√(0.8·f_ck)·[√(1 + 5·β) − 1]/(6·β), β = max[0.8·f_ck/(6.89·ρ_v), 1], ρ_v in percent, f_ck ≤ 40 MPa",
            "ρ_h = max[(τ_v − τ_c)/(0.87·f_y), 0.0025], f_y = min(f_yk, 415 MPa), a_h = ρ_h·t_w",
            "k_w = 1 for h_w/L_w < 1, 2 up to 2, 3 above",
            "σ_e = P_u/(t_w·L_w) + 6·M_u/(t_w·L_w²)",
            "σ_1 = 0.2·f_ck, σ_2 = 0.15·f_ck",
            "A_sh = 0.05·s_v·h·f_ck/f_yk",
            "t_min = 150 mm, 300 mm for coupled walls, d_max = t_w/10",
            "s_max = min(L_w/5, 3·t_w, 450 mm)",
        ),
        assumptions=(
            "The wall is a rectangle. The stress at the edge is that of an elastic section without cracks, as the code asks.",
            "τ_c is the formula behind Table 19 of IS 456.",
        ),
        limitations=(
            SCOPE_IS,
            "The bending strength is not checked here. Use Annex A of the code or a section analysis.",
            "Table 1 gives higher ratios for squat and slender walls that have more than 0.25 % in one direction, and a ratio for the whole section. Boundary elements hold 0.8 to 6 % of upright bars.",
            "Coupling beams (10.5) and openings (10.6) have rules of their own.",
        ),
        sources=(
            is13920("10.1, 10.2, 10.4", "Special shear walls, with the amendments."),
            is456("Tables 19 and 20, 40.4", "Shear strength of the concrete, its limit, and shear steel."),
            sp16("4.1", "Formula behind Table 19 of IS 456."),
        ),
        related=(
            "mechanical/R-5506",
            "mechanical/R-5502",
            "mechanical/R-6007",
        ),
        formula=_formula,
    )
)
