"""mechanical/L-5008 — unbalanced snow on hip and gable roofs, ASCE 7-02 7.6.1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import PSF, asce7_02, ridge_limit, warn_edition

CALC_ID = "mechanical/L-5008"


def beta(ground):
    """Eq. 7-3, ground snow load in kN/m²."""
    return min(1.0, max(0.5, 1.5 - 0.025 * ground / PSF))


def _formula(v, ctx):
    limit = ridge_limit(v["eave_to_ridge"])
    ps = v["sloped_roof_load"]
    out = {"balanced_load": ps, "least_slope": limit}
    warn_edition(ctx)
    if v["slope"] > 70.0 or v["slope"] < limit:
        ctx.warn("not_required", "Unbalanced snow is not required for this slope; design for the balanced load.")
        return out
    if v["eave_to_ridge"] <= 6.1:
        out["leeward_load"], out["windward_load"] = 1.5 * ps / v["exposure_factor"], 0.0
    else:
        b = beta(v["ground_snow_load"])
        out["snow_factor"] = b
        out["leeward_load"] = 1.2 * (1.0 + b / 2.0) * ps / v["exposure_factor"]
        out["windward_load"] = 0.3 * ps
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Unbalanced snow load on hip and gable roofs (ASCE 7-02)",
        version="1.0.0",
        summary="Leeward and windward snow loads of the unbalanced case for hip and gable roofs to ASCE 7-02, with the slope range in which the case is required.",
        keywords=(
            "ASCE 7-02",
            "unbalanced snow load",
            "gable roof snow",
            "hip roof snow",
            "leeward snow load",
            "美标雪荷载",
            "不均匀雪荷载",
            "双坡屋面雪",
            "背风面雪",
        ),
        inputs=(
            Param(
                "ground_snow_load",
                "Ground snow load of the site.",
                unit="kN/m^2",
                symbol="p_g",
                hard_min=0.0,
                soft_max=15.0,
            ),
            Param(
                "sloped_roof_load",
                "Balanced sloped roof snow load (mechanical/L-5005).",
                unit="kN/m^2",
                symbol="p_s",
                hard_min=0.0,
            ),
            Param("exposure_factor", "Exposure factor (mechanical/L-5002).", symbol="C_e", hard_min=0.7, hard_max=1.3),
            Param("slope", "Roof slope.", unit="deg", symbol="θ", hard_min=0.0, hard_max=90.0),
            Param(
                "eave_to_ridge",
                "Horizontal distance from eave to ridge.",
                unit="m",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("leeward_load", "Uniform load on the leeward slope.", "kN/m^2", "p_lee"),
            Output("windward_load", "Uniform load on the windward slope.", "kN/m^2", "p_wind"),
            Output("balanced_load", "Balanced load on both slopes, a separate case.", "kN/m^2", "p_s"),
            Output("snow_factor", "Factor for the ground snow load (Eq. 7-3).", "1", "β"),
            Output("least_slope", "Slope below which the case is not required.", "deg", "θ_min"),
        ),
        formulas=(
            "θ_min = 70/W + 0.5 (W in ft); not required for θ < θ_min or θ > 70°",
            "W ≤ 20 ft: p_lee = 1.5 p_s/C_e, p_wind = 0",
            "W > 20 ft: p_lee = 1.2 (1 + β/2) p_s/C_e, p_wind = 0.3 p_s",
            "β = 1.5 − 0.025 p_g (lb/ft²), between 0.5 and 1.0",
        ),
        assumptions=("Wind can blow from either side: check both slopes as the leeward one.",),
        limitations=(
            "The balanced load is a separate case and does not add to the unbalanced one.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "7.6, 7.6.1, Eq. 7-3, Figure 7-5; commentary example 1", "Unbalanced loads for hip and gable roofs."
            ),
        ),
        related=(
            "mechanical/L-5005",
            "mechanical/L-5002",
            "mechanical/L-5007",
        ),
        formula=_formula,
    )
)
