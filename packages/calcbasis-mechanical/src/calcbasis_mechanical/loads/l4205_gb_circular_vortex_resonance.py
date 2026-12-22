"""mechanical/L-4205 — cross-wind vortex resonance of circular sections, GB 50009-2012 8.5.3 and H.1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_wind_sources import gb50009
from .l4003_gb_height_factor import TERRAIN, height_factor
from .l4203_gb_gust_factor import TURBULENCE

CALC_ID = "mechanical/L-4205"
STROUHAL = 0.2
SUBCRITICAL = 3.0e5
TRANSCRITICAL = 3.5e6


def _formula(v, ctx):
    d, h, roughness = v["diameter"], v["total_height"], v["terrain_roughness"]
    critical = d / (v["natural_period"] * STROUHAL)
    reynolds = 69000.0 * critical * d
    mu_h, _ = height_factor(roughness, h)
    top = math.sqrt(2000.0 * mu_h * v["basic_wind_pressure"] / v["air_density"])
    out = {
        "critical_velocity": critical,
        "top_velocity": top,
        "reynolds_number": reynolds,
        "velocity_ratio": top / critical,
        "height_factor": mu_h,
    }
    strong = reynolds >= TRANSCRITICAL and 1.2 * top > critical
    if strong:
        start = (critical / (1.2 * top)) ** (1.0 / TURBULENCE[roughness][1])
        out["resonance_start_height"] = start * h
        out["start_height_ratio"] = start
        extra = ("lambda_factor", "mode_shape", "damping_ratio")
        given = [n for n in extra if v[n] is not None]
        if len(given) == len(extra):
            out["equivalent_wind_load"] = (
                abs(v["lambda_factor"]) * critical**2 * abs(v["mode_shape"]) / (12800.0 * v["damping_ratio"])
            )
        elif given:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: lambda_factor, mode_shape and damping_ratio go together.",
                hint=f"Read λ_j from Table H.1.1 at H_1/H = {start:.3f}.",
            )
        ctx.warn(
            "strong_resonance",
            "Transcritical strong resonance: the equivalent cross-wind load w_Lk must be considered. Read λ_j from "
            f"Table H.1.1 at H_1/H = {start:.3f}.",
        )
    elif reynolds < SUBCRITICAL and top > critical:
        if critical < 15.0:
            ctx.warn(
                "subcritical_resonance",
                "Subcritical resonance in light wind is possible and v_cr is below 15 m/s: take anti-vibration "
                "measures or change the structure until v_cr is at least 15 m/s.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cross-wind vortex resonance of circular structures (GB 50009)",
        version="1.0.0",
        summary=(
            "Critical wind velocity, Reynolds number and resonance check of chimneys, towers and other circular "
            "structures by GB 50009-2012 8.5.3, with the start height H_1 of the resonance zone and the equivalent "
            "cross-wind load w_Lk of appendix H.1 when transcritical strong resonance occurs."
        ),
        keywords=(
            "GB 50009",
            "cross-wind vibration",
            "vortex shedding",
            "critical wind velocity",
            "transcritical resonance",
            "chimney",
            "横风向风振",
            "圆形截面横风向",
            "跨临界强风共振",
            "国标临界风速",
            "旋涡脱落 国标",
        ),  # fmt: skip
        inputs=(
            TERRAIN,
            Param(
                "diameter",
                "Diameter D; for a taper up to 0.02 the diameter at 2/3 of the height.",
                unit="m",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "total_height",
                "Total height of the structure.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "natural_period",
                "Natural period T_j of the mode checked (the first mode for subcritical resonance).",
                unit="s",
                symbol="T_j",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "basic_wind_pressure",
                "Basic wind pressure w_0.",
                unit="kPa",
                symbol="w_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lambda_factor",
                "Factor λ_j of Table H.1.1 for the mode and H_1/H, with mode_shape and damping_ratio.",
                symbol="λ_j",
                hard_min=-1.6,
                hard_max=1.6,
                required=False,
            ),
            Param(
                "mode_shape",
                "Mode shape coefficient at the height where the load is wanted (appendix G or a modal analysis).",
                symbol="φ_j(z)",
                hard_min=-1.0,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "damping_ratio",
                "Damping ratio: 0.01 steel structures, 0.02 steel buildings, 0.05 concrete structures (H.1.1).",
                symbol="ζ_j",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.2,
                required=False,
            ),
            Param(
                "air_density",
                "Air density.",
                unit="kg/m^3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=1.25,
                default_reason="Standard air; lower at altitude.",
            ),
        ),
        outputs=(
            Output("critical_velocity", "Critical wind velocity of the mode.", "m/s", "v_cr"),
            Output("top_velocity", "Wind velocity at the top.", "m/s", "v_H"),
            Output("reynolds_number", "Reynolds number at the critical velocity.", "1", "Re"),
            Output("velocity_ratio", "Top velocity over critical velocity.", "1", "v_H/v_cr"),
            Output("resonance_start_height", "Height where the resonance zone starts.", "m", "H_1"),
            Output("start_height_ratio", "Start height over total height, to enter Table H.1.1.", "1", "H_1/H"),
            Output("equivalent_wind_load", "Equivalent cross-wind load at the height.", "kPa", "w_Lk"),
            Output("height_factor", "Height variation factor at the top.", "1", "μ_H", intermediate=True),
        ),
        formulas=(
            "v_cr = D/(T_j St), St = 0.2",
            "Re = 69000 v_cr D",
            "v_H = √(2000 μ_H w_0/ρ)",
            "strong resonance: Re ≥ 3.5·10⁶ and 1.2 v_H > v_cr",
            "H_1 = H [v_cr/(1.2 v_H)]^(1/α), α = 0.12, 0.15, 0.22, 0.30",
            "w_Lk = |λ_j| v_cr² φ_j(z)/(12800 ζ_j)",
        ),
        assumptions=("Circular section, constant or with a taper up to 0.02.",),
        limitations=(
            "λ_j is an input; Table H.1.1 is not reproduced.",
            "Between Re = 3·10⁵ and 3.5·10⁶ the code asks for no check, so only the velocities are returned.",
            "Rectangular sections (H.2) and torsion (H.3) are not covered.",
        ),
        sources=(
            gb50009(
                "8.5.2, 8.5.3, expressions (8.5.3-1) to (8.5.3-3); appendix H.1.1, expressions (H.1.1-1), (H.1.1-2)",
                "St = 0.2; Re limits 3·10⁵ and 3.5·10⁶; v_cr not below 15 m/s in the subcritical range; roughness "
                "exponents 0.12, 0.15, 0.22 and 0.30; w_Lk is taken as a magnitude.",
            ),
        ),
        related=("mechanical/L-4204", "mechanical/L-4201", "mechanical/L-4208", "mechanical/L-3306"),
        formula=_formula,
    )
)
