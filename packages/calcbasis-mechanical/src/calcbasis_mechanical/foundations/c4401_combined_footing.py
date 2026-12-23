"""mechanical/C-4401 — Rectangular combined footing for two columns."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._beam import Strip, static_forces
from ._gb import SCOPE_FREE as SCOPE
from ._gb import fhwa_soils, positive

CALC_ID = "mechanical/C-4401"


def _formula(v, ctx):
    q1, q2, n1, n2 = v["service_load_1"], v["service_load_2"], v["design_load_1"], v["design_load_2"]
    s, a, c1, c2 = v["spacing"], v["edge_distance"], v["column_length_1"] / 1000.0, v["column_length_2"] / 1000.0
    centre = a + q2 * s / (q1 + q2)
    length = 2.0 * centre
    if a < c1 / 2.0 * (1.0 - 1e-9) or s <= (c1 + c2) / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the columns overlap or stand over the edge.",
            hint="edge_distance goes to the middle of column 1.",
        )
    if length < (a + s + c2 / 2.0) * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a rectangle of {length:.4g} m about the resultant ends before column 2.",
            hint="Column 1 at the edge is too heavy. Use a trapezoid, or a strap beam to the inner column.",
        )
    needed = (q1 + q2) / (v["net_allowable_pressure"] * length)
    width = v["width"] if v["width"] is not None else needed
    use = 100.0 * needed / width
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("soil_pressure_exceeded", f"The width must be at least {needed:.4g} m.")
    strip = Strip(length, (a, a + s), (n1, n2), (0.0, 0.0))
    ends = strip.reaction(0.0), strip.reaction(length)
    if min(ends) < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: one end lifts off under the design loads.",
            hint="Check that the design loads belong to the service loads.",
        )
    left, right = static_forces(strip)
    top, place = strip.low_point(a, a + s, *right[0])

    def at(x: float) -> tuple[float, float]:
        force, about = strip.soil(0.0, x)
        return about - n1 * max(x - a, 0.0) - n2 * max(x - a - s, 0.0), force - n1 * (x > a) - n2 * (x > a + s)

    faces = [at(x) for x in (a - c1 / 2.0, a + c1 / 2.0, a + s - c2 / 2.0, a + s + c2 / 2.0)]
    bottom = max(0.0, *(m for m, _ in faces))
    result = {
        "length": length,
        "needed_width": needed,
        "soil_utilization": use,
        "service_pressure": (q1 + q2) / (length * width),
        "design_pressure": max(ends) / width,
        "top_moment": max(-top, 0.0),
        "top_place": place,
        "bottom_moment": bottom,
        "face_shear": max(abs(q) for _, q in faces),
        "resultant": centre,
    }
    for i, load, name in ((1, n1, "column_width_1"), (2, n2, "column_width_2")):
        out = (width - v[name] / 1000.0) / 2.0
        if out < 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the footing of {width:.4g} m is narrower than column {i}.",
                hint="Give a larger width.",
            )
        result[f"cross_moment_{i}"] = load / width * out * out / 2.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Rectangular combined footing for two columns",
        version="1.0.0",
        summary="Length and width of a rectangular footing below two columns whose loads act at its middle, with the moments and shears for the design of the concrete.",
        keywords=(
            "combined footing",
            "two columns",
            "resultant",
            "longitudinal moment",
            "transverse moment",
            "双柱联合基础",
            "联合基础",
            "合力重心",
            "双柱基础",
        ),
        inputs=(
            positive("service_load_1", "Load of column 1 without load factors.", "kN", "Q_1"),
            positive("design_load_1", "Load of column 1 with load factors.", "kN", "N_1"),
            positive("column_length_1", "Side of column 1 along the footing.", "mm", "c_1"),
            positive("column_width_1", "Side of column 1 across the footing.", "mm", "b_1"),
            positive("service_load_2", "Load of column 2 without load factors.", "kN", "Q_2"),
            positive("design_load_2", "Load of column 2 with load factors.", "kN", "N_2"),
            positive("column_length_2", "Side of column 2 along the footing.", "mm", "c_2"),
            positive("column_width_2", "Side of column 2 across the footing.", "mm", "b_2"),
            positive("spacing", "Distance between the middles of the two columns.", "m", "s"),
            positive("edge_distance", "Distance from the end of the footing to the middle of column 1.", "m", "a"),
            positive(
                "net_allowable_pressure",
                "Allowed soil pressure less the weight of the footing and of the soil on it.",
                "kPa",
                "q_a",
            ),
            positive("width", "Width of the footing. Without it, the width that the soil needs.", "m", "B", False),
        ),
        outputs=(
            Output("length", "Length that puts the middle of the footing below the resultant.", "m", "L"),
            Output("needed_width", "Width that the soil needs.", "m", "B_req"),
            Output("soil_utilization", "Needed over given width.", "percent", "η"),
            Output("service_pressure", "Soil pressure without load factors.", "kPa", "q_s"),
            Output("design_pressure", "Largest soil pressure with load factors.", "kPa", "q_u"),
            Output("top_moment", "Largest moment between the columns, with tension at the top.", "kN*m", "M_t"),
            Output("top_place", "Its distance from the end at column 1.", "m", "x_t"),
            Output("bottom_moment", "Largest moment at a column face, with tension at the bottom.", "kN*m", "M_b"),
            Output("face_shear", "Largest shear at a column face.", "kN", "V_f"),
            Output("cross_moment_1", "Moment across the footing at column 1.", "kN*m", "M_c1"),
            Output("cross_moment_2", "Moment across the footing at column 2.", "kN*m", "M_c2"),
            Output("resultant", "Distance of the resultant from the end at column 1.", "m", "x_r"),
        ),
        formulas=(
            "x_r = a + Q_2·s/(Q_1 + Q_2), L = 2·x_r",
            "B_req = (Q_1 + Q_2)/(q_a·L), η = B_req/B, q_s = (Q_1 + Q_2)/(B·L)",
            "p(x) = (N_1 + N_2)/L + 12·M_0·(x − L/2)/L³",
            "M_0 = N_1·(a − L/2) + N_2·(a + s − L/2)",
            "q_u = largest p/B",
            "M(x) = ∫ p·(x − t) dt − Σ N_i·(x − x_i), V(x) = ∫ p dt − Σ N_i",
            "M_t: smallest M between the columns, where V = 0; M_b, V_f: at the column faces",
            "M_ci = N_i/B·((B − b_i)/2)²/2",
        ),
        assumptions=(
            "The footing is stiff and the soil pressure varies in a straight line.",
            "The columns bring no moments.",
            "The design loads act as point loads at the middle of the columns.",
            "Across the footing each column load spreads evenly over the width.",
        ),
        limitations=(
            SCOPE,
            "The bars and the shear strength follow from the moments and shears by the code you use.",
            "The code says how wide the band of cross bars below each column is.",
            "Check punching around both columns as well.",
        ),
        sources=(fhwa_soils("Chapter 8, 8.2.7", "Combined footings and where they are used."),),
        related=(
            "mechanical/C-2104",
            "mechanical/C-4404",
            "mechanical/C-4405",
            "mechanical/C-4203",
        ),
        formula=_formula,
    )
)
