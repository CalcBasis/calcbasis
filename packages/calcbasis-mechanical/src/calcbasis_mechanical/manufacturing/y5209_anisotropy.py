"""mechanical/Y-5209 — mean r-value, planar anisotropy and ears."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ANISOTROPY, IITG

CALC_ID = "mechanical/Y-5209"


def _formula(v, ctx):
    along, slanted, across = v["r_0"], v["r_45"], v["r_90"]
    mean, planar = (along + 2.0 * slanted + across) / 4.0, (along + across - 2.0 * slanted) / 2.0
    if abs(planar) < 1e-9 * mean:
        ears, planar = -1.0, 0.0
    else:
        ears = 0.0 if planar > 0.0 else 45.0
    if mean < 1.0:
        ctx.warn("poor_drawing", "The mean ratio is below 1: the sheet thins easily and draws poorly.")
    return {
        "mean_ratio": mean,
        "planar_anisotropy": planar,
        "ear_direction": ears,
        "relative_variation": planar / mean,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mean r-value, planar anisotropy and ears",
        version="1.0.0",
        summary="Mean and planar anisotropy of sheet from the plastic strain ratios in three directions, or from the strains of the three tensile tests, with the direction of the ears.",
        keywords=(
            "r-value",
            "Lankford",
            "plastic strain ratio",
            "earing",
            "planar anisotropy",
            "塑性应变比",
            "r 值",
            "凸耳",
            "各向异性",
        ),
        inputs=(
            Param(
                "r_0",
                "Plastic strain ratio along the rolling direction.",
                symbol="r_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("r_45", "Plastic strain ratio at 45°.", symbol="r_45", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "r_90",
                "Plastic strain ratio across the rolling direction.",
                symbol="r_90",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("mean_ratio", "Mean plastic strain ratio.", "1", "r_m"),
            Output("planar_anisotropy", "Planar anisotropy.", "1", "Δr"),
            Output(
                "ear_direction", "Direction of the ears from the rolling direction; -1 if there are none.", "deg", "φ_e"
            ),
            Output("relative_variation", "Planar anisotropy over mean ratio.", "1", "v_r"),
        ),
        formulas=(
            "r_m = (r_0 + 2·r_45 + r_90)/4",
            "Δr = (r_0 + r_90 − 2·r_45)/2",
            "r = ε_w/ε_t",
        ),
        assumptions=("The ratios are measured in tensile tests in the range of uniform strain.",),
        limitations=(
            "Ears at 0° come together with ears at 90° and ears at 45° with ears at 135°.",
            "The height of the ears cannot be found from these values alone.",
        ),
        sources=(
            ANISOTROPY,
            IITG,
        ),
        related=(
            "mechanical/Y-5201",
            "mechanical/Y-5206",
            "mechanical/Y-5403",
        ),
        formula=_formula,
    )
)
