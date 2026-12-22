"""mechanical/T-6011 — movement that pipes at a tank have to follow in an earthquake."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import OTHER_EDITIONS, api650, positive

CALC_ID = "mechanical/T-6011"


def _formula(v, ctx):
    ratio = v["anchorage_ratio"]
    if v["anchorage"] == "mechanical":
        up, down, side = 25.0, 13.0, 13.0
    else:
        if ratio is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a tank without anchors needs the anchorage ratio.",
                hint="Take anchorage_ratio from mechanical/T-6006.",
            )
        if ratio > 1.54:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a tank with an anchorage ratio above 1.54 is not stable without anchors.",
                hint="Anchor the tank first.",
            )
        up, side = (25.0 if ratio <= 0.785 else 100.0), 50.0
        down = 13.0 if v["foundation"] == "ringwall" else 25.0
    factor = 0.7 if v["design_short_acceleration"] < 0.1 else 1.0
    result = {
        "upward": factor * up,
        "downward": factor * down,
        "horizontal": factor * side,
    }
    plate = (v["annular_yield"], v["annular_width"], v["annular_thickness"])
    if any(x is not None for x in plate):
        if None in plate:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the uplift needs annular_yield, annular_width and annular_thickness together.",
                hint="Leave out all three for the table values alone.",
            )
        result["estimated_uplift"] = 12.10 * plate[0] * plate[1] ** 2 / plate[2]
        if v["anchorage"] == "self" and ratio > 0.785 and result["estimated_uplift"] > result["upward"]:
            ctx.warn("uplift_above_table", "The estimated uplift is larger than the smallest movement of the standard.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Seismic movement of tank pipe connections",
        version="1.0.0",
        summary=(
            "Smallest upward, downward and horizontal movement that pipes at a storage tank must take in an earthquake, and an "
            "estimate of the uplift of a tank without anchors."
        ),
        keywords=(
            "tank piping flexibility earthquake",
            "pipe displacement tank seismic",
            "tank uplift estimate",
            "储罐管道柔性 地震",
            "地震 接管位移",
            "储罐提离高度",
        ),
        inputs=(
            Param(
                "anchorage",
                "self for a tank without anchors, mechanical for one with anchor bolts or straps.",
                kind="choice",
                choices=("self", "mechanical"),
                default="self",
                default_reason="gives the larger movements",
            ),
            positive(
                "anchorage_ratio",
                "Anchorage ratio, from mechanical/T-6006, for a tank without anchors.",
                None,
                "J",
                required=False,
            ),
            Param(
                "foundation",
                "ringwall for a concrete ringwall or mat, berm for a foundation of compacted fill.",
                kind="choice",
                choices=("ringwall", "berm"),
                default="berm",
                default_reason="gives the larger movement",
            ),
            positive(
                "design_short_acceleration",
                "Design spectral value at short periods in g, from mechanical/T-6001.",
                None,
                "S_DS",
            ),
            positive(
                "annular_yield", "Yield strength of the annular plate, for the uplift.", "MPa", "F_y", required=False
            ),
            positive(
                "annular_width",
                "Ring width, from mechanical/T-6006, for the uplift.",
                "m",
                "L",
                required=False,
            ),
            positive(
                "annular_thickness", "Thickness of the annular plate, for the uplift.", "mm", "t_b", required=False
            ),
        ),
        outputs=(
            Output("upward", "Upward movement at the tank.", "mm", "u_1"),
            Output("downward", "Downward movement at the tank.", "mm", "u_2"),
            Output("horizontal", "Horizontal movement, radial and tangential.", "mm", "u_3"),
            Output("estimated_uplift", "Estimated largest uplift of a tank without anchors.", "mm", "y_u"),
        ),
        formulas=(
            "with anchors: u_1 = 25 mm, u_2 = 13 mm, u_3 = 13 mm",
            "without anchors: u_1 = 25 mm for J ≤ 0.785, else 100 mm; u_2 = 13 mm on a ringwall, 25 mm on a berm; u_3 = 50 mm",
            "all three times 0.7 for S_DS < 0.1",
            "y_u = 12.1·F_y·L²/t_b, F_y in MPa, L in m, t_b and y_u in mm",
        ),
        assumptions=("The movements are for allowable stress design, relative to the pipe support or the foundation.",),
        limitations=(
            OTHER_EDITIONS,
            "Without breaking, the pipes must take 1.4 times the deflection amplification factor times these movements.",
            "Settlement and movement of the pipe supports themselves come on top. For points high on the shell add the drift of the tank.",
        ),
        sources=(api650("Appendix E, E.7.3 with Table E-8", "Design movements and the estimate of the uplift."),),
        related=("mechanical/T-6006", "mechanical/T-6001"),
        formula=_formula,
    )
)
