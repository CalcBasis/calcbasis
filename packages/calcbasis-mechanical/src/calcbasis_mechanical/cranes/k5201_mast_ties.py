"""mechanical/K-5201 — tie reactions of a tower crane mast."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import optional_zero, positive

CALC_ID = "mechanical/K-5201"


def moments(spans: list[float], wind: float, top: float, fixed: bool) -> list[float]:
    """Moments at the foot and at each tie by the three-moment equation; the last one is known."""
    count = len(spans)  # unknown: foot and all ties below the last one
    rows = []
    for i in range(count):
        if i == 0:
            rows.append([0.0, 2.0, 1.0, -wind * spans[0] ** 2 / 4.0] if fixed else [0.0, 1.0, 0.0, 0.0])
        else:
            left, right = spans[i - 1], spans[i]
            rows.append([left, 2.0 * (left + right), right, -wind * (left**3 + right**3) / 4.0])
    rows[-1][3] -= rows[-1][2] * top
    rows[-1][2] = 0.0
    for i in range(1, count):
        factor = rows[i][0] / rows[i - 1][1]
        rows[i][1] -= factor * rows[i - 1][2]
        rows[i][3] -= factor * rows[i - 1][3]
    result = [0.0] * count + [top]
    for i in reversed(range(count)):
        after = rows[i][2] * result[i + 1] if i + 1 < count else 0.0
        result[i] = (rows[i][3] - after) / rows[i][1]
    return result


def _formula(v, ctx):
    heights = [row["height"] for row in v["ties"]]
    if any(b <= a for a, b in zip(heights, heights[1:], strict=False)) or heights[-1] > v["mast_height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tie heights must rise from row to row and stay below the top of the mast.",
            hint="Start with the lowest tie. Heights count from the foot of the mast.",
        )
    wind = v["wind_load"]
    spans = [b - a for a, b in zip([0.0, *heights[:-1]], heights, strict=True)]
    free = v["mast_height"] - heights[-1]
    # The mast is a beam on end: sagging moments between the ties are positive.
    top = v["top_moment"] + v["top_force"] * free + wind * free**2 / 2.0
    knots = moments(spans, wind, -top, v["foot"] == "fixed")
    shear = []  # force of each span on its lower and upper end, positive to the right on the support
    for i, span in enumerate(spans):
        turn = (knots[i + 1] - knots[i]) / span
        shear.append((wind * span / 2.0 + turn, wind * span / 2.0 - turn))
    reactions = [a[1] + b[0] for a, b in zip(shear, shear[1:], strict=False)]
    reactions.append(shear[-1][1] + v["top_force"] + wind * free)
    foot = shear[0][0]
    largest = max(reactions, key=abs)
    result = {
        "top_tie": reactions[-1],
        "largest_tie": largest,
        "largest_index": 1.0 + reactions.index(largest),
        "top_tie_moment": top,
        "foot_moment": -knots[0],
        "foot_shear": foot,
        "free_height": free,
    }
    if len(reactions) > 1:
        result["next_tie"] = reactions[-2]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane mast ties: reactions and moments",
        version="1.0.0",
        summary="Horizontal force of each wall tie of a tower crane mast, moment and shear at the foot and moment at the highest tie, with the mast as a continuous beam under the loads from the top and wind.",
        keywords=(
            "tower crane tie-in force",
            "tower crane wall anchor reaction",
            "tower crane collar load",
            "mast continuous beam ties",
            "塔吊 附着 反力",
            "附墙 支座反力",
            "塔身 连续梁 附着",
        ),
        inputs=(
            Param(
                "ties",
                "One row for each tie, from the lowest to the highest.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(positive("height", "Height of the tie above the foot of the mast.", "m", "h_i"),),
            ),
            positive("mast_height", "Height above the foot where the loads from the top act.", "m", "H"),
            Param(
                "top_moment",
                "Moment from the jib, the load and the counterweight, second-order part included. Positive if it bends the mast the same way as the horizontal force.",
                unit="kN*m",
                symbol="M_t",
            ),
            optional_zero("top_force", "Horizontal force at the top.", "kN", "F_t", "none"),
            optional_zero(
                "wind_load", "Wind for each metre of mast, over the whole height.", "kN/m", "w", "no wind on the mast"
            ),
            Param(
                "foot",
                "fixed: the foundation holds the foot stiffly. hinged: the foot can turn, as for a frame on loose ballast.",
                kind="choice",
                choices=("fixed", "hinged"),
                default="fixed",
                default_reason="mast cast into its foundation",
            ),
        ),
        outputs=(
            Output("top_tie", "Force of the highest tie. Positive: it holds the mast against the loads.", "kN", "R_n"),
            Output("next_tie", "Force of the tie below it. Negative: it acts the other way.", "kN", "R_n1"),
            Output("largest_tie", "Largest tie force by amount.", "kN", "R_max"),
            Output("largest_index", "Tie with this force, counted from below.", "1", "i"),
            Output("top_tie_moment", "Moment of the mast at the highest tie.", "kN*m", "M_n"),
            Output(
                "foot_moment",
                "Moment at the foot. Positive in the sense of the moment at the highest tie.",
                "kN*m",
                "M_0",
            ),
            Output(
                "foot_shear", "Horizontal force of the foundation on the mast, positive against the loads.", "kN", "V_0"
            ),
            Output("free_height", "Free height above the highest tie.", "m", "c"),
        ),
        formulas=(
            "c = H − h_n, M_n = M_t + F_t·c + w·c²/2, l_i = h_i − h_(i−1)",
            "l_i·M_(i−1) + 2·(l_i + l_(i+1))·M_i + l_(i+1)·M_(i+1) = w·(l_i³ + l_(i+1)³)/4 at each lower tie",
            "Fixed foot: 2·M_0 + M_1 = w·l_1²/4; hinged foot: M_0 = 0",
            "R_i = w·(l_i + l_(i+1))/2 + (M_i − M_(i−1))/l_i − (M_(i+1) − M_i)/l_(i+1)",
            "R_n = w·l_n/2 + (M_n − M_(n−1))/l_n + F_t + w·c",
            "V_0 = w·l_1/2 − (M_1 − M_0)/l_1",
        ),
        assumptions=(
            "The mast has the same stiffness all along. The ties do not give way and do not hold moments.",
            "Loads, moment and ties lie in one plane.",
        ),
        limitations=(
            "Ties and walls that give way move force from the highest tie to the lower ones. A soft tie needs a model with springs.",
            "The second-order moment of the free part must be in the input.",
            "Torsion goes to the highest tie as well. Take it to the page on tie rods.",
            "Run it for the crane in service and in a storm, and for each stage of climbing.",
        ),
        sources=(
            Source(
                title="Three-moment equation (B. P. E. Clapeyron, 1857)",
                license_status="public_domain",
                note="Continuous beam with constant stiffness, compared with a beam model for this page.",
            ),
        ),
        related=("mechanical/K-5203", "mechanical/K-5003", "mechanical/G-3603"),
        formula=_formula,
    )
)
