"""mechanical/L-2009 — gust effect factor of flexible structures, ASCE 7-02 6.5.8.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import FT, asce7_02, warn_edition
from ._asce7_02_wind import DAMPING, DEPTH, EXPOSURE, HEIGHT, TERRAIN, WIDTH, feet, flexible, rigid_gust

CALC_ID = "mechanical/L-2009"


def _formula(v, ctx):
    warn_edition(ctx)
    h, b, depth, speed = feet(v, "height", "width", "depth", "wind_speed")
    n1, terrain = v["natural_frequency"], TERRAIN[v["exposure"]]
    r = flexible(terrain, h, b, depth, n1, v["damping_ratio"], speed)
    if n1 >= 1.0:
        ctx.warn(
            "rigid", "The natural frequency is at least 1 Hz: the structure is rigid, mechanical/L-2008 is enough."
        )
    return {
        "gust_factor": r["g"],
        "resonant_response": r["r"],
        "background_response": r["q"],
        "resonant_peak_factor": r["gr"],
        "mean_speed": r["mean"] * FT,
        "turbulence_intensity": r["intensity"],
        "length_scale": r["scale"] * FT,
        "rigid_gust_factor": rigid_gust(terrain, h, b),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gust effect factor G_f of flexible structures (ASCE 7-02)",
        version="1.0.0",
        summary="Gust effect factor G_f of a flexible or dynamically sensitive building to ASCE 7-02, with the background and resonant response from frequency, damping, size and wind speed.",
        keywords=(
            "ASCE 7-02",
            "gust effect factor flexible",
            "resonant response",
            "Gf",
            "tall building wind",
            "natural frequency below 1 Hz",
            "美标风荷载",
            "柔性结构阵风系数",
            "共振响应",
            "高层建筑风荷载",
        ),
        inputs=(
            EXPOSURE,
            HEIGHT,
            WIDTH,
            DEPTH,
            Param(
                "natural_frequency",
                "Lowest natural frequency in the wind direction.",
                unit="Hz",
                symbol="n_1",
                hard_min=0.01,
                hard_max=20.0,
            ),
            DAMPING,
            Param(
                "wind_speed",
                "Basic wind speed, 3-second gust at 33 ft in exposure C.",
                unit="m/s",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("gust_factor", "Gust effect factor.", "1", "G_f"),
            Output("resonant_response", "Resonant response factor.", "1", "R"),
            Output("background_response", "Background response.", "1", "Q"),
            Output("resonant_peak_factor", "Peak factor of the resonant response.", "1", "g_R"),
            Output("mean_speed", "Mean hourly wind speed at the equivalent height.", "m/s", "V_z"),
            Output("turbulence_intensity", "Turbulence intensity at the equivalent height.", "1", "I_z"),
            Output("length_scale", "Integral length scale of turbulence.", "m", "L_z"),
            Output("rigid_gust_factor", "Factor of the same building if it were rigid.", "1", "G"),
        ),
        formulas=(
            "V_z = b (z_e/33)^a V; b = 0.45, 0.65, 0.80; a = 1/4, 1/6.5, 1/9 for exposures B, C, D",
            "N_1 = n_1 L_z/V_z, R_n = 7.47 N_1/(1 + 10.3 N_1)^(5/3)",
            "R_l = 1/η − (1 − e^(−2η))/(2η²); η = 4.6 n_1 h/V_z, 4.6 n_1 B/V_z, 15.4 n_1 L/V_z",
            "R = √(R_n R_h R_B (0.53 + 0.47 R_L)/β)",
            "g_R = √(2 ln(3600 n_1)) + 0.577/√(2 ln(3600 n_1))",
            "G_f = 0.925 (1 + 1.7 I_z √(3.4² Q² + g_R² R²))/(1 + 1.7 · 3.4 I_z)",
        ),
        assumptions=(
            "Along-wind response in the lowest mode only.",
            "Q, I_z and L_z as for rigid structures; lengths are in ft and speeds in ft/s inside the formulas.",
        ),
        limitations=(
            "Across-wind response, vortex shedding, galloping and torsion are not included.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "6.2 (flexible), 6.5.8.2, Eq. 6-8 to 6-14, Table 6-2; commentary C6.5.8 with Tables C6-4 and C6-5",
                "Gust effect factor for flexible structures.",
            ),
        ),
        related=(
            "mechanical/L-2008",
            "mechanical/L-2404",
            "mechanical/L-2003",
        ),
        formula=_formula,
    )
)
