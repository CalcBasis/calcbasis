"""mechanical/J-6602 — shear and notches in a timber beam (IS 883)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_SCOPE, is883, missing, scope_error

CALC_ID = "mechanical/J-6602"


def _shear(v) -> float:
    if v["shear_force"] is not None:
        return v["shear_force"]
    points = v["point_loads"] or []
    if v["uniform_load"] == 0.0 and not points:
        raise missing(CALC_ID, "there is no load.", "Give shear_force, uniform_load or point_loads.")
    if v["span"] is None:
        raise missing(CALC_ID, "the loads need span.", "Give the span of the beam.")
    span, depth = v["span"], v["depth"] / 1000.0
    if span <= 2.0 * depth:
        raise scope_error(CALC_ID, "the span must be above 2 depths.", "Give shear_force for so short a beam.")
    total = v["uniform_load"] / 2.0 * (1.0 - 2.0 * depth / span)
    for point in points:
        if point["distance"] >= span:
            raise scope_error(CALC_ID, "a point load lies outside the span.", "Give its distance from the support.")
        square = (point["distance"] / depth) ** 2
        total += 10.0 * point["load"] * (span - point["distance"]) * square / (9.0 * span * (2.0 + square))
    return total


def _formula(v, ctx):
    depth, cut = v["depth"], v["notch_depth"]
    counted = depth
    if v["notch"] != "none":
        if cut is None:
            raise missing(CALC_ID, "a notch needs notch_depth.", "Give its depth.")
        if cut >= depth:
            raise scope_error(CALC_ID, "the notch cuts the beam through.", "Give a notch below the depth.")
        if cut > depth / 5.0 * (1.0 + 1e-9):
            ctx.warn("deep_notch", "Notches should be at most a fifth of the depth; the code asks for a closer check.")
        if v["notch"] == "bottom":
            counted = (depth - cut) ** 2 / depth
        else:
            if v["notch_length"] is None:
                raise missing(CALC_ID, "a notch in the upper face needs notch_length.", "Give its length.")
            counted = depth - cut * min(v["notch_length"] / depth, 1.0)
    force = _shear(v)
    capacity = v["shear_strength"] * v["width"] * counted / 1500.0
    stress = 1500.0 * force / (v["width"] * counted)
    if force > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The shear stress is above the permissible one.")
    return {
        "utilization": force / capacity,
        "shear_stress": stress,
        "counted_shear": force,
        "counted_depth": counted,
        "capacity": capacity,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear and notches in a timber beam (IS 883)",
        version="1.0.0",
        summary="Horizontal shear stress in a rectangular timber beam from loads near and far from the support, with a notch in its lower or upper face.",
        keywords=(
            "shear",
            "horizontal shear",
            "notch",
            "notched beam",
            "reaction",
            "受剪",
            "水平剪应力",
            "切口",
            "木梁",
            "IS 883",
            "timber",
            "India",
            "permissible stress",
            "木结构",
            "印度规范",
        ),
        inputs=(
            Param("width", "Width of the beam.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the beam.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "shear_strength",
                "Permissible horizontal shear, from mechanical/J-5201.",
                unit="MPa",
                symbol="f_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_force",
                "Shear force, if you know it. It takes the place of the loads.",
                unit="kN",
                symbol="V_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "span",
                "Span, for the loads below.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "uniform_load",
                "Total even load on the beam.",
                unit="kN",
                symbol="W",
                required=False,
                default=0.0,
                default_reason="no even load",
                hard_min=0.0,
            ),
            Param(
                "point_loads",
                "Point loads on the beam.",
                kind="table",
                fields=(
                    Param("load", "The load.", unit="kN", symbol="C", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "distance",
                        "Distance from the support that is checked.",
                        unit="m",
                        symbol="x",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=20,
                required=False,
            ),
            Param(
                "notch",
                "bottom: in the tension face at the support. top: in the upper face at the support.",
                kind="choice",
                choices=("none", "bottom", "top"),
                required=False,
                default="none",
                default_reason="a whole beam",
            ),
            Param(
                "notch_depth",
                "Depth of the notch.",
                unit="mm",
                symbol="D_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "notch_length",
                "Length of a top notch from the inner edge of the support to its far end.",
                unit="mm",
                symbol="e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("shear_stress", "Horizontal shear stress.", "MPa", "H"),
            Output("counted_shear", "Shear force that counts.", "kN", "V"),
            Output("counted_depth", "Depth of a whole beam with the same stress.", "mm", "D_e"),
            Output("capacity", "Permissible shear force.", "kN", "V_p"),
        ),
        formulas=(
            "H = 3·V/(2·b·D)",
            "bottom notch: H = 3·V·D/(2·b·D_1²), D_1 = D - D_2",
            "top notch, e ≥ D: H = 3·V/(2·b·D_1)",
            "top notch, e < D: H = 3·V/(2·b·(D - D_2·e/D))",
            "even load: V = W/2·(1 - 2·D/l)",
            "point load: V = 10·C·(l - x)·(x/D)²/(9·l·(2 + (x/D)²))",
        ),
        assumptions=(
            "A rectangular beam on two supports.",
            "The load acts on the upper face, so that a load near the support passes straight into it.",
        ),
        limitations=(
            IS_SCOPE,
            "Loads that hang from the beam near a support need the full reaction: give shear_force.",
            "A notch may reach at most a sixth of the span from the support.",
        ),
        sources=(
            is883(
                "7.5.7.1 to 7.5.7.4",
                "Shear stress, notches and the shear force that counts. The equations were read from a scan of the 1994 edition; the text of 2016 has the same clauses.",
            ),
        ),
        related=(
            "mechanical/J-6601",
            "mechanical/J-6603",
            "mechanical/J-6103",
        ),
        formula=_formula,
    )
)
