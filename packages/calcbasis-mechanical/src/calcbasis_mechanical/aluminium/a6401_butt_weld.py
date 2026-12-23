"""mechanical/A-6401 — butt weld in aluminium (GB 50429-2007)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._gb50429 import GB_NOTE, bad, choice, gb50429, load, passes, positive

CALC_ID = "mechanical/A-6401"


def _formula(v, ctx):
    thickness = v["thickness"]
    length = v["length"] - (0.0 if v["runoff_plates"] == "yes" else 2.0 * thickness)
    if length <= 0.0:
        raise bad("Nothing is left of the weld after its two ends.", "Use run-off plates or a longer weld.")
    area = length * thickness
    direct = v["normal_force"] * 1.0e3 / area
    bending = 6.0 * v["moment"] * 1.0e6 / (area * length)
    shear = (1.5 if v["moment"] > 0.0 else 1.0) * v["shear_force"] * 1.0e3 / area
    normal = direct + bending
    combined = sqrt(normal**2 + 3.0 * shear**2)
    use = max(normal / v["weld_strength"], shear / v["weld_shear_strength"], combined / v["weld_strength"])
    passes(ctx, use, "The weld")
    return {
        "utilization": use,
        "normal_stress": normal,
        "shear_stress": shear,
        "combined_stress": combined,
        "effective_length": length,
        "normal_resistance": area * v["weld_strength"] / 1.0e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Butt weld in aluminium (GB 50429)",
        version="1.0.0",
        summary=(
            "Strength of a butt weld in a butt or tee joint of aluminium plates under normal force, shear and moment "
            "by GB 50429-2007, with or without run-off plates."
        ),
        keywords=(
            "aluminium butt weld strength",
            "aluminum groove weld design",
            "5356 4043 filler butt weld aluminium",
            "铝合金 对接焊缝 强度",
            "铝板对接焊 承载力",
            "引弧板 焊缝计算长度 铝合金",
        ),
        inputs=(
            load("normal_force", "Tension or compression across the weld.", "kN", "N"),
            load("shear_force", "Shear force along the weld.", "kN", "V"),
            load("moment", "Moment in the plane of the plate.", "kN*m", "M"),
            positive("length", "Full length of the weld.", "mm", "L"),
            positive("thickness", "Smaller plate thickness; the web in a tee joint.", "mm", "t"),
            choice("runoff_plates", "yes if the weld starts and ends on run-off plates.", "no", "yes"),
            positive("weld_strength", "Design strength of the weld in tension or compression.", "MPa", "f_tw"),
            positive("weld_shear_strength", "Design shear strength of the weld.", "MPa", "f_vw"),
        ),
        outputs=(
            Output("utilization", "Largest utilization of the weld.", "1", "U"),
            Output("normal_stress", "Largest normal stress.", "MPa", "σ"),
            Output("shear_stress", "Largest shear stress.", "MPa", "τ"),
            Output("combined_stress", "Combined stress.", "MPa", "σ_v"),
            Output("effective_length", "Length of the weld that counts.", "mm", "l_w"),
            Output("normal_resistance", "Normal force that the weld carries alone.", "kN", "N_R"),
        ),
        formulas=(
            "l_w = L with run-off plates, otherwise L − 2·t",
            "σ = N/(l_w·t) + 6·M/(l_w²·t)",
            "τ = V/(l_w·t), or 1.5·V/(l_w·t) if a moment acts",
            "σ_v = √(σ² + 3·τ²)",
            "U = max(σ/f_tw, τ/f_vw, σ_v/f_tw), N_R = l_w·t·f_tw",
        ),
        assumptions=(
            "Full penetration weld; the weld section is a rectangle.",
            "With a moment the highest normal and shear stress are put together, though they lie at different points. "
            "This is on the safe side.",
        ),
        limitations=(
            GB_NOTE,
            "For two different alloys use the lower weld strength.",
            "The heat-affected zone needs its own check (A-6403).",
        ),
        sources=(gb50429("9.2.1, 9.2.2, table 4.3.6", "Length of the weld, stresses and combined check."),),
        related=("mechanical/A-6403", "mechanical/A-6402", "mechanical/A-1202"),
        formula=_formula,
    )
)
