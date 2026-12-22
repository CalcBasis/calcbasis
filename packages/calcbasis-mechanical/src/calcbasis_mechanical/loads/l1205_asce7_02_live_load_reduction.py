"""mechanical/L-1205 — live load reduction, ASCE 7-02 4.8."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import FT, asce7_02, warn_edition

CALC_ID = "mechanical/L-1205"

ELEMENTS = {  # Table 4-2
    "interior_column": 4.0,
    "exterior_column_no_cantilever_slab": 4.0,
    "edge_column_with_cantilever_slab": 3.0,
    "corner_column_with_cantilever_slab": 2.0,
    "edge_beam_no_cantilever_slab": 2.0,
    "interior_beam": 2.0,
    "one_way_slab": 1.0,
    "other": 1.0,
}


def _formula(v, ctx):
    warn_edition(ctx)
    lo, floors, kll = v["live_load"], v["floors_supported"], ELEMENTS[v["element"]]
    area = v["tributary_area"]
    if v["element"] == "one_way_slab" and v["slab_span"] is not None and area > 1.5 * v["slab_span"] ** 2:
        area = 1.5 * v["slab_span"] ** 2
        ctx.warn(
            "slab_area_limited", "The tributary area of a one-way slab was limited to the span times 1.5 spans (4.8.5)."
        )
    influence = kll * area
    out = {"element_factor": kll, "influence_area": influence}
    heavy = lo > 4.79
    if heavy or v["occupancy"] == "passenger_garage":
        factor = 0.8 if floors >= 2 else 1.0
        ctx.warn(
            "limited_reduction",
            "Live loads above 100 lb/ft² (4.79 kN/m²) and passenger car garages: only 20 % off, and only for members that support two or more floors.",
        )
    elif v["occupancy"] == "public_assembly":
        factor = 1.0
        ctx.warn("no_reduction", "Live loads in public assembly occupancies are not reduced (4.8.4).")
    elif influence < 37.16:
        factor = 1.0
        ctx.warn("area_too_small", "K_LL A_T is below 400 ft² (37.16 m²): no reduction.")
    else:
        least = 0.4 if floors >= 2 else 0.5
        factor = 0.25 + 15.0 / sqrt(influence / FT**2)
        out["equation_factor"] = factor
        if factor < least:
            factor = least
            ctx.warn("least_value", f"The reduced load was held at {least:g} L_o.")
        factor = min(factor, 1.0)
    out |= {"reduced_live_load": factor * lo, "reduction_factor": factor, "member_load": factor * lo * area}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Live load reduction by influence area (ASCE 7-02)",
        version="1.0.0",
        summary="Reduced floor live load of a beam, column or slab to ASCE 7-02 from the tributary area and the live load element factor K_LL, with the limits for heavy loads, garages and assembly areas.",
        keywords=(
            "ASCE 7-02",
            "live load reduction",
            "tributary area",
            "influence area",
            "KLL factor",
            "column live load",
            "美标活荷载",
            "活荷载折减",
            "影响面积",
            "从属面积",
        ),
        inputs=(
            Param(
                "live_load",
                "Unreduced uniform live load of the occupancy.",
                unit="kN/m^2",
                symbol="L_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("element", "Structural element (Table 4-2); it sets K_LL.", kind="choice", choices=tuple(ELEMENTS)),
            Param(
                "tributary_area",
                "Tributary area; for several floors, the sum.",
                unit="m^2",
                symbol="A_T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floors_supported",
                "Number of floors the member supports.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1.0,
                default=1,
                default_reason="One floor, on the safe side.",
            ),
            Param(
                "occupancy",
                "general, passenger_garage, or public_assembly.",
                kind="choice",
                choices=("general", "passenger_garage", "public_assembly"),
                default="general",
                default_reason="Offices, dwellings and similar.",
            ),
            Param(
                "slab_span",
                "One-way slab: span, to limit the tributary area.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("reduced_live_load", "Reduced live load.", "kN/m^2", "L"),
            Output("reduction_factor", "Factor on the unreduced load.", "1", "L/L_o"),
            Output("member_load", "Live load of the member from the tributary area.", "kN", "P_L"),
            Output("equation_factor", "Factor of Eq. 4-1 before the limits.", "1", "r_1"),
            Output("influence_area", "Influence area.", "m^2", "K_LL A_T"),
            Output("element_factor", "Live load element factor.", "1", "K_LL"),
        ),
        formulas=(
            "L = L_o (0.25 + 15/√(K_LL A_T)) for K_LL A_T ≥ 400 ft² (areas in ft²)",
            "L ≥ 0.50 L_o for one floor, ≥ 0.40 L_o for two or more floors",
            "L_o > 100 lb/ft² or passenger garage: L = 0.8 L_o for two or more floors, else L_o",
            "one-way slab: A_T ≤ 1.5 l²",
            "P_L = L A_T",
        ),
        assumptions=("All floors in the tributary area have the same unreduced live load.",),
        limitations=(
            "Give the unreduced live load yourself: the table of the standard is not included.",
            "Beams with cantilever slabs, two-way slabs and members without continuous shear transfer count as other.",
            "Roof live load has its own reduction: mechanical/L-1208.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(asce7_02("4.8, 4.8.1 to 4.8.5, Eq. 4-1, Table 4-2", "Live load reduction and its limits."),),
        related=(
            "mechanical/L-1208",
            "mechanical/L-1206",
            "mechanical/L-1207",
        ),
        formula=_formula,
    )
)
