"""mechanical/R-3401 — Section and equal solid slab of a hollow floor (JGJ/T 268)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    statics,
)
from ._voided import SCOPE_VOIDED, jgj268, tube_unit

CALC_ID = "mechanical/R-3401"


def _formula(v, ctx):
    h, rib = v["thickness"], v["rib"]
    modulus = 1000.0 * v["modulus"]
    if v["form"] == "tube":
        if v["tube_diameter"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: tubes need tube_diameter.", hint="Enter the outer diameter in mm."
            )
        width, area, inertia, across = tube_unit(CALC_ID, h, v["tube_diameter"], rib)
        area_across, centre = width * (1.06 * h - v["tube_diameter"]), h / 2.0
    else:
        if v["box_width"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: boxes need box_width.", hint="Enter the width of the box in mm."
            )
        top, bottom = v["top_flange"], v["bottom_flange"]
        web = h - top - bottom
        if web <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the flanges fill the whole slab.",
                hint="top_flange and bottom_flange are the concrete above and below the box.",
            )
        if rib + v["box_width"] >= 2.0 * h * (1.0 + 1e-9):
            ctx.warn("wide_ribs", "The ribs should be closer than twice the slab thickness to count as a slab (5.2.1).")
        width = v["box_width"] + rib
        parts = ((width, top, h - top / 2.0), (rib, web, bottom + web / 2.0), (width, bottom, bottom / 2.0))
        area = sum(w * t for w, t, _ in parts)
        centre = sum(w * t * y for w, t, y in parts) / area
        inertia = sum(w * t**3 / 12.0 + w * t * (y - centre) ** 2 for w, t, y in parts)
        across = None
    solid = width * h**3 / 12.0
    stiff = inertia / solid
    result = {
        "unit_width": width,
        "area": area,
        "inertia": inertia,
        "centre": centre,
        "inertia_per_metre": inertia / width * 1000.0,
        "stiffness_ratio": stiff,
        "solid_share": 100.0 * area / (width * h),
        "slab_modulus": stiff * modulus / 1000.0,
        "beam_width": stiff * 1000.0,
    }
    if across is not None:
        other = 0.2 * across
        result.update(
            {
                "across_factor": across,
                "area_across": area_across,
                "inertia_across": across * inertia,
                "modulus_across": across * stiff * modulus / 1000.0,
                "poisson_across": other,
                "shear_modulus": math.sqrt(across) * stiff * modulus / 1000.0 / (2.0 * (1.0 + math.sqrt(0.2 * other))),
            }
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Section and equal solid slab of a hollow floor (JGJ/T 268)",
        version="1.0.0",
        summary="Area and inertia of a cast-in-place hollow slab with round tubes or with boxes, along and across the voids, and the elastic values of the solid slab or the beam strip that stands for it, to JGJ/T 268.",
        keywords=(
            "hollow floor",
            "voided slab",
            "void former",
            "equivalent slab",
            "moment of inertia",
            "orthotropic plate",
            "空心楼盖",
            "现浇空心板",
            "截面惯性矩",
            "填充体",
            "拟板法",
            "等效刚度",
            "JGJ/T 268",
        ),
        inputs=(
            Param(
                "form",
                "tube: round tubes at mid height, all in one direction. box: boxes or blocks with ribs between them.",
                kind="choice",
                choices=("tube", "box"),
            ),
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            positive("rib", "Clear distance between two voids, the width of the rib.", "mm", "b_w"),
            positive("tube_diameter", "Outer diameter of the tubes, for void tubes.", "mm", "D", False),
            positive("box_width", "Width of the box across this direction.", "mm", "b_x", False),
            zero("top_flange", "Concrete above the box.", "mm", "h_t", "no concrete above the box"),
            zero(
                "bottom_flange",
                "Concrete below the box. 0 if the box is open to below.",
                "mm",
                "h_l",
                "no concrete below the box",
            ),
            Param(
                "modulus",
                "Elastic modulus of the concrete.",
                unit="GPa",
                symbol="E_c",
                default=30.0,
                default_reason="C30",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("unit_width", "Width of one void with its rib.", "mm", "b"),
            Output("area", "Area of one unit, along tubes.", "mm**2", "A_a"),
            Output("inertia", "Inertia of one unit, along tubes.", "mm**4", "I_a"),
            Output("centre", "Height of the centre above the bottom.", "mm", "y_c"),
            Output("inertia_per_metre", "Inertia per metre of slab.", "mm**4", "I_m"),
            Output("stiffness_ratio", "Inertia over that of a solid slab.", "1", "k_I"),
            Output("solid_share", "Part of the section that is concrete.", "percent", "k_A"),
            Output("slab_modulus", "Modulus of the solid slab that stands for this one.", "GPa", "E_x"),
            Output(
                "beam_width", "Width of a solid beam of the same height that stands for one metre of slab.", "mm", "b_b"
            ),
            Output("across_factor", "Inertia across the tubes over that along them.", "1", "k"),
            Output("area_across", "Area of one unit across the tubes.", "mm**2", "A_p"),
            Output("inertia_across", "Inertia of one unit across the tubes.", "mm**4", "I_p"),
            Output("modulus_across", "Modulus of the solid slab across the tubes.", "GPa", "E_y"),
            Output("poisson_across", "Poisson's ratio across the tubes; along them it is 0.2.", "1", "ν_y"),
            Output("shear_modulus", "Shear modulus of the solid slab.", "GPa", "G_xy"),
        ),
        formulas=(
            "Tubes: A_a = b·h − π·D²/4, I_a = b·h³/12 − π·D⁴/64, b = D + b_w",
            "Across the tubes: A_p = b·(1.06·h − D), I_p = k·I_a, k from Table 4.2.2",
            "Boxes: I-, T- or plain section from b = b_x + b_w, h_t, h_l and the rib b_w",
            "E_x = I_a/I_0·E_c, E_y = k·E_x, I_0 = b·h³/12",
            "ν_x = 0.2, ν_y = ν_x·E_y/E_x, G_xy = √(E_x·E_y)/(2·(1 + √(ν_x·ν_y)))",
            "b_b = I_a/I_0·b_0, b_0 = 1000 mm",
        ),
        assumptions=(
            "The voids do not help to carry.",
            "The concrete has no cracks.",
        ),
        limitations=(
            SCOPE_VOIDED,
            "For boxes run the calculation once for each direction.",
            "With boxes that are open at the top or the bottom the slab twists more easily than a closed one, and G_xy is not given.",
            "Table 4.2.2 holds for tubes from 0.45 to 0.80 of the slab thickness.",
        ),
        sources=(
            jgj268("4.2.1, 4.2.2, 5.2.1, 5.2.3 and 5.3.2", "Section values, equal slab and equal beam."),
            statics,
        ),
        related=(
            "mechanical/R-3402",
            "mechanical/R-3404",
            "mechanical/R-7307",
        ),
        formula=_formula,
    )
)
