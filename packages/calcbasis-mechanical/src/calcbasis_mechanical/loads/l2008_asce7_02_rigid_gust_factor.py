"""mechanical/L-2008 — gust effect factor of rigid structures, ASCE 7-02 6.5.8.1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import FT, asce7_02, warn_edition
from ._asce7_02_wind import EXPOSURE, HEIGHT, TERRAIN, WIDTH, background, feet, rigid_gust

CALC_ID = "mechanical/L-2008"


def _formula(v, ctx):
    warn_edition(ctx)
    h, b = feet(v, "height", "width")
    terrain = TERRAIN[v["exposure"]]
    z, intensity, scale, q = background(terrain, h, b)
    if v["natural_frequency"] is not None and v["natural_frequency"] < 1.0:
        ctx.warn("flexible", "The natural frequency is below 1 Hz: the structure is flexible, use mechanical/L-2009.")
    elif v["natural_frequency"] is None and h > 4.0 * b:
        ctx.warn(
            "check_frequency",
            "The height is more than four times the width: check that the natural frequency is at least 1 Hz.",
        )
    return {
        "gust_factor": rigid_gust(terrain, h, b),
        "simple_value": 0.85,
        "background_response": q,
        "turbulence_intensity": intensity,
        "length_scale": scale * FT,
        "equivalent_height": z * FT,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gust effect factor G of rigid structures (ASCE 7-02)",
        version="1.0.0",
        summary="Gust effect factor G of a rigid building or structure to ASCE 7-02 from its height, width and exposure, to compare with the simple value 0.85.",
        keywords=(
            "ASCE 7-02",
            "gust effect factor",
            "rigid structure",
            "G 0.85",
            "background response",
            "turbulence intensity",
            "美标风荷载",
            "阵风影响系数",
            "刚性结构",
            "背景响应",
        ),
        inputs=(
            EXPOSURE,
            HEIGHT,
            WIDTH,
            Param(
                "natural_frequency",
                "Lowest natural frequency, to check that the structure is rigid (at least 1 Hz).",
                unit="Hz",
                symbol="n_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("gust_factor", "Gust effect factor by the formula.", "1", "G"),
            Output("simple_value", "Value allowed without calculation.", "1", "G_0"),
            Output("background_response", "Background response.", "1", "Q"),
            Output("turbulence_intensity", "Turbulence intensity at the equivalent height.", "1", "I_z"),
            Output("length_scale", "Integral length scale of turbulence.", "m", "L_z"),
            Output("equivalent_height", "Equivalent height.", "m", "z_e"),
        ),
        formulas=(
            "z_e = max(0.6 h, z_min); z_min = 30, 15, 7 ft for exposures B, C, D",
            "I_z = c (33/z_e)^(1/6); c = 0.30, 0.20, 0.15",
            "L_z = ℓ (z_e/33)^ε; ℓ = 320, 500, 650 ft; ε = 1/3, 1/5, 1/8",
            "Q = √(1/(1 + 0.63 ((B + h)/L_z)^0.63))",
            "G = 0.925 (1 + 1.7 · 3.4 I_z Q)/(1 + 1.7 · 3.4 I_z)",
        ),
        assumptions=(
            "The structure is rigid: its lowest natural frequency is at least 1 Hz.",
            "Lengths are in ft inside the formulas.",
        ),
        limitations=(
            "Do not combine G with coefficients that already contain it, such as GC_p, GC_pf and GC_pi.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "6.2 (rigid), 6.5.8.1, Eq. 6-4 to 6-7, Table 6-2",
                "Gust effect factor for rigid structures and the terrain constants.",
            ),
        ),
        related=(
            "mechanical/L-2009",
            "mechanical/L-2003",
            "mechanical/L-2007",
        ),
        formula=_formula,
    )
)
