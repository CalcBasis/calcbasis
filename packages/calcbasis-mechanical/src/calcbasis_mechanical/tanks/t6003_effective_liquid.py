"""mechanical/T-6003 — impulsive and convective part of the liquid in an earthquake."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import DIAMETER, GRAVITY_INPUT, OTHER_EDITIONS, api650
from ._seismic import LEVEL, effective

CALC_ID = "mechanical/T-6003"


def _formula(v, ctx):
    e = effective(v["diameter"], v["liquid_level"], v["specific_gravity"])
    return {
        "impulsive_weight": e["impulsive"],
        "convective_weight": e["convective"],
        "impulsive_arm": e["impulsive_arm"],
        "convective_arm": e["convective_arm"],
        "impulsive_slab_arm": e["impulsive_slab_arm"],
        "convective_slab_arm": e["convective_slab_arm"],
        "liquid_weight": e["total"],
        "impulsive_share": 100.0 * e["impulsive"] / e["total"],
        "convective_share": 100.0 * e["convective"] / e["total"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Impulsive and convective liquid weight in a tank",
        version="1.0.0",
        summary=(
            "The part of the liquid that moves with the tank in an earthquake and the part that sloshes, with the heights at which "
            "their forces act."
        ),
        keywords=(
            "impulsive mass",
            "convective mass",
            "effective liquid weight",
            "Housner tank model",
            "sloshing mass",
            "脉冲质量",
            "对流质量",
            "储罐抗震 有效质量",
            "晃动质量",
        ),
        inputs=(DIAMETER, LEVEL, GRAVITY_INPUT),
        outputs=(
            Output("impulsive_weight", "Weight that moves with the tank.", "kN", "W_i"),
            Output("convective_weight", "Weight that sloshes.", "kN", "W_c"),
            Output("impulsive_arm", "Height of the impulsive force for the moment in the shell.", "m", "X_i"),
            Output("convective_arm", "Height of the convective force for the moment in the shell.", "m", "X_c"),
            Output("impulsive_slab_arm", "Height of the impulsive force for the moment on the slab.", "m", "X_is"),
            Output("convective_slab_arm", "Height of the convective force for the moment on the slab.", "m", "X_cs"),
            Output("liquid_weight", "Weight of all the liquid.", "kN", "W_p"),
            Output("impulsive_share", "Impulsive share of the liquid.", "percent", "W_i/W_p"),
            Output("convective_share", "Convective share of the liquid.", "percent", "W_c/W_p"),
        ),
        formulas=(
            "W_p = G·ρ_w·g·π·D²·H/4, ρ_w = 1000 kg/m³, g = 9.80665 m/s², a = 0.866·D/H, b = 3.67·H/D",
            "D/H ≥ 4/3: W_i = W_p·tanh(a)/a, X_i = 0.375·H, X_is = 0.375·H·(1 + 1.333·(a/tanh(a) − 1))",
            "D/H < 4/3: W_i = W_p·(1 − 0.218·D/H), X_i = H·(0.5 − 0.094·D/H), X_is = H·(0.5 + 0.06·D/H)",
            "W_c = 0.23·W_p·D/H·tanh(b)",
            "X_c = H·(1 − (cosh(b) − 1)/(b·sinh(b))), X_cs = H·(1 − (cosh(b) − 1.937)/(b·sinh(b)))",
        ),
        assumptions=(
            "The tank wall is stiff and the tank stands on the ground.",
            "The slab heights include the liquid pressure on the bottom, the others only that on the shell.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "The two parts do not add up to the whole weight exactly, because they are fitted formulas.",
        ),
        sources=(api650("Appendix E, E.6.1.1 and E.6.1.2", "Effective weights and centres of action."),),
        related=("mechanical/T-6004", "mechanical/T-6002"),
        formula=_formula,
    )
)
