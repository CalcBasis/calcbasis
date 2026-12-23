"""mechanical/C-9509 — Quantities of a foundation: concrete, formwork, pit and backfill."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import geometry, not_negative, positive, zero

CALC_ID = "mechanical/C-9509"
SCOPE = "Plain geometry, not tied to one code or to the rules of one bill of quantities."


def _formula(v, ctx):
    boxes, count = v["boxes"], v["count"]
    if any(min(r["length"], r["width"], r["height"]) <= 0.0 for r in boxes):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: a box needs three sides above zero.", hint="Check the rows of boxes."
        )
    for below, box in zip(boxes, boxes[1:], strict=False):
        if box["length"] > below["length"] * (1.0 + 1e-9) or box["width"] > below["width"] * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a box is wider than the one below it.",
                hint="Start with the lowest box. Each box must fit on the one below.",
            )
    a, b = boxes[0]["length"], boxes[0]["width"]
    concrete = sum(r["length"] * r["width"] * r["height"] for r in boxes)
    form = sum(2.0 * (r["length"] + r["width"]) * r["height"] for r in boxes)
    edge, space, slope = v["blinding_overhang"], v["working_space"], v["side_slope"]
    if space < edge * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the blinding is wider than the pit.",
            hint="working_space counts from the edge of the foundation and must be at least blinding_overhang.",
        )
    blinding = (a + 2.0 * edge) * (b + 2.0 * edge) * v["blinding_thickness"]
    pit = v["depth"] + v["blinding_thickness"]
    bottom_a, bottom_b = a + 2.0 * space, b + 2.0 * space
    dug = bottom_a * bottom_b * pit + slope * (bottom_a + bottom_b) * pit**2 + 4.0 / 3.0 * slope**2 * pit**3
    buried, level = 0.0, 0.0
    for r in boxes:
        buried += r["length"] * r["width"] * min(max(v["depth"] - level, 0.0), r["height"])
        level += r["height"]
    top_a, top_b = bottom_a + 2.0 * slope * pit, bottom_b + 2.0 * slope * pit
    result = {
        "concrete_volume": count * concrete,
        "blinding_volume": count * blinding,
        "formwork_area": count * form,
        "excavation_volume": count * dug,
        "backfill_volume": count * (dug - blinding - buried),
        "pit_top_length": top_a,
        "pit_top_width": top_b,
        "pit_depth": pit,
        "foundation_height": level,
    }
    if v["steel_content"] is not None:
        result["steel_mass"] = count * concrete * v["steel_content"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Quantities of a foundation: concrete, formwork, pit and backfill",
        version="1.0.0",
        summary="Concrete, blinding, formwork, steel, excavation and backfill of a foundation made of stacked boxes in a pit with straight or sloped sides.",
        keywords=(
            "dig out soil",
            "stepped footing",
            "挖土方",
            "quantity take-off",
            "concrete volume",
            "formwork area",
            "excavation volume",
            "backfill",
            "blinding",
            "footing pit",
            "工程量",
            "混凝土方量",
            "模板面积",
            "土方开挖",
            "回填土",
            "基坑放坡",
            "垫层混凝土",
            "钢筋用量",
            "独立基础",
        ),
        inputs=(
            Param(
                "boxes",
                "Boxes of concrete from the bottom to the top.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    Param("length", "Length of the box.", unit="m", symbol="a_i", hard_min=0.0),
                    Param("width", "Width of the box.", unit="m", symbol="b_i", hard_min=0.0),
                    Param("height", "Height of the box.", unit="m", symbol="h_i", hard_min=0.0),
                ),
            ),
            not_negative("depth", "Depth of the underside of the foundation below the ground.", "m", "d"),
            zero("blinding_thickness", "Thickness of the blinding concrete.", "m", "t_b", "no blinding"),
            zero(
                "blinding_overhang",
                "Blinding beyond the foundation on each side.",
                "m",
                "e_b",
                "the blinding ends with the foundation",
            ),
            not_negative("working_space", "Space between the foundation and the foot of the pit side.", "m", "c"),
            zero("side_slope", "Slope of the pit side, horizontal over vertical.", "1", "k", "vertical sides"),
            positive("steel_content", "Reinforcement in a cubic metre of concrete.", "kg/m**3", "ρ_s", False),
            Param(
                "count",
                "Number of equal foundations, each in its own pit.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1.0,
                default=1.0,
                default_reason="one foundation",
            ),
        ),
        outputs=(
            Output("concrete_volume", "Concrete of the foundations, without blinding.", "m**3", "V_c"),
            Output("blinding_volume", "Blinding concrete.", "m**3", "V_b"),
            Output("formwork_area", "Sides of all boxes.", "m**2", "A_f"),
            Output("excavation_volume", "Soil to dig out, measured in the ground.", "m**3", "V_e"),
            Output("backfill_volume", "Room to fill again up to the ground.", "m**3", "V_f"),
            Output("pit_top_length", "Length of one pit at the ground.", "m", "a_t"),
            Output("pit_top_width", "Width of one pit at the ground.", "m", "b_t"),
            Output("pit_depth", "Depth of the pit.", "m", "H"),
            Output("foundation_height", "Height of the foundation.", "m", "h"),
            Output("steel_mass", "Reinforcement.", "kg", "m_s"),
        ),
        formulas=(
            "V_c = n·Σ(a_i·b_i·h_i), A_f = n·Σ(2·(a_i + b_i)·h_i)",
            "V_b = n·(a_1 + 2·e_b)·(b_1 + 2·e_b)·t_b",
            "H = d + t_b, A = a_1 + 2·c, B = b_1 + 2·c",
            "V_e = n·(A·B·H + k·(A + B)·H² + 4/3·k²·H³)",
            "V_f = V_e − V_b − V_u, V_u the concrete below the ground",
            "a_t = A + 2·k·H, b_t = B + 2·k·H",
            "m_s = ρ_s·V_c",
        ),
        assumptions=(
            "The ground is level.",
            "All pits are separate. Pits that meet need less digging.",
            "The top of a box needs no formwork.",
        ),
        limitations=(
            SCOPE,
            "Soil gets looser when it is dug out. The volume on the truck is larger than V_e, and the fill needs more loose soil than V_f.",
            "A contract may measure by other rules. Check them before you price the work.",
            "The slope of the pit must be safe for the soil and the water on site.",
        ),
        sources=(geometry,),
        related=(
            "mechanical/C-9507",
            "mechanical/C-1005",
            "mechanical/C-4001",
        ),
        formula=_formula,
    )
)
