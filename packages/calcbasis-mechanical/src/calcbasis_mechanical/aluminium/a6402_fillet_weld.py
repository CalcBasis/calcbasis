"""mechanical/A-6402 — fillet weld in aluminium (GB 50429-2007)."""

from __future__ import annotations

from math import hypot

from calcbasis import Calculation, Output, register

from ._gb50429 import GB_NOTE, bad, gb50429, load, passes, positive

CALC_ID = "mechanical/A-6402"
FRONT = 1.22


def _formula(v, ctx):
    leg = v["leg"]
    length = v["length"] - 2.0 * leg
    if length <= 0.0:
        raise bad("Nothing is left of the weld after its two ends.", "Use a longer weld.")
    area = 0.7 * leg * length * v["weld_count"]
    across = v["transverse_force"] * 1.0e3 / area
    along = v["longitudinal_force"] * 1.0e3 / area
    combined = hypot(across / FRONT, along)
    use = combined / v["weld_strength"]
    passes(ctx, use, "The weld")
    return {
        "utilization": use,
        "transverse_stress": across,
        "longitudinal_stress": along,
        "combined_stress": combined,
        "throat": 0.7 * leg,
        "effective_length": length,
        "needed_leg": leg * use,
        "longitudinal_resistance": area * v["weld_strength"] / 1.0e3,
        "transverse_resistance": FRONT * area * v["weld_strength"] / 1.0e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fillet weld in aluminium (GB 50429)",
        version="1.0.0",
        summary=(
            "Strength of right-angle fillet welds in aluminium under forces across and along the weld by "
            "GB 50429-2007, for static loads, with the leg that the forces need."
        ),
        keywords=(
            "aluminium fillet weld strength",
            "aluminum fillet weld size",
            "weld leg aluminium 5356",
            "铝合金 角焊缝 强度",
            "铝合金角焊缝 焊脚尺寸",
            "正面角焊缝 侧面角焊缝 铝合金",
        ),
        inputs=(
            load("transverse_force", "Force across the weld.", "kN", "N"),
            load("longitudinal_force", "Force along the weld.", "kN", "V"),
            positive("leg", "Leg of the weld.", "mm", "h_f"),
            positive("length", "Real length of one weld.", "mm", "L"),
            positive("weld_count", "Number of equal welds that share the force.", "1", "m", whole=True),
            positive("weld_strength", "Design strength of the fillet weld.", "MPa", "f_fw"),
        ),
        outputs=(
            Output("utilization", "Combined stress over design strength.", "1", "U"),
            Output("transverse_stress", "Stress across the weld.", "MPa", "σ_f"),
            Output("longitudinal_stress", "Shear stress along the weld.", "MPa", "τ_f"),
            Output("combined_stress", "Combined stress.", "MPa", "σ_c"),
            Output("needed_leg", "Leg for full use, with the same effective length.", "mm", "h_req"),
            Output("longitudinal_resistance", "Force along the welds that they carry alone.", "kN", "V_R"),
            Output("transverse_resistance", "Force across the welds that they carry alone.", "kN", "N_R"),
            Output("throat", "Throat of the weld.", "mm", "h_e", intermediate=True),
            Output("effective_length", "Length of one weld that counts.", "mm", "l_w", intermediate=True),
        ),
        formulas=(
            "h_e = 0.7·h_f, l_w = L − 2·h_f",
            "σ_f = N/(m·h_e·l_w), τ_f = V/(m·h_e·l_w)",
            "σ_c = √((σ_f/β_f)² + τ_f²) ≤ f_fw, β_f = 1.22, U = σ_c/f_fw",
            "V_R = m·h_e·l_w·f_fw, N_R = β_f·V_R, h_req = h_f·U",
        ),
        assumptions=("The forces pass through the centroid of the welds.", "Static load."),
        limitations=(
            GB_NOTE,
            "No bonus for deep penetration.",
            "Welds at an acute or obtuse angle are not covered.",
            "The heat-affected zone needs its own check (A-6403).",
        ),
        sources=(gb50429("9.2.1, 9.2.3, table 4.3.6", "Throat, length, stresses and combined check."),),
        related=("mechanical/A-6403", "mechanical/A-6401"),
        formula=_formula,
    )
)
