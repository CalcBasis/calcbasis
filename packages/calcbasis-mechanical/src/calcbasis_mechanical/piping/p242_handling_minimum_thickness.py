"""mechanical/P-242 — minimum wall thickness of large steel pipe for handling."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-242"
LIMIT_MM = 54.0 * 25.4
ADDEND_MM = 20.0 * 25.4

AWWA_M11_HANDLING = Source(
    title="AWWA Manual M11, Steel Pipe: A Guide for Design and Installation, chapter 4: handling check",
    license_status="method_cited",
    note="t = D/288 for pipe up to 54 in (1372 mm) inside diameter and t = (D + 20 in)/400 above that, the "
    "two traditional rules for the thinnest wall that survives shipping and laying without special "
    "bracing. Not checked against the manual: no readable public copy was found, and the two formulas are "
    "quoted from memory of its fourth edition. Later editions express the same idea as limits on D/t that "
    "depend on the lining and coating; check the edition your project uses.",
)


def _formula(v, ctx):
    d = v["inside_diameter"]
    small = d <= LIMIT_MM
    minimum = d / 288.0 if small else (d + ADDEND_MM) / 400.0
    out = {"minimum_thickness": minimum, "diameter_thickness_limit": d / minimum}
    t = v["wall_thickness"]
    if t is not None:
        out["diameter_thickness_ratio"] = d / t
        out["thickness_ratio"] = t / minimum
        if t < minimum:
            ctx.warn(
                "wall_thinner_than_handling_minimum",
                f"The wall of {t:g} mm is below the handling minimum of {minimum:.3g} mm. Thicken the wall or "
                "specify stulls and handling limits with the pipe maker.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Minimum wall thickness for handling",
        version="1.0.0",
        summary=(
            "Thinnest wall of large-diameter welded steel pipe that withstands shipping, handling and "
            "laying, by the traditional AWWA M11 rules D/288 and (D + 20 in)/400, with a check of a chosen "
            "wall and its D/t ratio."
        ),
        keywords=(
            "minimum wall thickness handling",
            "D/t ratio steel pipe",
            "AWWA M11 handling check",
            "D/288",
            "large diameter steel water pipe",
            "搬运最小壁厚",
            "径厚比",
            "大口径钢管",
        ),
        inputs=(
            Param(
                "inside_diameter",
                "Nominal inside diameter of the steel cylinder.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=300.0,
                range_reason="The rules were written for large welded steel water pipe; standard-weight pipe "
                "in smaller sizes is far thicker than they require.",
            ),
            Param(
                "wall_thickness",
                "Wall thickness chosen from pressure and external load design. Optional: when given it is "
                "compared with the handling minimum.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("minimum_thickness", "Minimum wall thickness for handling.", "mm", "t_min"),
            Output("thickness_ratio", "Chosen wall divided by the handling minimum.", "", "t/t_min"),
            Output("diameter_thickness_ratio", "D/t of the chosen wall.", "", "D/t"),
            Output("diameter_thickness_limit", "D/t at the handling minimum.", "", "(D/t)_max", intermediate=True),
        ),
        formulas=(
            "t_min = D/288 for D ≤ 1372 mm (54 in)",
            "t_min = (D + 508 mm)/400 for D > 1372 mm",
        ),
        assumptions=(
            "Welded steel pipe handled and laid with ordinary care and equipment.",
            "The larger of this thickness and the thickness for pressure and external load governs.",
        ),
        limitations=(
            "An empirical rule, not a stress calculation. Cement-mortar lined pipe is often held to lower "
            "D/t values to protect the lining; the pipe maker and the current manual edition decide.",
            "Thinner walls can be handled with stulls, strongbacks or spreader bars agreed with the maker.",
            "Not for ductile iron, concrete or plastic pipe.",
        ),
        sources=(AWWA_M11_HANDLING,),
        related=("mechanical/P-201", "mechanical/P-715", "mechanical/P-716"),
        formula=_formula,
    )
)
