"""mechanical/M-2301 — dimensions of involute splines with 30° pressure angle (IS 3665, DIN 5480 system)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole

CALC_ID = "mechanical/M-2301"
IS_3665 = Source(
    title="IS 3665:1966, Dimensions for involute sided splines",
    publisher="Indian Standards Institution, 1966",
    license_status="cite_only",
    section="5.2 to 5.8, figure 4 and tables 1 to 11",
    url="https://law.resource.org/pub/in/bis/S01/is.3665.1966.pdf",
    note="Based on the draft standard DIN 5480-1964, sheets 1 to 14. The tables of sizes are not reproduced; rows of table 3 are "
    "verification cases. The current DIN 5480-1 was not read.",
)
MODULES = (1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0)


def _formula(v, ctx):
    m, d1 = v["module"], v["reference_diameter"]
    if d1 < 7.0 * m * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a diameter of {d1:g} mm is too small for module {m:g} mm.",
            hint="The reference diameter has to be at least 7 times the module. Take a smaller module.",
        )
    fitting = math.ceil(d1 / m - 2.0 - 1e-9)
    z = fitting if v["teeth"] is None else whole(CALC_ID, v["teeth"], "the number of teeth", 5)
    shift = (d1 - m * z - 1.1 * m) / 2.0
    if not -0.05 * m - 1e-9 <= shift <= 0.45 * m + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {z} teeth would need a profile shift of {shift / m:.3g} times the module, outside −0.05 to 0.45.",
            hint=f"Leave out teeth, or give {fitting}: this number fits the diameter and the module.",
        )
    if not any(abs(m - x) < 1e-9 for x in MODULES):
        ctx.warn("module_not_standard", "The module is not in the series 1, 1.25, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10 mm.")
    pitch = m * z
    return {
        "tooth_count": float(z),
        "profile_shift": shift,
        "pitch_diameter": pitch,
        "base_diameter": pitch * math.cos(math.radians(30.0)),
        "hub_minor_diameter": d1 - 2.0 * m,
        "shaft_major_diameter": d1 - 0.2 * m,
        "shaft_minor_diameter": d1 - 2.2 * m,
        "tooth_width": m * math.pi / 2.0 + 2.0 * shift * math.tan(math.radians(30.0)),
        "contact_height": 0.9 * m,
        "shift_factor": shift / m,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Involute spline dimensions, 30° (DIN 5480 system)",
        version="1.0.0",
        summary="Number of teeth, profile shift, tip and root diameters and tooth thickness of an involute splined shaft and hub with 30° "
        "pressure angle, from the reference diameter and the module.",
        keywords=(
            "involute spline",
            "DIN 5480",
            "splined shaft dimensions",
            "spline number of teeth",
            "spline profile shift",
            "30 degree involute spline",
            "渐开线花键",
            "渐开线花键尺寸",
            "花键齿数",
            "花键大径小径",
            "花键变位",
        ),
        inputs=(
            positive("reference_diameter", "Reference diameter: the major diameter of the splined hub.", "mm", "d_1"),
            positive("module", "Module.", "mm", "m"),
            Param(
                "teeth",
                "Number of teeth. Leave out to get the number that fits.",
                symbol="z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("tooth_count", "Number of teeth.", "1", "z_1"),
            Output("profile_shift", "Profile shift, positive away from the axis.", "mm", "xm"),
            Output("pitch_diameter", "Pitch diameter.", "mm", "d_0"),
            Output("base_diameter", "Base circle diameter.", "mm", "d_b"),
            Output("hub_minor_diameter", "Minor diameter of the hub.", "mm", "d_2"),
            Output("shaft_major_diameter", "Major diameter of the shaft.", "mm", "d_3"),
            Output("shaft_minor_diameter", "Minor diameter of the shaft.", "mm", "d_4"),
            Output(
                "tooth_width",
                "Tooth thickness of the shaft and space width of the hub on the pitch circle.",
                "mm",
                "s_0",
            ),
            Output("contact_height", "Height over which the flanks overlap.", "mm", "h"),
            Output("shift_factor", "Profile shift over module.", "1", "x", intermediate=True),
        ),
        formulas=(
            "xm = (d_1 − m·z − 1.1·m)/2, −0.05·m ≤ xm ≤ 0.45·m",
            "z = d_1/m − 2 rounded up, if it is not given",
            "d_0 = m·z, d_b = d_0·cos 30°",
            "d_2 = d_1 − 2·m, d_3 = d_1 − 0.2·m, d_4 = d_1 − 2.2·m",
            "s_0 = π·m/2 + 2·xm·tan 30°, h = (d_3 − d_2)/2 = 0.9·m",
        ),
        assumptions=("Basic sizes without tolerances. The fit comes from smaller teeth or wider spaces.",),
        limitations=(
            "The source is the Indian edition of a DIN 5480 draft of 1964. Compare with the current DIN 5480 before making parts.",
            "Not for splines by ISO 4156 or ANSI B92.1. They have other tooth heights and no profile shift.",
            "Tolerances, form circles and root radii are not covered.",
        ),
        sources=(IS_3665,),
        related=("mechanical/M-2306", "mechanical/M-2307"),
        formula=_formula,
    )
)
