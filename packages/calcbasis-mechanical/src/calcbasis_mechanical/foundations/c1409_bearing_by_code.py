"""mechanical/C-1409 — Bearing of concrete under a small loaded area (Eurocode 2, ACI, IS 456)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import ALPHA_CC, SCOPE_CODES, aci318, check_range, code_param, en1992, is456, strength_param
from ._gb import positive, zero

CALC_ID = "mechanical/C-1409"


def _formula(v, ctx):
    code, f = v["code"], v["concrete_strength"]
    check_range(code, f, None, CALC_ID)
    round_plate = v["shape"] == "circle"
    a, b = v["length"], v["width"]
    if round_plate != (b is None):
        raise CalcError(
            "invalid_value" if round_plate else "missing_input",
            f"{CALC_ID}: a rectangle needs length and width, a circle only length as its diameter.",
            hint="Set shape to match the loaded area.",
        )
    ca, cb, height = v["edge_length"], v["edge_width"], v["depth"]
    if round_plate:
        b, ca = a, min(ca, cb)
        cb = ca
    shape = math.pi / 4.0 if round_plate else 1.0
    if code == "en1992":
        scale = min(1.0 + 2.0 * ca / a, 1.0 + 2.0 * cb / b, 3.0)
        if height is not None:
            scale = min(scale, 1.0 + height / max(a, b))
        big_a, big_b, most = scale * a, scale * b, 3.0
        stress = v["long_term_factor"] * f / 1.5
    else:
        reach = min(ca, cb) if height is None else min(ca, cb, 2.0 * height)
        big_a, big_b, most = a + 2.0 * reach, b + 2.0 * reach, 2.0
        stress = 0.70 * 0.85 * f if code == "aci318_95" else 0.45 * f
    loaded, spread = shape * a * b, shape * big_a * big_b
    gain = min(math.sqrt(spread / loaded), most)
    capacity = gain * stress * loaded / 1e3
    use = 100.0 * v["load"] / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "overloaded",
            f"The concrete carries {capacity:.4g} kN, less than the load. Bars or dowels must carry the rest, or the area must grow.",
        )
    return {
        "capacity": capacity,
        "utilization": use,
        "gain": gain,
        "loaded_area": loaded,
        "spread_area": spread,
        "bearing_stress": stress,
        "excess": max(v["load"] - capacity, 0.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bearing of concrete under a small loaded area (Eurocode 2, ACI, IS 456)",
        version="1.0.0",
        summary="Load that concrete carries under a column, a pedestal or a plate, with the gain from the concrete around it, to three codes.",
        keywords=(
            "bearing strength of concrete",
            "partially loaded area",
            "sqrt(A2/A1)",
            "column bearing on footing",
            "base plate bearing",
            "concentrated load",
            "局部承压",
            "混凝土承压",
            "欧标局部受压",
            "美标承压",
            "柱底承压",
        ),
        inputs=(
            code_param(("en1992", "aci318_95", "is456")),
            positive("load", "Design load on the area, with the load factors.", "kN", "F"),
            Param(
                "shape",
                "Shape of the loaded area.",
                kind="choice",
                choices=("rectangle", "circle"),
                default="rectangle",
                default_reason="columns and base plates are mostly rectangular",
            ),
            positive("length", "First side of the loaded area, or its diameter.", "mm", "a"),
            positive("width", "Second side of the loaded area.", "mm", "b", False),
            zero(
                "edge_length",
                "Distance from the loaded area to the nearer edge of the concrete, along the first side.",
                "mm",
                "c_a",
                "0 means the load reaches the edge, the safe side",
            ),
            zero(
                "edge_width",
                "Distance to the nearer edge along the second side.",
                "mm",
                "c_b",
                "0 means the load reaches the edge, the safe side",
            ),
            positive(
                "depth", "Depth of the concrete below the load. Leave it out if the concrete is deep.", "mm", "h", False
            ),
            strength_param("of cylinders for EN 1992 and ACI, of cubes for IS 456."),
            ALPHA_CC,
        ),
        outputs=(
            Output("capacity", "Load that the concrete carries.", "kN", "F_u"),
            Output("utilization", "Load over the capacity.", "percent", "η"),
            Output("gain", "Gain from the concrete around the loaded area.", "1", "β"),
            Output("loaded_area", "Loaded area.", "mm**2", "A_1"),
            Output("spread_area", "Area to which the load spreads.", "mm**2", "A_2"),
            Output("bearing_stress", "Design bearing strength without the gain.", "MPa", "f_b"),
            Output("excess", "Load that bars or dowels must carry.", "kN", "F_s"),
        ),
        formulas=(
            "F_u = β·f_b·A_1, β = √(A_2/A_1), η = F/F_u",
            "EN 1992: f_b = α_cc·f_ck/1.5, β ≤ 3, A_2 = s²·A_1",
            "EN 1992: s = min(1 + 2·c_a/a, 1 + 2·c_b/b, 1 + h/max(a, b), 3)",
            "ACI: f_b = 0.70·0.85·f_ck, β ≤ 2; IS 456: f_b = 0.45·f_ck, β ≤ 2",
            "ACI and IS 456: A_2 = (a + 2·e)·(b + 2·e), e = min(c_a, c_b, 2·h)",
        ),
        assumptions=(
            "The load is spread evenly over the loaded area.",
            "EN 1992: the area A_2 has the shape and the centre of the loaded area (Figure 6.29).",
            "ACI and IS 456: A_2 is the base of a frustum inside the footing with sides of 1 vertical to 2 horizontal.",
        ),
        limitations=(
            SCOPE_CODES,
            "Areas of neighbouring loads must not overlap.",
            "Tension across the load path, punching and bending need their own checks.",
            "IS 456, 34.4.3, asks for bars or dowels of at least 0.5 % of the column area, and at least four bars, even if the concrete is enough.",
        ),
        sources=(
            en1992("6.7, expression 6.63, and 3.1.6", "Partially loaded areas."),
            aci318("9.3.2.4 and 10.17.1", "Bearing strength."),
            is456("34.4", "Bearing at the base of a column."),
        ),
        related=(
            "mechanical/C-1402",
            "mechanical/C-1408",
            "mechanical/C-4106",
        ),
        formula=_formula,
    )
)
