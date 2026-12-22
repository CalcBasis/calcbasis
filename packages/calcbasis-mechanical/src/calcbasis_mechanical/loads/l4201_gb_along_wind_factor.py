"""mechanical/L-4201 — along-wind vibration factor β_z, GB 50009-2012 clauses 8.4.3 to 8.4.6."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .l4003_gb_height_factor import ROUGHNESS, TERRAIN, height_factor
from .l4203_gb_gust_factor import TURBULENCE

CALC_ID = "mechanical/L-4201"

# roughness category -> correction factor k_w of x_1 (8.4.4)
KW = {"A": 1.28, "B": 1.0, "C": 0.54, "D": 0.26}
# structure type -> roughness category -> (k, a_1) of Table 8.4.5-1
BACKGROUND = {
    "building": {"A": (0.944, 0.155), "B": (0.670, 0.187), "C": (0.295, 0.261), "D": (0.112, 0.346)},
    "tower": {"A": (1.276, 0.186), "B": (0.910, 0.218), "C": (0.404, 0.292), "D": (0.155, 0.376)},
}
# B(H)/B(0) -> θ_v of Table 8.4.5-2
THETA_V = (
    (0.1, 5.60),
    (0.2, 3.30),
    (0.3, 2.53),
    (0.4, 2.08),
    (0.5, 1.75),
    (0.6, 1.50),
    (0.7, 1.32),
    (0.8, 1.20),
    (0.9, 1.10),
    (1.0, 1.00),
)

GB_50009 = Source(
    title="GB 50009-2012, Load code for the design of building structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.4.3 to 8.4.6, expressions (8.4.3) to (8.4.6-2), Tables 8.4.5-1 and 8.4.5-2",
    note="β_z = 1 + 2g I_10 B_z √(1 + R²) with g = 2.5 and I_10 = 0.12, 0.14, 0.23, 0.39; "
    "R = √(π/(6ζ_1)·x_1²/(1 + x_1²)^(4/3)), x_1 = 30 f_1/√(k_w w_0), k_w = 1.28, 1.0, 0.54, 0.26; "
    "B_z = k H^a_1 ρ_x ρ_z φ_1(z)/μ_z with k and a_1 of Table 8.4.5-1 and H not above 300, 350, 450, 550 m; "
    "θ_B and θ_v of Table 8.4.5-2 for towers whose width varies with height; ρ_z and ρ_x of 8.4.6 with "
    "B ≤ 2H and ρ_x = 1 allowed for narrow towers. Read from the formula images of a public full-text copy "
    "of the 2012 edition (yuanlin8.com building code library). Linear interpolation in Table 8.4.5-2 is "
    "our choice; the code gives only the tabulated points.",
)


def theta_v(ratio: float) -> float:
    if ratio <= THETA_V[0][0]:
        return THETA_V[0][1]
    for (x0, y0), (x1, y1) in zip(THETA_V[:-1], THETA_V[1:], strict=True):
        if ratio <= x1:
            return y0 + (y1 - y0) * (ratio - x0) / (x1 - x0)
    return 1.0


def _formula(v, ctx):
    roughness, kind = v["terrain_roughness"], v["structure_type"]
    H, z, B = v["total_height"], v["height"], v["width"]
    f1, zeta, w0, phi, g = (
        v["natural_frequency"],
        v["damping_ratio"],
        v["basic_wind_pressure"],
        v["mode_shape"],
        v["peak_factor"],
    )
    if z > H * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the height z ({z:g} m) is above the total height H ({H:g} m).",
            hint="z is the level at which β_z is wanted, between the ground and the top.",
        )
    if B > 2.0 * H * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the width ({B:g} m) is more than twice the height; "
            "expression (8.4.6-2) is limited to B ≤ 2H. No result is returned.",
            hint="Such a squat structure is not a vertical cantilever of the kind 8.4.3 covers.",
        )
    cap = ROUGHNESS[roughness][3]
    h_used = min(H, cap)
    if H > cap:
        ctx.warn(
            "height_capped",
            f"H = {H:g} m is above the {cap:g} m that 8.4.5 and 8.4.6 allow for roughness {roughness}; "
            f"{cap:g} m was used in B_z and ρ_z.",
        )
    i10 = TURBULENCE[roughness][0]
    x1 = 30.0 * f1 / math.sqrt(KW[roughness] * w0)
    if x1 <= 5.0:
        ctx.warn(
            "x1_not_above_5",
            f"x_1 = {x1:.2f} is not above 5, the condition stated with expression (8.4.4-2). R was computed "
            "with this x_1 unchanged; check the frequency and the basic wind pressure.",
        )
    R = math.sqrt(math.pi / (6.0 * zeta) * x1**2 / (1.0 + x1**2) ** (4.0 / 3.0))
    rho_z = 10.0 * math.sqrt(h_used + 60.0 * math.exp(-h_used / 60.0) - 60.0) / h_used
    if v["horizontal_correlation"] == "unity":
        rho_x = 1.0
    else:
        rho_x = 10.0 * math.sqrt(B + 50.0 * math.exp(-B / 50.0) - 50.0) / B
    mu_z, _ = height_factor(roughness, z)
    k, a1 = BACKGROUND[kind][roughness]
    bz = k * h_used**a1 * rho_x * rho_z * phi / mu_z
    top, here = v["top_width_ratio"], v["width_ratio_at_height"]
    if (top is None) != (here is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: top_width_ratio and width_ratio_at_height go together (8.4.5 item 2).",
            hint="Leave both out for a structure of uniform width.",
        )
    correction = 1.0
    if top is not None:
        if kind != "tower":
            ctx.warn(
                "width_correction_for_building",
                "8.4.5 item 2 is written for towers whose width varies with height; it was applied as given.",
            )
        correction = here * theta_v(top)
        bz *= correction
    beta = 1.0 + 2.0 * g * i10 * bz * math.sqrt(1.0 + R**2)
    return {
        "vibration_factor": beta,
        "resonance_factor": R,
        "background_factor": bz,
        "frequency_parameter": x1,
        "vertical_correlation": rho_z,
        "horizontal_correlation_factor": rho_x,
        "height_factor": mu_z,
        "width_correction": correction,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Along-wind vibration factor β_z (GB 50009)",
        version="1.0.0",
        summary=(
            "Along-wind vibration factor β_z = 1 + 2g I_10 B_z √(1 + R²) of GB 50009-2012 8.4.3 for tall "
            "buildings and towers vibrating in their first mode: the resonance factor R from the natural "
            "frequency, damping and basic wind pressure, and the background factor B_z from the height, "
            "width, mode shape value and height factor, with the correlation factors ρ_x and ρ_z and the "
            "width corrections θ_B and θ_v for tapered towers. The result goes into "
            "w_k = β_z μ_s μ_z w_0 (mechanical/L-4005)."
        ),
        keywords=(
            "GB 50009",
            "along-wind vibration factor",
            "wind vibration coefficient",
            "gust response factor",
            "resonance factor",
            "background factor",
            "tall building wind",
            "tower wind",
            "Chinese wind load",
            "风振系数",
            "顺风向风振",
            "共振分量因子",
            "背景分量因子",
            "βz",
            "高层建筑风荷载",
            "高耸结构风荷载",
        ),
        inputs=(
            TERRAIN,
            Param(
                "structure_type",
                "building (tall building) or tower (tower, mast, chimney), for k and a_1 of Table 8.4.5-1.",
                kind="choice",
                choices=tuple(BACKGROUND),
            ),
            Param(
                "total_height",
                "Total height H of the structure.",
                unit="m",
                symbol="H",
                hard_min=1.0,
                soft_min=30.0,
                range_reason="8.4.1 asks for β_z for buildings over 30 m and slender structures",
            ),
            Param("height", "Height z at which β_z is wanted.", unit="m", symbol="z", hard_min=0.0),
            Param(
                "width",
                "Windward width B of the structure (at the base for a tapered tower).",
                unit="m",
                symbol="B",
                hard_min=0.1,
            ),
            Param(
                "natural_frequency",
                "First natural frequency f_1 of the structure (1/T_1).",
                unit="Hz",
                symbol="f_1",
                hard_min=0.01,
                hard_max=20.0,
            ),
            Param(
                "damping_ratio",
                "Damping ratio ζ_1: 0.01 for steel, 0.02 for steel buildings with infill walls, 0.05 for "
                "reinforced concrete and masonry (8.4.4).",
                symbol="ζ_1",
                hard_min=0.001,
                hard_max=0.2,
            ),
            Param(
                "basic_wind_pressure",
                "Basic wind pressure w_0.",
                unit="kPa",
                symbol="w_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=2.0,
            ),
            Param(
                "mode_shape",
                "First mode shape coefficient φ_1(z) at the height, normalised to 1 at the top (appendix G).",
                symbol="φ_1(z)",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "peak_factor",
                "Peak factor g.",
                symbol="g",
                default=2.5,
                default_reason="value given in GB 50009 8.4.3",
                hard_min=2.0,
                hard_max=4.0,
            ),
            Param(
                "horizontal_correlation",
                "by_width: ρ_x from expression (8.4.6-2); unity: ρ_x = 1 for towers with a small windward width "
                "(8.4.6 item 3).",
                kind="choice",
                choices=("by_width", "unity"),
                default="by_width",
                default_reason="expression (8.4.6-2), the general rule",
            ),
            Param(
                "top_width_ratio",
                "B(H)/B(0), top over base width, for towers whose width varies linearly with height. Optional.",
                symbol="B(H)/B(0)",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "width_ratio_at_height",
                "θ_B = B(z)/B(0), width at the height over base width. Optional, with top_width_ratio.",
                symbol="θ_B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("vibration_factor", "Along-wind vibration factor at the height.", "1", "β_z"),
            Output("resonance_factor", "Resonance factor of the fluctuating wind load.", "1", "R"),
            Output("background_factor", "Background factor at the height (with θ_B θ_v when given).", "1", "B_z"),
            Output("frequency_parameter", "x_1 = 30 f_1/√(k_w w_0).", "1", "x_1", intermediate=True),
            Output("vertical_correlation", "Vertical correlation factor.", "1", "ρ_z", intermediate=True),
            Output("horizontal_correlation_factor", "Horizontal correlation factor.", "1", "ρ_x", intermediate=True),
            Output("height_factor", "Height variation factor at z.", "1", "μ_z", intermediate=True),
            Output("width_correction", "θ_B·θ_v applied to B_z (1 for uniform width).", "1", intermediate=True),
        ),
        formulas=(
            "β_z = 1 + 2·g·I_10·B_z·√(1 + R²)",
            "R = √(π/(6·ζ_1)·x_1²/(1 + x_1²)^(4/3)), x_1 = 30·f_1/√(k_w·w_0)",
            "B_z = k·H^a_1·ρ_x·ρ_z·φ_1(z)/μ_z (×θ_B·θ_v for tapered towers)",
            "ρ_z = 10·√(H + 60·e^(−H/60) − 60)/H",
            "ρ_x = 10·√(B + 50·e^(−B/50) − 50)/B",
        ),
        assumptions=(
            "A vertical cantilever whose response is governed by its first mode (8.4.3), with mass and shape "
            "uniform or varying smoothly with height.",
        ),
        limitations=(
            "φ_1(z) and f_1 are inputs; appendix G mode shapes and appendix F period formulas are separate "
            "calculations.",
            "No across-wind or torsional response (8.5) and no roof structures (8.4.2).",
            "The interpolation in Table 8.4.5-2 between its points is linear.",
        ),
        sources=(GB_50009,),
        related=("mechanical/L-4005", "mechanical/L-4003", "mechanical/L-4203"),
        formula=_formula,
    )
)
