"""mechanical/C-4402 — Trapezoidal combined footing for two columns."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import positive, statics

CALC_ID = "mechanical/C-4402"
SCOPE = (
    "Statics with a straight line of soil pressure. It is not tied to one code; regional codes may set other limits."
)
_NODES = ((-math.sqrt(0.6), 5.0 / 9.0), (0.0, 8.0 / 9.0), (math.sqrt(0.6), 5.0 / 9.0))


def _formula(v, ctx):
    q1, q2, n1, n2 = v["service_load_1"], v["service_load_2"], v["design_load_1"], v["design_load_2"]
    s, a, e = v["spacing"], v["edge_distance_1"], v["edge_distance_2"]
    c1, c2 = v["column_length_1"] / 1000.0, v["column_length_2"] / 1000.0
    if a < c1 / 2.0 * (1.0 - 1e-9) or e < c2 / 2.0 * (1.0 - 1e-9) or s <= (c1 + c2) / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the columns overlap or stand over an end.",
            hint="Both edge distances go to the middle of the column.",
        )
    length = a + s + e
    centre = a + q2 * s / (q1 + q2)
    place = 3.0 * centre / length
    if not 1.0 + 1e-9 < place < 2.0 - 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the loads act at {centre / length:.4g} of the length; a trapezoid reaches only 1/3 to 2/3.",
            hint="Make the footing longer at the heavy column, or use a strap beam (mechanical/C-4403).",
        )
    area = (q1 + q2) / v["net_allowable_pressure"]
    if v["area"] is not None:
        if v["area"] < area * (1.0 - 1e-9):
            ctx.warn("soil_pressure_exceeded", f"The footing needs at least {area:.4g} m2.")
        area = v["area"]
    b1, b2 = 2.0 * area / length * (2.0 - place), 2.0 * area / length * (place - 1.0)
    inertia = length**3 * (b1 * b1 + 4.0 * b1 * b2 + b2 * b2) / (36.0 * (b1 + b2))
    turning = n1 * (a - centre) + n2 * (a + s - centre)

    def pressure(x: float) -> float:
        return (n1 + n2) / area + turning * (x - centre) / inertia

    if min(pressure(0.0), pressure(length)) < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: one end lifts off under the design loads.",
            hint="Check that the design loads belong to the service loads.",
        )

    def at(x: float) -> tuple[float, float]:
        force = about = 0.0
        for node, weight in _NODES:
            t = x / 2.0 * (1.0 + node)
            part = weight * x / 2.0 * pressure(t) * (b1 + (b2 - b1) * t / length)
            force, about = force + part, about + part * (x - t)
        return about - n1 * max(x - a, 0.0) - n2 * max(x - a - s, 0.0), force - n1 * (x > a) - n2 * (x > a + s)

    low, high = a * (1.0 + 1e-12), a + s
    if at(low)[1] >= 0.0 or at(high)[1] <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the shear does not change its sign between the columns.",
            hint="One end reaches out too far. Shorten it.",
        )
    for _ in range(100):
        middle = (low + high) / 2.0
        if at(middle)[1] < 0.0:
            low = middle
        else:
            high = middle
    faces = [at(x) for x in (a - c1 / 2.0, a + c1 / 2.0, a + s - c2 / 2.0, a + s + c2 / 2.0)]
    return {
        "width_1": b1,
        "width_2": b2,
        "length": length,
        "footing_area": area,
        "resultant": centre,
        "service_pressure": (q1 + q2) / area,
        "design_pressure": max(pressure(0.0), pressure(length)),
        "top_moment": max(-at(low)[0], 0.0),
        "top_place": low,
        "bottom_moment": max(0.0, *(m for m, _ in faces)),
        "face_shear": max(abs(f) for _, f in faces),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Trapezoidal combined footing for two columns",
        version="1.0.0",
        summary="Widths of both ends of a trapezoidal footing below two columns, so that its middle lies below the loads, with the moments and shears for the design of the concrete.",
        keywords=(
            "one footing for two columns with different loads",
            "两根柱子共用一个基础",
            "两根柱子荷载不一样 共用基础",
            "trapezoidal footing",
            "combined footing",
            "two columns",
            "footing at the property line",
            "tapered footing",
            "longitudinal moment",
            "梯形联合基础",
            "双柱联合基础",
            "梯形基础",
            "联合基础",
            "边柱基础",
            "合力重心",
        ),
        inputs=(
            positive("service_load_1", "Load of column 1 without load factors.", "kN", "Q_1"),
            positive("design_load_1", "Load of column 1 with load factors.", "kN", "N_1"),
            positive("service_load_2", "Load of column 2 without load factors.", "kN", "Q_2"),
            positive("design_load_2", "Load of column 2 with load factors.", "kN", "N_2"),
            positive("spacing", "Distance between the middles of the two columns.", "m", "s"),
            positive("edge_distance_1", "From the middle of column 1 to the end of the footing beside it.", "m", "a_1"),
            positive("edge_distance_2", "From the middle of column 2 to the other end.", "m", "a_2"),
            positive("column_length_1", "Side of column 1 along the footing.", "mm", "c_1"),
            positive("column_length_2", "Side of column 2 along the footing.", "mm", "c_2"),
            positive(
                "net_allowable_pressure",
                "Allowed soil pressure less the weight of the footing and of the soil on it.",
                "kPa",
                "q_a",
            ),
            positive("area", "Area of the footing. Without it, the area that the soil needs.", "m**2", "A", False),
        ),
        outputs=(
            Output("width_1", "Width of the end beside column 1.", "m", "B_1"),
            Output("width_2", "Width of the end beside column 2.", "m", "B_2"),
            Output("length", "Length of the footing.", "m", "L"),
            Output("footing_area", "Area of the footing.", "m**2", "A"),
            Output("resultant", "Distance of the resultant from end 1.", "m", "x_r"),
            Output("service_pressure", "Soil pressure without load factors.", "kPa", "q_s"),
            Output("design_pressure", "Largest soil pressure with load factors.", "kPa", "q_u"),
            Output("top_moment", "Largest moment between the columns, with tension at the top.", "kN*m", "M_t"),
            Output("top_place", "Its distance from end 1.", "m", "x_t"),
            Output("bottom_moment", "Largest moment at a column face, with tension at the bottom.", "kN*m", "M_b"),
            Output("face_shear", "Largest shear at a column face.", "kN", "V_f"),
        ),
        formulas=(
            "L = a_1 + s + a_2, x_r = a_1 + Q_2·s/(Q_1 + Q_2), A = (Q_1 + Q_2)/q_a",
            "B_1 = 2·A/L·(2 − 3·x_r/L), B_2 = 2·A/L·(3·x_r/L − 1)",
            "I = L³·(B_1² + 4·B_1·B_2 + B_2²)/(36·(B_1 + B_2))",
            "q(x) = (N_1 + N_2)/A + (Σ N_i·(x_i − x_r))·(x − x_r)/I",
            "M(x) = ∫ q·B·(x − t) dt − Σ N_i·(x − x_i), V(x) = ∫ q·B dt − Σ N_i",
        ),
        assumptions=(
            "The footing is stiff and the soil pressure varies in a straight line.",
            "The columns bring no moments and stand on the middle line.",
            "The design loads act as point loads at the middle of the columns.",
        ),
        limitations=(
            SCOPE,
            "The bars and the shear strength follow from the moments and shears by the code you use.",
            "Check punching around both columns and the bending across the footing as well.",
            "A width that is too narrow for its column needs a larger area or other end distances.",
        ),
        sources=(statics,),
        related=(
            "mechanical/C-4401",
            "mechanical/C-4403",
            "mechanical/C-2008",
        ),
        formula=_formula,
    )
)
