"""mechanical/B-21 — hole spacing, edge distances and bearing resistance to EN 1993-1-8."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from .b18_tension_shear import EN_1993_1_8

_TOL = 1e-9


def _formula(v, ctx):
    d, d0, t = v["bolt_diameter"], v["hole_diameter"], v["plate_thickness"]
    e1, e2, p1, p2 = v["end_distance"], v["edge_distance"], v["pitch"], v["gauge"]
    f_u, f_ub, gamma = v["plate_ultimate_strength"], v["bolt_ultimate_strength"], v["partial_factor"]
    if d0 < d:
        raise CalcError(
            "out_of_scope",
            "mechanical/B-21 does not apply to these inputs: the hole is smaller than the bolt. No result is returned.",
            hint="hole_diameter is the diameter of the hole, usually 1 to 3 mm more than the bolt.",
        )
    k1 = min(2.8 * e2 / d0 - 1.7, 2.5)
    if p2 is not None:
        k1 = min(k1, 1.4 * p2 / d0 - 1.7)
    if k1 <= 0.0:
        raise CalcError(
            "out_of_scope",
            "mechanical/B-21 does not apply to these inputs: the edge distance or gauge is so small that the "
            "bearing formula gives no resistance. No result is returned.",
            hint="Edge distance and gauge must be at least 1.2 and 2.4 hole diameters.",
        )
    strength_ratio = f_ub / f_u
    alpha_end = min(e1 / (3.0 * d0), strength_ratio, 1.0)
    # Normal round holes: up to 2 mm clearance to M24, 3 mm above. Anything larger is taken as oversized.
    oversized = d0 - d > (2.0 if d <= 24.0 else 3.0) + _TOL
    hole_factor = 0.8 if oversized else 1.0
    base = hole_factor * k1 * f_u * d * t / gamma
    out = {
        "min_end_distance": 1.2 * d0,
        "min_edge_distance": 1.2 * d0,
        "min_pitch": 2.2 * d0,
        "min_gauge": 2.4 * d0,
        "k1": k1,
        "hole_factor": hole_factor,
        "alpha_b_end": alpha_end,
        "bearing_resistance_end": alpha_end * base,
    }
    governing = alpha_end * base
    below = []
    if e1 < 1.2 * d0 * (1.0 - _TOL):
        below.append("end_distance")
    if e2 < 1.2 * d0 * (1.0 - _TOL):
        below.append("edge_distance")
    if p1 is not None:
        alpha_inner = min(p1 / (3.0 * d0) - 0.25, strength_ratio, 1.0)
        if alpha_inner <= 0.0:
            raise CalcError(
                "out_of_scope",
                "mechanical/B-21 does not apply to these inputs: the pitch is so small that the bearing formula "
                "gives no resistance. No result is returned.",
                hint="The pitch must be at least 2.2 hole diameters.",
            )
        out["alpha_b_inner"] = alpha_inner
        out["bearing_resistance_inner"] = alpha_inner * base
        governing = min(governing, alpha_inner * base)
        if p1 < 2.2 * d0 * (1.0 - _TOL):
            below.append("pitch")
    if p2 is not None and p2 < 2.4 * d0 * (1.0 - _TOL):
        below.append("gauge")
    out["bearing_resistance"] = governing
    if below:
        ctx.warn(
            "below_minimum_spacing",
            f"Below the minimum of EN 1993-1-8: {', '.join(below)}. The joint layout is not permitted as it is.",
        )
    if oversized:
        ctx.warn(
            "oversized_hole",
            f"The hole is {d0 - d:g} mm larger than the bolt, more than a normal round hole (2 mm up to M24, "
            "3 mm above). It is treated as oversized: the bearing resistances returned already include the "
            "factor 0.8 of EN 1993-1-8 Table 3.4.",
        )
    if v["bearing_force"] is not None:
        out["utilization"] = v["bearing_force"] / governing
        if out["utilization"] > 1.0:
            ctx.warn(
                "resistance_exceeded",
                f"The bearing utilization is {out['utilization']:.2f}: the plate does not carry the force given.",
            )
    return out


register(
    Calculation(
        id="mechanical/B-21",
        name="Hole spacing, edge distances and bearing resistance (EN 1993-1-8)",
        version="1.1.0",
        summary=(
            "Checks the layout of bolt holes in a plate against the minimum end distance, edge distance, pitch "
            "and gauge of Eurocode 3, and returns the design bearing resistance of the plate at an end bolt and "
            "at an inner bolt. The bearing resistance depends on the layout, so both are done together. "
            "Distances are measured from hole centres; end distance and pitch are in the direction of the "
            "force, edge distance and gauge across it."
        ),
        keywords=(
            "Eurocode 3",
            "EN 1993-1-8",
            "bearing resistance",
            "Fb,Rd",
            "edge distance",
            "end distance",
            "pitch",
            "gauge",
            "hole spacing",
            "bolt spacing",
            "e1",
            "e2",
            "p1",
            "p2",
            "孔距",
            "边距",
            "端距",
            "承压承载力",
            "螺栓间距",
        ),  # fmt: skip
        inputs=(
            Param(
                "bolt_diameter",
                "Nominal bolt diameter d.",
                unit="mm",
                symbol="d",
                hard_min=3.0,
                hard_max=100.0,
                metric_thread=True,
            ),
            Param(
                "hole_diameter",
                "Hole diameter d_0. No default: the clearance depends on the hole class.",
                unit="mm",
                symbol="d_0",
                hard_min=3.0,
                hard_max=110.0,
            ),
            Param(
                "plate_thickness",
                "Thickness of the plate being checked.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "end_distance",
                "Hole centre to the end of the plate, in the direction of the force.",
                unit="mm",
                symbol="e_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "edge_distance",
                "Hole centre to the edge of the plate, across the force.",
                unit="mm",
                symbol="e_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pitch",
                "Spacing of holes in the direction of the force (when there is more than one row).",
                unit="mm",
                symbol="p_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gauge",
                "Spacing of holes across the force (when there is more than one line).",
                unit="mm",
                symbol="p_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plate_ultimate_strength",
                "Ultimate tensile strength of the plate.",
                unit="MPa",
                symbol="f_u",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=300.0,
                soft_max=750.0,
                range_reason="Structural steels S235 to S460 lie in this range.",
            ),
            Param(
                "bolt_ultimate_strength",
                "Ultimate tensile strength of the bolt (mechanical/B-10).",
                unit="MPa",
                symbol="f_ub",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=400.0,
                soft_max=1000.0,
                range_reason="Classes 4.6 to 10.9.",
            ),
            Param(
                "partial_factor",
                "Partial factor γ_M2.",
                symbol="γ_M2",
                default=1.25,
                default_reason="Recommended value of EN 1993-1-8; the National Annex may set another.",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "bearing_force",
                "Design force on the plate from one bolt.",
                unit="N",
                symbol="F_v,Ed",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("bearing_resistance", "Governing design bearing resistance per bolt.", "N", "F_b,Rd"),
            Output("utilization", "bearing_force / bearing_resistance (when the force is given).", "1"),
            Output("bearing_resistance_end", "Bearing resistance at an end bolt.", "N"),
            Output("bearing_resistance_inner", "Bearing resistance at an inner bolt (when pitch is given).", "N"),
            Output("min_end_distance", "Minimum end distance, 1.2 · d_0.", "mm"),
            Output("min_edge_distance", "Minimum edge distance, 1.2 · d_0.", "mm"),
            Output("min_pitch", "Minimum pitch, 2.2 · d_0.", "mm"),
            Output("min_gauge", "Minimum gauge, 2.4 · d_0.", "mm"),
            Output("k1", "Factor k_1 for the distances across the force.", "1", "k_1", intermediate=True),
            Output(
                "hole_factor",
                "0.8 when the hole is oversized (clearance above 2 mm up to M24, 3 mm above), otherwise 1. Already included in the resistances.",
                "1",
                "k_h",
                intermediate=True,
            ),
            Output("alpha_b_end", "Factor α_b at an end bolt.", "1", intermediate=True),
            Output("alpha_b_inner", "Factor α_b at an inner bolt.", "1", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "F_b,Rd = k_h · k_1 · α_b · f_u · d · t / γ_M2;   k_h = 0.8 for oversized holes, otherwise 1",
            "α_b = min(α_d, f_ub / f_u, 1);   α_d = e_1 / (3·d_0) at an end bolt, p_1 / (3·d_0) − 1/4 at an inner bolt",
            "k_1 = min(2.8 · e_2 / d_0 − 1.7, 1.4 · p_2 / d_0 − 1.7, 2.5)",
            "minima: e_1, e_2 ≥ 1.2·d_0;   p_1 ≥ 2.2·d_0;   p_2 ≥ 2.4·d_0",
        ),
        assumptions=(
            "Normal round holes; the plate is in bearing in the direction of end_distance and pitch.",
            "k_1 is taken for a bolt next to the edge, the lower value; it is used for all bolts.",
        ),
        limitations=(
            "Maximum spacings (for corrosion and local buckling), staggered holes and slotted holes are not checked.",
            "Block tearing and the net-section resistance of the plate are not included.",
            "Single lap joints with one bolt row and countersunk bolts have further limits that are not applied.",
        ),
        sources=(EN_1993_1_8,),
        related=("mechanical/B-12", "mechanical/B-19"),
        formula=_formula,
    )
)
