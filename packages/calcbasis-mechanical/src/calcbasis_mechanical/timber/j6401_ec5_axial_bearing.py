"""mechanical/J-6401 — timber in tension, compression and bearing across the grain (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, en1995, missing, scope_error

CALC_ID = "mechanical/J-6401"


_BEARING = {
    ("continuous", "softwood_solid"): 1.25,
    ("continuous", "softwood_glulam"): 1.5,
    ("discrete", "softwood_solid"): 1.5,
    ("discrete", "softwood_glulam"): 1.75,
}


def _formula(v, ctx):
    factor = 1.0
    if v["stress"] == "bearing":
        length, clear = v["contact_length"], v["clear_distance"]
        if length is None:
            raise missing(CALC_ID, "bearing needs contact_length.", "Give the length of the support along the grain.")
        spread = min(30.0, length, v["end_distance"])
        spread += min(30.0, length, *([] if clear is None else [clear / 2.0]))
        area = v["width"] * (length + spread)
        if clear is None or clear >= 2.0 * v["depth"]:
            factor = _BEARING.get((v["support"], v["wood"]), 1.0)
            if (v["support"], v["wood"]) == ("discrete", "softwood_glulam") and length > 400.0:
                factor = 1.0
    else:
        area = v["width"] * v["depth"] - v["hole_area"]
        if area <= 0.0:
            raise scope_error(CALC_ID, "the holes take the whole section.", "Check hole_area.")
    stress = 1000.0 * v["force"] / area
    use = stress / (factor * v["strength"])
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The stress is above the design strength.")
    return {
        "utilization": use,
        "stress_value": stress,
        "capacity": factor * v["strength"] * area / 1000.0,
        "effective_area": area,
        "bearing_factor": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber in tension, compression and bearing across the grain (Eurocode 5)",
        version="1.0.0",
        summary="Stress along the grain in tension or short compression, and bearing across the grain with the spread length and the factor k_c,90.",
        keywords=(
            "tension parallel to grain",
            "compression parallel to grain",
            "compression perpendicular to grain",
            "bearing",
            "kc90",
            "effective contact length",
            "横纹承压",
            "顺纹受拉",
            "顺纹受压",
            "Eurocode 5",
            "EN 1995",
            "timber",
            "wood",
            "欧标木结构",
        ),
        inputs=(
            Param(
                "stress",
                "tension or compression along the grain, or bearing across it.",
                kind="choice",
                choices=("tension", "compression", "bearing"),
            ),
            Param("force", "Design force.", unit="kN", symbol="F", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "strength",
                "Design strength for this stress, from mechanical/J-5101.",
                unit="MPa",
                symbol="f_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the member or contact area across the grain.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("depth", "Depth of the member.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "hole_area",
                "Area lost to holes and notches in the section.",
                unit="mm**2",
                symbol="A_h",
                required=False,
                default=0.0,
                default_reason="no holes",
                hard_min=0.0,
            ),
            Param(
                "contact_length",
                "Length of the contact area along the grain. Needed for bearing.",
                unit="mm",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_distance",
                "Distance from the contact area to the end of the member; 0 at the end.",
                unit="mm",
                symbol="a",
                required=False,
                default=0.0,
                default_reason="support at the end of the beam",
                hard_min=0.0,
            ),
            Param(
                "clear_distance",
                "Clear distance to the next load or support on the same or other face. Without it nothing else is near.",
                unit="mm",
                symbol="l_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "support",
                "continuous: the member lies on a sill over its length. discrete: it stands on separate supports.",
                kind="choice",
                choices=("continuous", "discrete"),
                required=False,
                default="discrete",
                default_reason="a beam on two supports",
            ),
            Param(
                "wood",
                "softwood_solid, softwood_glulam or other. Only softwood gets a factor above 1.",
                kind="choice",
                choices=("softwood_solid", "softwood_glulam", "other"),
                required=False,
                default="other",
                default_reason="no increase",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. The member is safe up to 1.", "1", "U"),
            Output("stress_value", "Design stress.", "MPa", "σ_d"),
            Output("capacity", "Largest design force.", "kN", "F_Rd"),
            Output("effective_area", "Area that counts.", "mm**2", "A_ef"),
            Output("bearing_factor", "Factor for bearing across the grain.", "1", "k_c,90"),
        ),
        formulas=(
            "along the grain: σ_d = F/(b·h - A_h) ≤ f_d",
            "across the grain: σ_d = F/(b·l_ef) ≤ k_c,90·f_d",
            "l_ef = l + min(30, a, l) + min(30, l, l_1/2) (mm)",
            "k_c,90 = 1.25, 1.5 (sill: solid, glulam), 1.5, 1.75 (separate supports) for softwood with l_1 ≥ 2·h, else 1",
        ),
        assumptions=(
            "The force acts in the middle of the section.",
            "The timber runs on past the contact area on the inner side by 30 mm or more.",
            "Glulam on a support longer than 400 mm gets no increase.",
        ),
        limitations=(
            EC5_SCOPE,
            "Compression here has no buckling; use mechanical/J-6406 for columns.",
            "Holes for tension joints also need the checks for the joint itself.",
            "The code limits the denting only through the strength; a visible dent of a few millimetres is possible.",
        ),
        sources=(en1995("6.1.2, 6.1.4, 6.1.5, Figure 6.2", "Equations 6.1 to 6.4, contact length and k_c,90."),),
        related=(
            "mechanical/J-6406",
            "mechanical/J-5101",
            "mechanical/J-6404",
            "mechanical/J-6405",
        ),
        formula=_formula,
    )
)
