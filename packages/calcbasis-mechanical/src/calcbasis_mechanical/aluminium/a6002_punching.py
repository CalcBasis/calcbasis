"""mechanical/A-6002 — punching under a bolt head in aluminium (GB 50429-2007)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, register

from ._gb50429 import GB_NOTE, bad, gb50429, load, need, passes, positive

CALC_ID = "mechanical/A-6002"


def _formula(v, ctx):
    if v["washer_diameter"] is not None:
        mean = v["washer_diameter"]
    else:
        flats = need(v, "across_flats", "A joint without washer", "Give washer_diameter, or both widths of the head.")
        corners = need(
            v, "across_corners", "A joint without washer", "Give washer_diameter, or both widths of the head."
        )
        if corners < flats:
            raise bad("across_corners is below across_flats.", "Swap the two widths.")
        mean = (flats + corners) / 2.0
    per_thickness = 0.8 * pi * mean * v["shear_strength"]
    resistance = per_thickness * v["plate_thickness"] / 1.0e3
    use = v["tension"] / resistance
    passes(ctx, use, "The plate under the head")
    return {
        "utilization": use,
        "resistance": resistance,
        "needed_thickness": v["tension"] * 1.0e3 / per_thickness,
        "mean_diameter": mean,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Punching under a bolt head in aluminium (GB 50429)",
        version="1.0.0",
        summary=(
            "Resistance of an aluminium plate or flange against being punched through by the head or nut of a bolt in "
            "tension, by GB 50429-2007, and the plate thickness for a given tension."
        ),
        keywords=(
            "punching shear bolt head aluminium",
            "aluminum plate pull-through bolt",
            "bolt pull through thin aluminium",
            "螺栓头 抗冲切 铝合金",
            "铝板 螺栓 拉穿",
            "螺母下构件抗冲切承载力",
        ),
        inputs=(
            load("tension", "Tension of one bolt, with prying.", "kN", "N_t"),
            positive("plate_thickness", "Thickness of the part under the head or nut.", "mm", "t_p"),
            positive("shear_strength", "Design shear strength of the aluminium part (A-1001).", "MPa", "f_v"),
            positive("across_flats", "Width of the head or nut across the flats.", "mm", "s", required=False),
            positive("across_corners", "Width of the head or nut across the corners.", "mm", "e", required=False),
            positive(
                "washer_diameter", "Outside diameter of the washer, if there is one.", "mm", "d_w", required=False
            ),
        ),
        outputs=(
            Output("utilization", "Tension over resistance.", "1", "U"),
            Output("resistance", "Punching resistance.", "kN", "N_tpb"),
            Output("needed_thickness", "Plate thickness for this tension.", "mm", "t_req"),
            Output("mean_diameter", "Diameter that counts.", "mm", "d_m", intermediate=True),
        ),
        formulas=(
            "d_m = (s + e)/2, or d_w with a washer",
            "N_tpb = 0.8·π·d_m·t_p·f_v, U = N_t/N_tpb, t_req = N_t/(0.8·π·d_m·f_v)",
        ),
        assumptions=("The washer is stiff enough to spread the force.",),
        limitations=(
            GB_NOTE,
            "Bending of the flange and the prying force are not worked out here.",
            "Use the smaller result of the head side and the nut side.",
        ),
        sources=(gb50429("9.1.1, item 4", "Punching resistance under the bolt head and nut."),),
        related=("mechanical/A-6001", "mechanical/A-1001"),
        formula=_formula,
    )
)
