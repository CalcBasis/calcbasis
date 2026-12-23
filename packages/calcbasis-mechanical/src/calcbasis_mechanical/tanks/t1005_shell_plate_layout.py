"""mechanical/T-1005 — plates and welds of a tank shell."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import OTHER_EDITIONS, api650, positive

CALC_ID = "mechanical/T-1005"


def _formula(v, ctx):
    height, width, length = v["shell_height"], v["plate_width"], v["plate_length"]
    around = math.pi * v["diameter"]
    if length > around * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: one plate is longer than the way around the tank, {around:.4g} m.",
            hint="Use a shorter plate_length.",
        )
    rings = math.ceil(height / width - 1e-9)
    plates = math.ceil(around / length - 1e-9)
    top = height - (rings - 1) * width
    if width < 1.8 * (1.0 - 1e-9):
        ctx.warn(
            "narrow_plate", "API 650, 5.6.1.2 asks for shell plates at least 1800 mm wide unless agreed otherwise."
        )
    return {
        "courses": float(rings),
        "top_course_height": top,
        "circumference": around,
        "plates_per_course": float(plates),
        "closing_plate": around - (plates - 1) * length,
        "equal_plate": around / plates,
        "total_plates": float(rings * plates),
        "vertical_weld": plates * height,
        "horizontal_weld": (rings - 1) * around,
        "shell_area": around * height,
        "offcut": 100.0 * (1.0 - around * height / (rings * plates * width * length)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shell plate layout of a storage tank",
        version="1.0.0",
        summary="Number of courses and plates, the last plate of each course, length of the vertical and horizontal welds and the offcut for the shell of an upright storage tank.",
        keywords=(
            "tank shell plate layout",
            "number of shell plates tank",
            "weld length of tank shell",
            "shell development storage tank",
            "罐壁板排板",
            "圈板数",
            "罐壁焊缝长度",
        ),
        inputs=(
            positive("diameter", "Tank diameter at the middle of the plate thickness.", "m", "D"),
            positive("shell_height", "Height of the shell.", "m", "H_s"),
            positive("plate_width", "Width of a plate, which is the height of a course.", "m", "w_p"),
            positive("plate_length", "Length of a plate.", "m", "l_p"),
        ),
        outputs=(
            Output("courses", "Number of courses.", "1", "n_c"),
            Output("top_course_height", "Height left for the top course.", "m", "h_n"),
            Output("circumference", "Way around the shell.", "m", "U"),
            Output("plates_per_course", "Plates in one course.", "1", "n_p"),
            Output("closing_plate", "Length of the last plate if the others are full.", "m", "l_c"),
            Output("equal_plate", "Length if all plates of a course are equal.", "m", "l_e"),
            Output("total_plates", "Plates for the whole shell.", "1", "N"),
            Output("vertical_weld", "Length of all vertical welds.", "m", "L_v"),
            Output("horizontal_weld", "Length of the welds between the courses.", "m", "L_h"),
            Output("shell_area", "Area of the shell.", "m**2", "A_s"),
            Output("offcut", "Share of the plates that is cut off.", "percent", "v_c"),
        ),
        formulas=(
            "n_c = H_s/w_p rounded up, h_n = H_s − (n_c − 1)·w_p",
            "U = π·D, n_p = U/l_p rounded up, l_c = U − (n_p − 1)·l_p, l_e = U/n_p, N = n_c·n_p",
            "L_v = n_p·H_s, L_h = (n_c − 1)·U, A_s = U·H_s, v_c = 1 − A_s/(N·w_p·l_p)",
        ),
        assumptions=(
            "Butt welds without a gap. No allowance for trimming, shrinkage or doors.",
            "All courses have the same plate size; only the top course is cut lower.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Vertical welds of neighbouring courses must not line up. Shift them, usually by a third of a plate.",
            "A very short closing plate is hard to roll and weld. Then use equal plates.",
        ),
        sources=(api650("5.6.1.2", "Smallest width of a shell plate. The layout itself is plain geometry."),),
        related=("mechanical/T-1006", "mechanical/T-2001", "mechanical/T-2203"),
        formula=_formula,
    )
)
