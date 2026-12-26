"""mechanical/U-7102 — pressure loss of a trickle bed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import positive
from ._trickle import (
    GAS_DENSITY,
    GAS_FLUX,
    HYDRODYNAMICS,
    LIQUID_DATA,
    LIQUID_FLUX,
    PARTICLE,
    SIZING,
    TENSION,
    VOID,
    Trickle,
    hydraulic,
)

CALC_ID = "mechanical/U-7102"


def _formula(v, ctx):
    bed = Trickle(v)
    tube = hydraulic(bed.d, bed.void)
    weber = bed.weber(v["surface_tension"])
    x = bed.martinelli(v["gas_flux"], v["gas_density"])
    scale = 2.0 * v["gas_flux"] ** 2 / (tube * v["gas_density"]) / 1000.0
    k = x * (bed.reynolds * weber) ** 0.25
    larachi = scale * (31.3 + 17.3 / math.sqrt(k)) / k**1.5
    y = x * bed.reynolds**2 / (0.001 + bed.reynolds**1.5)
    ellman = scale * (200.0 / y**1.2 + 85.0 / math.sqrt(y))
    worst = max(larachi, ellman) * v["height"]
    if v["pressure"] is not None:
        if v["pressure"] < 2.0 or v["pressure"] > 81.0:
            ctx.warn("pressure_range", "The equation of Larachi was fitted between 0.2 and 8.1 MPa.")
        if worst > 10.0 * v["pressure"]:
            ctx.warn("gas_expands", "The loss is above 10 % of the pressure: calculate the bed in slices.")
    if max(larachi, ellman) > 2.0 * min(larachi, ellman):
        ctx.warn("wide_scatter", "The two equations differ by more than a factor of two.")
    return {
        "gradient_larachi": larachi,
        "gradient_ellman": ellman,
        "loss_larachi": larachi * v["height"],
        "loss_ellman": ellman * v["height"],
        "flow_ratio": x,
        "reynolds": bed.reynolds,
        "weber": weber,
        "hydraulic_diameter": 1000.0 * tube,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure loss of a trickle bed: gas and liquid flowing down",
        version="1.0.0",
        summary=(
            "Pressure loss of a packed bed through which gas and liquid flow down together, by Ellman and by "
            "Larachi, from the mass flows per area, the particles and the properties."
        ),
        keywords=(
            "trickle bed pressure drop",
            "two-phase packed bed",
            "cocurrent downflow",
            "Ellman",
            "Larachi",
            "hydrotreater pressure drop",
            "滴流床压降",
            "气液并流",
            "固定床两相流",
            "加氢反应器压降",
            "涓流床",
        ),
        inputs=(
            PARTICLE,
            VOID,
            LIQUID_FLUX,
            *LIQUID_DATA,
            TENSION,
            GAS_FLUX,
            GAS_DENSITY,
            positive("height", "Height of the bed.", "m", "H"),
            positive(
                "pressure", "Absolute pressure at the inlet, to compare the loss with.", "bar", "p", required=False
            ),
        ),
        outputs=(
            Output("gradient_larachi", "Pressure loss per height by Larachi.", "kPa/m", "p_L"),
            Output("gradient_ellman", "Pressure loss per height by Ellman, low interaction.", "kPa/m", "p_E"),
            Output("loss_larachi", "Pressure loss of the bed by Larachi.", "kPa", "Δ p_L"),
            Output("loss_ellman", "Pressure loss of the bed by Ellman.", "kPa", "Δ p_E"),
            Output("flow_ratio", "Lockhart-Martinelli ratio, gas over liquid.", "1", "X_G"),
            Output("reynolds", "Reynolds number of the liquid.", "1", "Re_L"),
            Output("weber", "Weber number of the liquid.", "1", "We_L"),
            Output("hydraulic_diameter", "Hydraulic diameter of the bed.", "mm", "d_h"),
        ),
        formulas=(
            "Δp/H = 2·f·G²/(d_h·ρ_G), d_h = d_p·{16·ε_B³/[9·π·(1 − ε_B)²]}^(1/3)",
            "Larachi: f = κ^(−1.5)·(31.3 + 17.3/√κ), κ = X_G·(Re_L·We_L)^0.25",
            "Ellman: f = 200·(X_G·ξ)^(−1.2) + 85·(X_G·ξ)^(−0.5), ξ = Re_L²/(0.001 + Re_L^1.5)",
            "X_G = (G/L)·√(ρ_L/ρ_G), Re_L = L·d_p/μ_L, We_L = L²·d_p/(ρ_L·σ_L)",
        ),
        assumptions=(
            "Gas and liquid flow down through a bed of even particles; the properties are constant over the bed.",
            "The equation of Ellman uses the constants for trickling flow (low interaction).",
        ),
        limitations=(
            (
                "Both correlations scatter widely and often differ by a factor of two and more. The dissertation "
                "measured losses well above those by Ellman in a small bed. Take the higher value for the design."
            ),
            "The equation of Larachi was fitted to 0.2 to 8.1 MPa.",
            (
                "The two printed sources write the group of Larachi in different ways; here that of the article is "
                "used, in which the flow ratio stands outside the root."
            ),
            "Fines, crushed particles and coke raise the loss during the run.",
        ),
        sources=(
            HYDRODYNAMICS,
            SIZING,
        ),
        related=(
            "mechanical/S-6301",
            "mechanical/U-7103",
            "mechanical/U-7104",
            "mechanical/U-7101",
        ),
        formula=_formula,
    )
)
