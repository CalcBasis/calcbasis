"""mechanical/T-6007 — axial compression at the bottom of a tank shell in an earthquake."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import DIAMETER, GRAVITY_INPUT, OTHER_EDITIONS, api650, positive
from ._seismic import LEVEL, RINGWALL_MOMENT, VERTICAL

CALC_ID = "mechanical/T-6007"


def _formula(v, ctx):
    d, t, w = v["diameter"], v["shell_thickness"], v["shell_load"]
    ratio, hold = v["anchorage_ratio"], v["liquid_load"]
    if (ratio is None) != (hold is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: anchorage_ratio and liquid_load belong together.",
            hint="Take both from mechanical/T-6006, or leave out both for a tank with anchors.",
        )
    down = w * (1.0 + 0.4 * v["vertical_acceleration"])
    plain = down + 1.273 * v["ringwall_moment"] / d**2
    force = plain
    if ratio is not None and ratio > 0.785:
        if ratio > 1.54:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a tank with an anchorage ratio above 1.54 is not stable without anchors.",
                hint="Use a thicker annular plate or anchors; for anchors leave out anchorage_ratio and liquid_load.",
            )
        force = (down + hold) / (0.607 - 0.18667 * ratio**2.3) - hold
    gh = v["specific_gravity"] * v["liquid_level"]
    parameter = gh * d**2 / t**2
    if parameter >= 44.0:
        allowable = 83.0 * t / d
    else:
        allowable = 83.0 * t / (2.5 * d) + 7.5 * math.sqrt(gh)
    allowable = min(allowable, 0.5 * v["yield_strength"])
    stress = force / t
    if stress > allowable * (1.0 + 1e-9):
        ctx.warn("buckling", f"The compression of {stress:.4g} MPa is above the allowable {allowable:.4g} MPa.")
    return {
        "compression_stress": stress,
        "allowable_stress": allowable,
        "utilization": 100.0 * stress / allowable,
        "compression_force": force,
        "ringwall_force": plain,
        "pressure_parameter": parameter,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic compression of a tank shell",
        version="1.0.0",
        summary=(
            "Axial compression at the foot of a storage tank shell in an earthquake, with or without uplift, against the buckling "
            "stress that API 650 allows."
        ),
        keywords=(
            "tank shell compression earthquake",
            "elephant foot buckling",
            "seismic shell buckling",
            "longitudinal shell compression",
            "罐壁轴向压应力",
            "象足屈曲",
            "地震 罐壁屈曲",
            "罐壁许用压应力",
        ),
        inputs=(
            RINGWALL_MOMENT,
            DIAMETER,
            positive("shell_load", "Weight of shell and roof along the shell, from mechanical/T-6006.", "kN/m", "w_t"),
            positive("shell_thickness", "Corroded thickness of the bottom shell course.", "mm", "t_s"),
            LEVEL,
            GRAVITY_INPUT,
            positive("yield_strength", "Yield strength of the bottom shell course.", "MPa", "F_ty"),
            positive(
                "anchorage_ratio",
                "Anchorage ratio, from mechanical/T-6006. Leave out for a tank with anchors.",
                None,
                "J",
                required=False,
            ),
            positive(
                "liquid_load",
                "Liquid that holds the shell down, from mechanical/T-6006. Leave out for a tank with anchors.",
                "kN/m",
                "w_a",
                required=False,
            ),
            VERTICAL,
        ),
        outputs=(
            Output("compression_stress", "Largest axial compression in the shell.", "MPa", "σ_c"),
            Output("allowable_stress", "Allowable compression with an earthquake.", "MPa", "F_C"),
            Output("utilization", "Compression over allowable compression.", "percent", "η"),
            Output("compression_force", "Largest compression along the shell.", "kN/m", "n_c"),
            Output("ringwall_force", "Load on the ringwall by the formula without uplift.", "kN/m", "P_f"),
            Output(
                "pressure_parameter", "Parameter for the support by the liquid pressure, limit 44.", "1", "G·H·D²/t²"
            ),
        ),
        formulas=(
            "P_f = w_t·(1 + 0.4·A_v) + 1.273·M_rw/D²",
            "n_c = P_f with anchors or for J ≤ 0.785",
            "n_c = (w_t·(1 + 0.4·A_v) + w_a)/(0.607 − 0.18667·J^2.3) − w_a for 0.785 < J ≤ 1.54",
            "σ_c = n_c/t_s, η = σ_c/F_C",
            "F_C = 83·t_s/D for G·H·D²/t_s² ≥ 44, else 83·t_s/(2.5·D) + 7.5·√(G·H); t_s in mm, D and H in m, F_C in MPa",
            "F_C ≤ 0.5·F_ty",
        ),
        assumptions=(
            "The allowable stress holds the 33 % increase for earthquakes and the support of the shell by the liquid.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Only the bottom course is checked. If the earthquake makes it thicker, API 650 asks for thicker upper courses in the same ratio, "
            "or for a check of each course.",
        ),
        sources=(
            api650(
                "Appendix E, E.6.2.2 and E.6.2.3", "Shell compression, allowable stress and ringwall load in SI units."
            ),
        ),
        related=("mechanical/T-6006", "mechanical/T-6004", "mechanical/T-6005"),
        formula=_formula,
    )
)
