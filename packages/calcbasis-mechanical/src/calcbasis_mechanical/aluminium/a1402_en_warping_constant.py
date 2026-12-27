"""mechanical/A-1402 — warping constant and shear centre of extruded sections (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, bad, choice, en1999, need, outside, positive

CALC_ID = "mechanical/A-1402"
LIPPED = ("channel_lips_in", "channel_lips_out", "i_lipped", "zed_lipped")


def _formula(v, ctx):
    kind, height, width = v["section"], v["centre_height"], v["flange_width"]
    web, flange = v["web_thickness"], v["flange_thickness"] or v["web_thickness"]
    lipped = kind in LIPPED
    lip = need(v, "lip_depth", "A lipped section") if lipped else 0.0
    if lipped and abs(flange - web) > EPS * web:
        raise outside(
            CALC_ID, "lipped sections need one thickness.", "Leave flange_thickness out, or use the thinner value."
        )
    if lipped and kind != "channel_lips_out" and 2.0 * lip > height * (1.0 + EPS):
        raise bad("The two lips are deeper than the section.", "Check lip_depth.")
    out = {}
    ends = height**2 * width * flange / 2.0 + web * height**3 / 12.0  # I_y without lips
    if kind == "angle":
        warping = (height**3 * web**3 + width**3 * flange**3) / 36.0
    elif kind == "tee":
        warping = height**3 * web**3 / 36.0 + 2.0 * (width / 2.0) ** 3 * flange**3 / 36.0
    elif kind == "channel":
        part = height * web + 6.0 * width * flange
        out["shear_centre"] = 3.0 * width**2 * flange / part
        warping = height**2 * width**3 * flange / 12.0 * (2.0 * height * web + 3.0 * width * flange) / part
    elif kind in ("channel_lips_in", "channel_lips_out"):
        side = -1.0 if kind == "channel_lips_in" else 1.0
        about = ends + 2.0 * (web * lip**3 / 12.0 + web * lip * (height / 2.0 + side * lip / 2.0) ** 2)
        centre = (
            height**2 * width**2 * web / about * (0.25 + lip / (2.0 * width) - 2.0 * lip**3 / (3.0 * height**2 * width))
        )
        warping = (
            width**2
            * web
            / 6.0
            * (4.0 * lip**3 - side * 6.0 * height * lip**2 + 3.0 * height**2 * lip + height**2 * width)
            - centre**2 * about
        )
        out["shear_centre"] = centre
    elif kind == "i_equal":
        warping = height**2 / 4.0 * flange * width**3 / 6.0
        out["shear_centre"] = 0.0
    elif kind == "i_unequal":
        second_width = need(v, "second_width", "An I-section with unequal flanges")
        second = v["second_thickness"] or flange
        one, two = flange * width**3 / 12.0, second * second_width**3 / 12.0
        area = width * flange + second_width * second + height * web
        low = (second_width * second * height + web * height**2 / 2.0) / area  # centroid, from the first flange
        out["shear_centre"] = low - height * two / (one + two)
        warping = height**2 * one * two / (one + two)
    elif kind == "i_lipped":
        about = web * width**3 / 6.0 + 4.0 * lip * web * (width / 2.0) ** 2
        warping = height**2 * about / 4.0 + lip**2 * width**2 * web / 6.0 * (3.0 * height + 2.0 * lip)
        out["shear_centre"] = 0.0
    elif kind == "zed":
        warping = (
            height**2
            * width**3
            * flange
            / 12.0
            * (2.0 * height * web + width * flange)
            / (height * web + 2.0 * width * flange)
        )
        out["shear_centre"] = 0.0
    else:
        warping = (
            width**2
            * web
            / (12.0 * (2.0 * width + height + 2.0 * lip))
            * (
                height**2 * (width**2 + 2.0 * width * height + 4.0 * width * lip + 6.0 * height * lip)
                + 4.0
                * lip**2
                * (3.0 * width * height + 3.0 * height**2 + 4.0 * width * lip + 2.0 * height * lip + lip**2)
            )
        )
        out["shear_centre"] = 0.0
    return {"warping_constant": warping, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Warping constant and shear centre of aluminium extrusions (EN 1999-1-1)",
        version="1.0.1",
        summary=(
            "Warping constant and place of the shear centre of angles, tees, channels, I-sections and "
            "Z-sections, with and without lips, by annex J of Eurocode 9."
        ),
        keywords=(
            "warping constant aluminium extrusion",
            "shear centre lipped channel aluminum annex J",
            "Iw Eurocode 9 I-section channel zed",
            "铝型材 翘曲常数 剪心",
            "EN 1999 附录 J 卷边 扇性惯性矩",
        ),
        inputs=(
            choice(
                "section",
                "Shape of the section.",
                "angle",
                "tee",
                "channel",
                "channel_lips_in",
                "channel_lips_out",
                "i_equal",
                "i_unequal",
                "i_lipped",
                "zed",
                "zed_lipped",
            ),
            positive(
                "centre_height",
                (
                    "Height between the centre lines of the flanges; for angles and tees length of the web from the "
                    "centre line of the flange."
                ),
                "mm",
                "h_f",
            ),
            positive(
                "flange_width",
                "Width of the flange, to the centre line of the web in angles, channels and Z-sections.",
                "mm",
                "b",
            ),
            positive("web_thickness", "Web thickness; the one thickness of lipped sections.", "mm", "t_1"),
            positive(
                "flange_thickness", "Flange thickness, if it is not that of the web.", "mm", "t_2", required=False
            ),
            positive("lip_depth", "Depth of a lip from the centre line of the flange.", "mm", "c", required=False),
            positive(
                "second_width", "Width of the second flange of an unequal I-section.", "mm", "b_2", required=False
            ),
            positive(
                "second_thickness",
                "Thickness of the second flange, if it is not that of the first.",
                "mm",
                "t_3",
                required=False,
            ),
        ),
        outputs=(
            Output("warping_constant", "Warping constant about the shear centre.", "mm**6", "I_w"),
            Output(
                "shear_centre",
                (
                    "Distance to the shear centre: from the centre line of the web of a channel, with or without lips, "
                    "away from the flanges; otherwise from "
                    "the centroid towards the first flange."
                ),
                "mm",
                "e",
            ),
        ),
        formulas=(
            "angle: I_w = (h_f³·t_1³ + b³·t_2³)/36; tee: I_w = h_f³·t_1³/36 + 2·(b/2)³·t_2³/36",
            "channel: e = 3·b²·t_2/(h_f·t_1 + 6·b·t_2)",
            "channel: I_w = h_f²·b³·t_2/12·(2·h_f·t_1 + 3·b·t_2)/(h_f·t_1 + 6·b·t_2)",
            "lips: e = h_f²·b²·t/I_y·(1/4 + c/(2·b) − 2·c³/(3·h_f²·b))",
            "lips in (+), out (−): I_w = b²·t/6·(4·c³ ± 6·h_f·c² + 3·h_f²·c + h_f²·b) − e²·I_y",
            "I: I_w = h_f²·I_1·I_2/(I_1 + I_2), with I_1, I_2 of the flanges",
            "lipped I: I_w = h_f²·I_z/4 + c²·b²·t/6·(3·h_f + 2·c)",
            "Z: I_w = h_f²·b³·t_2/12·(2·h_f·t_1 + b·t_2)/(h_f·t_1 + 2·b·t_2)",
            "lipped Z: S = 12·(2·b + h_f + 2·c), P = h_f²·(b² + 2·b·h_f + 4·b·c + 6·h_f·c)",
            "lipped Z: I_w = b²·t/S·(P + 4·c²·(3·b·h_f + 3·h_f² + 4·b·c + 2·h_f·c + c²))",
        ),
        assumptions=("The section is thin-walled; all sizes are to the centre lines of the parts.",),
        limitations=(
            EN_NOTE,
            "Bulbs count only as lips of the same area here. For other shapes use a section program.",
            "The values of angles and tees are very small and may be taken as zero.",
        ),
        sources=(en1999("annex J.2, J.3 and figure J.2", "Shear centre and warping constant."),),
        related=(
            "mechanical/A-1401",
            "mechanical/A-2204",
            "mechanical/A-3103",
        ),
        formula=_formula,
    )
)
