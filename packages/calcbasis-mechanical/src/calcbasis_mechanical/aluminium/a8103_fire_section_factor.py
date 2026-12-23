"""mechanical/A-8103 — section factor of aluminium members in fire (EN 1999-1-2)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999_fire import EN_FIRE_NOTE, bad, choice, en1999_fire, need, positive

CALC_ID = "mechanical/A-8103"


def _formula(v, ctx):
    shape = v["shape"]
    if shape in ("thin_closed", "thin_open"):
        factor = (1.0 if shape == "thin_closed" else 2.0) / need(v, "thickness", "This shape") * 1.0e3
    elif shape in ("flat_four_sides", "flat_three_sides"):
        width, thick = need(v, "width", "A flat part"), need(v, "thickness", "A flat part")
        sides = 2.0 if shape == "flat_four_sides" else 1.0
        factor = (sides * width + 2.0 * thick) / (width * thick) * 1.0e3
    else:
        area = need(v, "area", "This shape")
        if shape == "contour":
            surface = need(v, "perimeter", "A contour") - (v["covered_width"] or 0.0)
            if surface <= 0.0:
                raise bad("covered_width is not smaller than the perimeter.", "Enter the width of the covered side.")
        else:
            width, height = need(v, "width", "A box"), need(v, "height", "A box")
            surface = 2.0 * height + (2.0 if shape == "box_four_sides" else 1.0) * width
        factor = surface / area * 1.0e3
    out = {"section_factor": factor}
    if factor < 10.0:
        ctx.warn("section_factor_floor", "The section factor is below 10 per metre. For bare members the code uses 10.")
    if shape == "contour" and v["width"] is not None and v["height"] is not None:
        sides = 1.0 if v["covered_width"] else 2.0
        box = (2.0 * v["height"] + sides * v["width"]) / v["area"] * 1.0e3
        out["box_factor"] = box
        out["shadow_factor"] = min(1.0, (0.9 if v["i_section"] == "yes" else 1.0) * box / factor)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Section factor of aluminium members in fire (EN 1999-1-2)",
        version="1.0.0",
        summary=(
            "Heated surface over volume of bare and protected aluminium members by Eurocode 9 part 1-2, with the factor "
            "for the shadow effect of open sections."
        ),
        keywords=(
            "section factor aluminium fire Am/V",
            "aluminum heated perimeter Ap/V",
            "shadow effect aluminium section",
            "铝合金 截面形状系数 防火",
            "铝型材 受火面积 体积比",
        ),
        inputs=(
            choice(
                "shape",
                "contour for a member heated, or protected, along its outline; box for a box-shaped casing or a box "
                "section; thin_closed for tubes and hollow sections of one thickness; thin_open for angles and other "
                "open sections of one thickness; flat for flat bars and flanges.",
                "contour",
                "box_four_sides",
                "box_three_sides",
                "thin_closed",
                "thin_open",
                "flat_four_sides",
                "flat_three_sides",
            ),
            positive("area", "Area of the aluminium section.", "mm**2", "A", required=False),
            positive(
                "perimeter",
                "Outline of the section. Leave out grooves with a gap below 20 mm.",
                "mm",
                "P",
                required=False,
            ),
            positive(
                "covered_width", "Width of the side covered by a slab, for a contour.", "mm", "b_c", required=False
            ),
            positive("width", "Width of the box or flat part.", "mm", "b", required=False),
            positive("height", "Height of the box.", "mm", "h", required=False),
            positive("thickness", "Thickness of the wall, bar or flange.", "mm", "t", required=False),
            choice(
                "i_section",
                "yes for an I-section in a nominal fire, for the shadow effect.",
                "no",
                "yes",
                default="no",
                default_reason="General rule without the factor 0.9.",
            ),
        ),
        outputs=(
            Output("section_factor", "Section factor.", "1/m", "A_m/V"),
            Output("shadow_factor", "Factor for the shadow effect, bare members.", "1", "k_sh"),
            Output("box_factor", "Section factor of the box around the section.", "1/m", "F_b", intermediate=True),
        ),
        formulas=(
            "A_m/V = (P − b_c)/A for a contour",
            "A_m/V = 2·(b + h)/A for a box with four hot sides, (2·h + b)/A with three",
            "A_m/V = 1/t for thin closed sections, 2/t for thin open sections",
            "A_m/V = (2·b + 2·t)/(b·t) for a flat with four hot sides, (b + 2·t)/(b·t) with three",
            "k_sh = F_b/(A_m/V) ≤ 1, with 0.9·F_b for I-sections",
        ),
        assumptions=(
            "Inside surfaces of closed sections do not count.",
            "With one side covered, the box for the shadow effect has three hot sides.",
        ),
        limitations=(
            EN_FIRE_NOTE,
            "The shadow factor is for bare members. Protected members do not use it.",
            "The short formulas for thin sections leave out the edges.",
        ),
        sources=(en1999_fire("4.2.3.1(2), (5) and (6), tables 3 and 4", "Section factors and shadow effect."),),
        related=("mechanical/A-8101", "mechanical/A-8102", "mechanical/G-8402"),
        formula=_formula,
    )
)
