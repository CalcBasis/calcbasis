"""mechanical/G-7652 — scrap from cutting curved flanges out of plate, after the FHWA superstructure manual 6.3.4.4.5."""

from __future__ import annotations

from math import ceil, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7652"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    length, radius = v["flange_length"], v["radius"]
    pieces, rows, flanges = v["pieces"], v["rows"], v["flanges"]
    if length >= 2.0 * radius:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the flange is too long for its radius. No result is returned.",
            hint="The flange must be shorter than twice the radius.",
        )
    width, thick = v["flange_width"], v["flange_thickness"]
    weight = v["density"] * thick / 1000.0
    flange = weight * width / 1000.0 * length
    plates = float(ceil(flanges / rows - 1e-9))

    def layout(count):
        half = 0.5 * length / count
        # rise of the arc over its chord, without loss of digits
        rise = 1000.0 * half**2 / (radius + sqrt(radius**2 - half**2))
        breadth = max(rise + rows * width + v["cutting_allowance"], v["least_plate_width"])
        return rise, breadth, plates * weight * breadth / 1000.0 * (length + v["end_allowance"])

    rise, breadth, bought = layout(pieces)
    out = {
        "scrap": bought - flanges * flange,
        "plate_weight": bought,
        "plate_width": breadth,
        "offset": rise,
        "scrap_share": 1.0 - flanges * flange / bought,
        "plates": plates,
        "flange_weight": flange,
    }
    if breadth > v["largest_plate_width"] * (1.0 + 1e-9):
        ctx.warn("plate_too_wide", "The plate is wider than the largest width. Use fewer rows or more pieces.")
    if pieces > 1.0:
        splices = flanges * (pieces - 1.0)
        out["splices"] = splices
        out["saving_per_splice"] = (layout(1.0)[2] - bought) / splices
        if out["saving_per_splice"] < v["splice_cost"]:
            ctx.warn("splices_not_worth_it", "The splices save less steel than they cost. Longer pieces are cheaper.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Curved flanges cut from plate: plate width, scrap and value of shop splices",
        version="1.0.0",
        summary="Plate to order and scrap when curved girder flanges are cut out of straight plate, one by one or nested side by side, in full length or in shorter pieces, with the steel saved per welded splice.",
        keywords=(
            "curved girder flange cut from plate scrap",
            "nesting curved flanges plate width",
            "shop splice weight saving flange butt weld",
            "cut curving versus heat curving scrap weight",
            "曲线梁 翼缘 下料 废料",
            "弧形翼缘 钢板 套料 板宽",
            "翼缘 对接焊缝 节省钢材 拼接",
        ),
        inputs=(
            Param("flange_width", "Width of the flange.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Thickness of the flange.", unit="mm", symbol="t_f", **_POS),
            Param("flange_length", "Length of one flange.", unit="m", symbol="L", **_POS),
            Param("radius", "Radius of the curve.", unit="m", symbol="R", **_POS),
            Param(
                "flanges", "Number of flanges of this size.", unit="1", symbol="N", whole=True, hard_min=1, hard_max=500
            ),
            Param(
                "rows",
                "Number of flanges side by side in one plate.",
                unit="1",
                symbol="n_r",
                whole=True,
                hard_min=1,
                hard_max=20,
                default=1,
                default_reason="Each flange from its own plate.",
            ),
            Param(
                "pieces",
                "Number of pieces of each flange, end to end.",
                unit="1",
                symbol="n_p",
                whole=True,
                hard_min=1,
                hard_max=10,
                default=1,
                default_reason="No splice.",
            ),
            Param(
                "cutting_allowance",
                "Extra width for cutting and plate camber.",
                unit="mm",
                symbol="c_w",
                hard_min=0.0,
                default=76.2,
                default_reason="3 in, as in the manual.",
            ),
            Param(
                "end_allowance",
                "Extra plate length.",
                unit="m",
                symbol="c_L",
                hard_min=0.0,
                default=0.3048,
                default_reason="1 ft, as in the manual.",
            ),
            Param(
                "least_plate_width",
                "Least plate width from the mill.",
                unit="mm",
                symbol="w_min",
                hard_min=0.0,
                default=1219.2,
                default_reason="48 in.",
            ),
            Param(
                "largest_plate_width",
                "Largest plate width.",
                unit="mm",
                symbol="w_max",
                default=3810.0,
                default_reason="150 in. Mills differ, up to 190 in.",
                **_POS,
            ),
            Param(
                "splice_cost",
                "Weight of steel that costs as much as one butt weld.",
                unit="kg",
                symbol="m_s",
                hard_min=0.0,
                default=453.6,
                default_reason="About 1,000 lb by the manual.",
            ),
            Param(
                "density",
                "Density of steel.",
                unit="kg/m^3",
                symbol="ρ",
                default=7850.0,
                default_reason="Structural steel.",
                **_POS,
            ),
        ),
        outputs=(
            Output("scrap", "Weight of the scrap.", "kg", "m_w"),
            Output("plate_width", "Width of plate to order.", "mm", "w"),
            Output("plate_weight", "Weight of all plates.", "kg", "m_p"),
            Output("offset", "Offset of the arc of one piece.", "mm", "H"),
            Output("scrap_share", "Scrap over plate weight.", "1", "ψ"),
            Output("plates", "Number of plates.", "1", "N_p"),
            Output("splices", "Number of shop splices.", "1", "N_s"),
            Output("saving_per_splice", "Steel saved by each splice, against flanges in one piece.", "kg", "m_1"),
            Output("flange_weight", "Weight of one flange.", "kg", "m_f", intermediate=True),
        ),
        formulas=(
            "H = R − √(R² − (L/(2·n_p))²)",
            "w = max(H + n_r·b_f + c_w, w_min)",
            "N_p = N/n_r, rounded up",
            "m_p = N_p·ρ·t_f·w·(L + c_L)",
            "m_w = m_p − N·ρ·t_f·b_f·L",
            "m_1 = (m_p for one piece − m_p)/(N·(n_p − 1))",
        ),
        assumptions=(
            "The arcs lie parallel in the plate, and all flanges in one plate have the same thickness.",
            "The pieces of a flange lie end to end in the same plate.",
        ),
        limitations=(
            "The last plate counts in full, also if it is not filled.",
            "Heat curving starts from straight strips and leaves less scrap. See G-9606 for its radius limits.",
            "Extra length for the splice preparation is part of the end allowance.",
            "Ask the fabricator about plate sizes and the cost of a splice.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "6.3.4.4.5 (pages 6.158 to 6.165)",
                "The example gives 49,832, 11,846 and 4,094 lb of scrap, and 1,938 lb per splice.",
            ),
        ),
        related=(
            "mechanical/G-9606",
            "mechanical/G-7651",
        ),
        formula=_formula,
    )
)
