"""mechanical/H-3106 — turbulent flow in smooth and rough tubes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive
from ._convection import (
    AHTT_TURBULENT,
    FLUID,
    VELOCITY,
    gnielinski,
    need_range,
    prandtl,
    reynolds,
    rough_friction,
    smooth_friction,
)

CALC_ID = "mechanical/H-3106"


def _formula(v, ctx):
    d, k, pr = v["diameter"] / 1000.0, v["conductivity"], prandtl(v)
    re, relative = reynolds(v, d), v["roughness"] / v["diameter"]
    need_range(CALC_ID, "the Reynolds number", re, 4000.0, 5e6)
    need_range(CALC_ID, "the Prandtl number", pr, 0.6, 1e5)
    need_range(CALC_ID, "the relative roughness", relative, 0.0, 0.05)
    plain, rough = smooth_friction(re), rough_friction(re, relative)
    height = re * relative * math.sqrt(rough / 8.0)
    smooth = gnielinski(re, pr, plain)
    change = 1.0
    if v["wall_viscosity"] is not None:
        ratio = v["dynamic_viscosity"] / v["wall_viscosity"]
        need_range(CALC_ID, "the ratio of the viscosities", ratio, 0.025, 12.5)
        smooth *= ratio ** (0.11 if ratio > 1.0 else 0.25)
        if 0.5 <= ratio <= 3.0:
            change = (7.0 - ratio) / 6.0 if ratio > 1.0 else ratio**-0.24
        elif height < 5.0:
            ctx.warn(
                "friction_uncorrected", "The viscosity ratio is outside 0.5 to 3, so the friction is not corrected."
            )
    out = {
        "reynolds": re,
        "prandtl": pr,
        "roughness_reynolds": height,
        "smooth_nusselt": smooth,
    }
    nu, f = smooth, plain * change if height < 5.0 else rough
    if height > 70.0:
        if re >= 1e4 and pr <= 10.0 and relative >= 0.002:
            root = math.sqrt(rough / 8.0)
            nu = rough / 8.0 * re * pr / (1.0 + root * (4.5 * height**0.2 * math.sqrt(pr) - 8.48))
            out["rough_nusselt"] = nu
        else:
            ctx.warn(
                "rough_out_of_range",
                "Fully rough, but outside the range of the rough equation: the smooth tube is used.",
            )
    elif height >= 5.0:
        ctx.warn("partly_rough", "Between smooth and fully rough: the coefficient of the smooth tube is a low value.")
    return {
        **out,
        "coefficient": nu * k / d,
        "friction_factor": f,
        "pressure_gradient": f * v["density"] * v["velocity"] ** 2 / (2.0 * d),
        "heat_gain": nu / smooth,
        "friction_gain": f / plain,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Turbulent flow in a rough tube: coefficient and pressure drop",
        version="1.0.0",
        summary=(
            "Coefficient, friction factor and pressure gradient of turbulent flow in a tube with a rough wall "
            "beside the smooth tube: how far roughness raises heat transfer and pumping power, with the "
            "correction for the viscosity at the wall."
        ),
        keywords=(
            "rough pipe heat transfer",
            "roughness Reynolds number",
            "enhanced tube heat transfer",
            "Gnielinski with viscosity correction",
            "Bhatti Shah rough tube",
            "粗糙管换热",
            "粗糙度雷诺数",
            "强化传热管",
            "管内湍流换热",
            "壁面粘度修正",
        ),
        inputs=(
            positive("diameter", "Inside diameter.", "mm", "D"),
            VELOCITY,
            Param("roughness", "Height of the roughness of the wall.", unit="mm", symbol="ε", hard_min=0.0),
            *FLUID,
            positive(
                "wall_viscosity",
                "Dynamic viscosity of a liquid at the wall temperature; no correction when left out.",
                "mPa*s",
                "μ_w",
                required=False,
            ),
        ),
        outputs=(
            Output("reynolds", "Reynolds number.", "1", "Re"),
            Output("prandtl", "Prandtl number.", "1", "Pr"),
            Output(
                "roughness_reynolds", "Roughness Reynolds number: below 5 smooth, above 70 fully rough.", "1", "Re_ε"
            ),
            Output("smooth_nusselt", "Nusselt number of the smooth tube.", "1", "Nu_s"),
            Output("rough_nusselt", "Nusselt number of the fully rough tube.", "1", "Nu_r"),
            Output(
                "coefficient",
                "Coefficient to use: rough when fully rough and in range, else that of the smooth tube.",
                "W/(m**2*K)",
                "h",
            ),
            Output("friction_factor", "Darcy friction factor to go with it.", "1", "f"),
            Output("pressure_gradient", "Pressure drop per length.", "Pa/m", "p_L"),
            Output("heat_gain", "Coefficient over that of the smooth tube.", "1", "x_h"),
            Output("friction_gain", "Friction factor over that of the smooth tube.", "1", "x_f"),
        ),
        formulas=(
            "Re = ρ·v·D/μ, Pr = μ·c/k, Re_ε = Re·(ε/D)·√(f_r/8)",
            "f_s = [1.82·log10 Re − 1.64]^(−2), f_r = {1.8·log10[6.9/Re + (ε/(3.7·D))^1.11]}^(−2)",
            (
                "Nu_s = (f_s/8)·(Re − 1000)·Pr/[1 + 12.7·√(f_s/8)·(Pr^(2/3) − 1)]·x_μ^n, x_μ = μ/μ_w, n = 0.11 (x_μ > "
                "1), 0.25 (x_μ < 1)"
            ),
            "Nu_r = (f_r/8)·Re·Pr/{1 + √(f_r/8)·[4.5·Re_ε^0.2·√Pr − 8.48]}",
            "h = Nu_r·k/D (Re_ε > 70), Nu_s·k/D (else), f = f_r (Re_ε ≥ 5), f_s·K (Re_ε < 5)",
            "K = (7 − x_μ)/6 (x_μ > 1), x_μ^(−0.24) (x_μ < 1), p_L = f·ρ·v²/(2·D)",
            "x_h = h·D/(k·Nu_s), x_f = f/f_s",
        ),
        assumptions=(
            "Developed flow in a long tube, properties at the mean temperature of the fluid.",
            "The roughness is irregular like that of sand or corrosion.",
        ),
        limitations=(
            "Between Re_ε = 5 and 70 the coefficient of the smooth tube is returned, which lies on the low side.",
            "Fully rough: Re from 10 000, Pr from 0.5 to 10, ε/D from 0.002 to 0.05.",
            "Ribs, dimples and spiral grooves have equations of their own.",
            "For a gas with a hot wall the coefficient is lower than given.",
        ),
        sources=(AHTT_TURBULENT,),
        related=(
            "mechanical/P-813",
            "mechanical/V-9102",
            "mechanical/H-3105",
            "mechanical/H-3107",
        ),
        formula=_formula,
    )
)
