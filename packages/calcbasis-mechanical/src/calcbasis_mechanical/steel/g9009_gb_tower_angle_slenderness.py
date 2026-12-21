"""mechanical/G-9009 — slenderness and stability of single-angle members of lattice towers to GB 50135-2019 5.5."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2302_gb_axial_stability import stability_factor

CALC_ID = "mechanical/G-9009"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# Tables 5.5.3-1 to 5.5.3-3: case -> (member kind, factor k, length used, radius used); λ = k·length/radius.
CASES = {
    "chord_staggered": ("chord", 1.2, "l", "x"),
    "chord_aligned": ("chord", 1.0, "l", "y0"),
    "diagonal_single": ("diagonal", 1.0, "l", "y0"),
    "diagonal_cross_unconnected": ("diagonal", 1.0, "l", "y0"),
    "diagonal_cross_broken": ("diagonal", 0.7, "l", "y0"),
    "diagonal_cross_bolted": ("diagonal", 1.0, "l1", "y0"),
    "diagonal_aux_a_connected": ("diagonal", 1.0, "l1", "y0"),
    "diagonal_aux_a_free": ("diagonal", 1.1, "l", "x"),
    "diagonal_aux_both_compression": ("diagonal", 1.25, "l", "x"),
    "diagonal_aux2_unconnected": ("diagonal", 1.1, "l1", "x"),
    "diagonal_aux2_both_compression": ("diagonal", 0.8, "l", "x"),
    "horizontal_single_diagonal_with_a": ("horizontal", 1.0, "l1", "x"),
    "horizontal_single_diagonal_without_a": ("horizontal", 1.0, "l1", "y0"),
    "horizontal_cross_with_a": ("horizontal", 1.0, "l1", "x"),
    "horizontal_cross_without_a": ("horizontal", 1.0, "l1", "y0"),
    "horizontal_diamond_with_a": ("horizontal", 1.0, "l1", "y0"),
    "horizontal_diamond_without_a": ("horizontal", 2.0, "l1", "x"),
    "horizontal_corner_with_a": ("horizontal", 0.5, "l1", "y0"),
    "horizontal_corner_without_a": ("horizontal", 1.0, "l1", "x"),
    "diaphragm": ("horizontal", 1.0, "l2", "y0"),
    "diaphragm_cross_gusset": ("horizontal", 1.4, "l2", "x"),
}
# Table 5.5.4, members in compression.
ALLOWABLE = {"chord": 150.0, "diagonal": 180.0, "horizontal": 180.0}

GB = Source(
    title="GB 50135-2019 Standard for design of high-rising structures, clauses 5.5.2 to 5.5.4 and appendix B",
    license_status="method_cited",
    note="5.5.2: N/(φA) ≤ f with φ from appendix B. Table 5.5.3-1 (chords): diagonals of the two tower faces with "
    "staggered nodes λ = 1.2l/i_x, nodes not staggered λ = l/i_y0, l = panel length, i_x about the axis parallel "
    "to a leg, i_y0 the minimum radius. Table 5.5.3-2 (diagonals): single λ = l/i_y0; double, continuous and not "
    "connected l/i_y0, one broken and connected at the middle 0.7l/i_y0, continuous and bolted at the middle "
    "l1/i_y0; with auxiliary members and point B tied to the adjacent face: A tied l1/i_y0, A not tied 1.1l/i_x, "
    "both diagonals in compression 1.25l/i_x; second auxiliary layout: continuous and not connected 1.1l1/i_x, "
    "both in compression 0.8l/i_x. Table 5.5.3-3 (horizontals with or without the tie a, four plan layouts) and "
    "diaphragms l2/i_y0, or 1.4l2/i_x where one crossing member is broken and joined by a gusset. Table 5.5.4: "
    "compression chords 150, diagonals and horizontals 180, auxiliary members 200. Appendix B: angles are class "
    "b; tables B.0.2 and B.0.3 follow GB 50017. Read from the table images of the code on yuanlin8.com.",
)


def _formula(v, ctx):
    kind, k, length_name, radius_name = CASES[v["case"]]
    i_x, i_y0 = v["radius_parallel_leg"], v["radius_minimum"]
    if i_y0 > i_x + 1e-12:
        raise CalcError("invalid_value", "The minimum radius of gyration cannot exceed the radius about a leg axis.",
                        hint="i_y0 is the radius about the minor principal axis; check the two radii.")  # fmt: skip
    radius = i_x if radius_name == "x" else i_y0
    slenderness = k * v["length"] / radius
    allowable = ALLOWABLE[kind]
    if slenderness > allowable:
        ctx.warn("slenderness_limit_exceeded",
                 f"λ = {slenderness:.1f} is above the table 5.5.4 limit of {allowable:.0f} for a {kind}.")  # fmt: skip
    fy, e = v["yield_strength"], v["elastic_modulus"]
    normalised = slenderness / math.pi * math.sqrt(fy / e)
    phi = stability_factor(normalised, v["section_class"])
    out = {
        "slenderness": slenderness,
        "allowable_slenderness": allowable,
        "length_factor": k,
        "radius_used": radius,
        "normalised_slenderness": normalised,
        "slenderness_over_epsilon": slenderness * math.sqrt(fy / 235.0),
        "stability_factor": phi,
        "capacity": None,
        "utilization": None,
    }
    area, f = v["area"], v["design_strength"]
    if area is not None:
        if f is None:
            raise CalcError("missing_input", "The design strength is needed with the area.",
                            hint="Give design_strength f, for example 215 MPa for Q235.")  # fmt: skip
        capacity = phi * area * f / 1000.0
        out["capacity"] = capacity
        n = v["axial_force"]
        if n is not None:
            out["utilization"] = n / capacity
            if n > capacity:
                ctx.warn("capacity_exceeded", f"N = {n:.1f} kN is above φ·A·f = {capacity:.1f} kN.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lattice tower single-angle member slenderness to GB 50135",
        version="1.0.0",
        summary=(
            "Slenderness of single-angle chords, diagonals, horizontals and diaphragms of steel lattice towers and "
            "masts by the bracing layout of GB 50135-2019 tables 5.5.3-1 to 5.5.3-3, the table 5.5.4 limits, and the "
            "class b stability factor and N/(φ·A·f) check of 5.5.2."
        ),
        keywords=(
            "lattice tower angle slenderness",
            "transmission tower diagonal slenderness",
            "GB 50135 single angle",
            "塔架 角钢 长细比",
            "铁塔 斜杆 长细比",
            "高耸结构 弦杆 稳定",
        ),
        inputs=(
            Param(
                "case",
                "Member and bracing layout from tables 5.5.3-1 to 5.5.3-3.",
                kind="choice",
                choices=tuple(CASES),
                symbol="case",
            ),
            Param(
                "length",
                "Length named in the table for the case: l (panel or full diagonal), l1 or l2.",
                unit="mm",
                symbol="l",
                **_POS,
            ),
            Param(
                "radius_parallel_leg",
                "Radius of gyration about the axis parallel to a leg.",
                unit="mm",
                symbol="i_x",
                **_POS,
            ),
            Param(
                "radius_minimum", "Minimum radius of gyration (minor principal axis).", unit="mm", symbol="i_y0", **_POS
            ),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="MPa",
                symbol="E",
                required=False,
                default=206000.0,
                default_reason="GB 50017 value for steel.",
                **_POS,
            ),
            Param(
                "section_class",
                "Section class of appendix B (angles are class b).",
                kind="choice",
                choices=("a", "b"),
                symbol="class",
                required=False,
                default="b",
                default_reason="Table B.0.1 puts angles in class b.",
            ),
            Param("area", "Gross area, for the capacity.", unit="mm**2", symbol="A", required=False, **_POS),
            Param("design_strength", "Design strength f.", unit="MPa", symbol="f", required=False, **_POS),
            Param("axial_force", "Design axial compression.", unit="kN", symbol="N", required=False, hard_min=0.0),
        ),  # fmt: skip
        outputs=(
            Output("slenderness", "λ from the table for the case.", "", "λ"),
            Output("allowable_slenderness", "Table 5.5.4 limit in compression.", "", "[λ]"),
            Output("stability_factor", "Appendix B stability factor.", "", "φ"),
            Output("capacity", "φ·A·f.", "kN", "φAf"),
            Output("utilization", "N/(φ·A·f).", "", "N/(φAf)"),
            Output("length_factor", "Factor on the length in the table.", "", "k", intermediate=True),
            Output("radius_used", "Radius used, i_x or i_y0.", "mm", "i", intermediate=True),
            Output("normalised_slenderness", "λ/π·√(f_y/E).", "", "λ_n", intermediate=True),
            Output("slenderness_over_epsilon", "λ·√(f_y/235), the table entry.", "", "λ/ε_k", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "λ = k·l/i,  i = i_x or i_y0 by table 5.5.3-1 to 5.5.3-3",
            "λ ≤ [λ]:  150 chord,  180 diagonal and horizontal",
            "λ_n = (λ/π)·√(f_y/E),  φ from appendix B",
            "N/(φ·A·f) ≤ 1",
        ),
        assumptions=(
            "Web members are connected directly to the legs of the chord angle, as in commentary 5.5.3.",
            "The length entered is the one the table names for the chosen case.",
        ),
        limitations=(
            "5.5.3 item 2 also asks for the torsional and flexural-torsional equivalent slenderness of GB 50017 "
            "for single angles; that check is not included. Auxiliary members (limit 200), tension members, battened "
            "or laced members (table 5.5.5) and guyed masts are not covered. ASCE 10 and EN 1993-3-1 annex G are not "
            "covered.",
        ),
        sources=(GB,),
        related=("mechanical/G-2302", "mechanical/G-2305", "mechanical/G-9004"),
        formula=_formula,
    )
)
