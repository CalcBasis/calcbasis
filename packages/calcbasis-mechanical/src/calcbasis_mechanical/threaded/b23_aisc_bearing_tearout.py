"""mechanical/B-23 — bearing and tearout strength at a bolt hole to AISC 360."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._aisc import AISC_360_BOLTS, DESIGN_BASIS, available


def _formula(v, ctx):
    basis = v["design_basis"]
    d, t, f_u, clear = v["bolt_diameter"], v["plate_thickness"], v["plate_tensile_strength"], v["clear_distance"]
    limited = v["deformation"] == "limited"
    bearing = available((2.4 if limited else 3.0) * d * t * f_u, basis)
    tearout = available((1.2 if limited else 1.5) * clear * t * f_u, basis)
    governing = min(bearing, tearout)
    out = {
        "available_strength": governing,
        "bearing_strength": bearing,
        "tearout_strength": tearout,
        "full_bearing_clear_distance": 2.0 * d,
    }
    if tearout < bearing:
        ctx.warn(
            "tearout_governs",
            f"Tearout governs: the clear distance of {clear:g} mm is less than 2 bolt diameters ({2.0 * d:g} mm), "
            "which is what full bearing strength needs.",
        )
    if v["bolt_force"] is not None:
        out["utilization"] = v["bolt_force"] / governing
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The utilization is {out['utilization']:.2f}: the plate does not carry the bolt force given.",
            )
    return out


register(
    Calculation(
        id="mechanical/B-23",
        name="Bearing and tearout strength at bolt holes (AISC 360)",
        version="1.0.0",
        summary=(
            "Available strength of the connected material at one bolt hole to AISC 360, for standard, oversized "
            "and short-slotted holes: bearing on the hole wall and tearout of the material between the hole and "
            "the next hole or the edge, whichever is lower, in LRFD or ASD. The clear distance is measured in "
            "the direction of the force from the edge of the hole. Do this for each bolt and add the results; "
            "the bolt itself is checked in mechanical/B-22."
        ),
        keywords=(
            "AISC 360",
            "J3.10",
            "bearing strength",
            "tearout",
            "tear-out",
            "bolt hole",
            "clear distance",
            "lc",
            "LRFD",
            "ASD",
            "承压",
            "撕出",
            "美标",
        ),  # fmt: skip
        inputs=(
            Param(
                "bolt_diameter",
                "Nominal bolt diameter.",
                unit="mm",
                symbol="d",
                hard_min=3.0,
                hard_max=100.0,
                metric_thread=True,
            ),
            Param(
                "plate_thickness",
                "Thickness of the connected material being checked.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "plate_tensile_strength",
                "Specified minimum tensile strength of the connected material.",
                unit="MPa",
                symbol="F_u",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=300.0,
                soft_max=800.0,
                range_reason="Structural steels lie in this range.",
            ),
            Param(
                "clear_distance",
                "Clear distance in the direction of the force, from the edge of the hole to "
                "the edge of the next hole or to the edge of the material.",
                unit="mm",
                symbol="l_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "deformation",
                "limited: deformation at the bolt hole at service load is a design consideration (the usual "
                "case; factors 2.4 and 1.2). not_limited: it is not (factors 3.0 and 1.5). No default.",
                kind="choice",
                choices=("limited", "not_limited"),
            ),
            DESIGN_BASIS,
            Param(
                "bolt_force",
                "Required strength: force from the bolt on the material.",
                unit="N",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("available_strength", "Lower of bearing and tearout, φ·R_n or R_n/Ω.", "N"),
            Output("utilization", "bolt_force / available_strength (when the force is given).", "1"),
            Output("bearing_strength", "Available bearing strength.", "N"),
            Output("tearout_strength", "Available tearout strength.", "N"),
            Output("full_bearing_clear_distance", "Clear distance above which bearing governs, 2 · d.", "mm"),
        ),
        formulas=(
            "bearing: R_n = 2.4 · d · t · F_u (deformation limited) or 3.0 · d · t · F_u",
            "tearout: R_n = 1.2 · l_c · t · F_u (deformation limited) or 1.5 · l_c · t · F_u",
            "φ = 0.75 (LRFD),   Ω = 2.00 (ASD)",
        ),
        assumptions=(
            "Standard, oversized or short-slotted hole, or a long slot parallel to the force.",
            "The clear distance is entered directly: hole spacing minus the hole diameter, or edge distance "
            "minus half the hole diameter.",
        ),
        limitations=(
            "Long-slotted holes with the slot across the force have lower factors and are not covered.",
            "Minimum spacing and edge distance, block shear and the net section are not checked.",
        ),
        sources=(AISC_360_BOLTS,),
        related=("mechanical/B-21", "mechanical/B-22"),
        formula=_formula,
    )
)
