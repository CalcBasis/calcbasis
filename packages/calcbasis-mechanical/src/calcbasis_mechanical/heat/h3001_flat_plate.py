"""mechanical/H-3001 — forced convection along a flat plate."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._convection import AHTT_PLATE, FLUID, FLUID_TEMPERATURE, VELOCITY, need_range, prandtl, reynolds, simpson

CALC_ID = "mechanical/H-3001"


def _formula(v, ctx):
    length, k = v["length"] / 1000.0, v["conductivity"]
    flux = v["heating"] == "flux"
    given = "heat_flux" if flux else "surface_temperature"
    if v[given] is None:
        raise CalcError("missing_input", f"{CALC_ID}: this heating needs {given}.", hint="Give it.")
    re, pr, start = reynolds(v, length), prandtl(v), v["transition_reynolds"]
    need_range(CALC_ID, "the Prandtl number", pr, 0.6, 1e5)
    need_range(CALC_ID, "the Reynolds number", re, 1000.0, 1e9)
    leading = (0.4587 if flux else 0.332) * pr ** (1.0 / 3.0)
    slope = 0.9922 * math.log10(start) - 3.013

    def nusselt(x):
        laminar = leading * math.sqrt(x)
        later = (leading * math.sqrt(start) * (x / start) ** slope) ** -10
        # Far below the transition the turbulent equation has no meaning, and the blend does not need it.
        if x > 2000.0:
            half = 0.455 / math.log(0.06 * x) ** 2 / 2.0
            turbulent = x * pr * half / (1.0 + 12.7 * (pr ** (2.0 / 3.0) - 1.0) * math.sqrt(half))
            later += turbulent**-10
        return (laminar**5 + later**-0.5) ** 0.2

    # The square root of the Reynolds number as variable takes the peak at the front edge away.
    def rate(s):
        if flux:
            return 2.0 * s**3 / nusselt(s * s) if s > 0.0 else 0.0
        return 2.0 * nusselt(s * s) / s if s > 0.0 else 2.0 * leading

    total = simpson(rate, 0.0, math.sqrt(re), 2000)
    mean = re**2 / total if flux else total
    h, end = mean * k / length, nusselt(re) * k / length
    area = length * v["width"] / 1000.0
    out = {
        "reynolds": re,
        "prandtl": pr,
        "end_coefficient": end,
        "mean_coefficient": h,
        "mean_nusselt": mean,
        "transition_length": start / re * length * 1000.0,
    }
    if flux:
        out["heat_flow"] = v["heat_flux"] * area
        out["mean_temperature"] = v["fluid_temperature"] + v["heat_flux"] / h
        out["end_temperature"] = v["fluid_temperature"] + v["heat_flux"] / end
        if min(out["mean_temperature"], out["end_temperature"]) < -273.15:
            raise scope_error(CALC_ID, "the plate falls below absolute zero.", "Check the heat flux.")
    else:
        out["heat_flow"] = h * area * (v["surface_temperature"] - v["fluid_temperature"])
    if start < re < 10.0 * start:
        ctx.warn("transition", "Much of the plate lies in the transition, whose start depends on the stream.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Forced convection on a flat plate: laminar, transitional and turbulent",
        version="1.0.0",
        summary=(
            "Local and mean coefficient of a plate in a parallel stream, through the laminar, transitional and "
            "turbulent part of the boundary layer, at an even temperature or an even heat flux: panels, roofs, "
            "hulls, boards in an air stream."
        ),
        keywords=(
            "flat plate convection coefficient",
            "turbulent boundary layer heat transfer",
            "wind over a panel coefficient",
            "parallel flow plate Nusselt number",
            "transition Reynolds number plate",
            "平板对流换热",
            "外掠平板",
            "湍流边界层换热",
            "混合边界层",
            "面板风冷",
        ),
        inputs=(
            Param(
                "heating",
                "Plate at an even temperature or with an even heat flux.",
                kind="choice",
                choices=("temperature", "flux"),
            ),
            VELOCITY,
            positive("length", "Length of the plate along the stream.", "mm", "L"),
            positive(
                "width",
                "Width of the plate; 1 m when left out.",
                "mm",
                "w",
                default=1000.0,
                default_reason="results per metre of width",
            ),
            FLUID_TEMPERATURE,
            temperature("surface_temperature", "Temperature of the plate, when that is even.", "t_s", required=False),
            Param(
                "heat_flux",
                "Heat flux from the plate, when that is even; negative when it takes up heat.",
                unit="W/m**2",
                symbol="q_w",
                required=False,
            ),
            *FLUID,
            Param(
                "transition_reynolds",
                "Reynolds number at which the boundary layer starts to turn turbulent: 40 000 to 100 000 in a disturbed stream, up to 500 000 in a very smooth one.",
                unit="1",
                symbol="Re_l",
                hard_min=30000.0,
                hard_max=500000.0,
                default=100000.0,
                default_reason="upper end of the usual range in practical, disturbed streams",
            ),
        ),
        outputs=(
            Output("reynolds", "Reynolds number at the end of the plate.", "1", "Re"),
            Output("prandtl", "Prandtl number.", "1", "Pr"),
            Output("end_coefficient", "Coefficient at the end of the plate.", "W/(m**2*K)", "h_e"),
            Output(
                "mean_coefficient", "Mean coefficient, mean flux over mean temperature difference.", "W/(m**2*K)", "h_a"
            ),
            Output("mean_nusselt", "Mean Nusselt number.", "1", "Nu"),
            Output("transition_length", "Distance from the front at which the transition starts.", "mm", "x_l"),
            Output("heat_flow", "Heat flow from one face of the plate.", "W", "Q"),
            Output("mean_temperature", "Mean temperature of a plate with an even flux.", "degC", "t_a"),
            Output("end_temperature", "Temperature at the end of a plate with an even flux.", "degC", "t_e"),
        ),
        formulas=(
            "Re_x = ρ·v·x/μ, Pr = μ·c/k, x_l = Re_l·μ/(ρ·v)",
            "Nu_l = 0.332·√Re_x·Pr^(1/3) (temperature), 0.4587·√Re_x·Pr^(1/3) (flux)",
            "Nu_t = Nu_l(Re_l)·(Re_x/Re_l)^n, n = 0.9922·log10 Re_l − 3.013",
            "c_f = 0.455/[ln(0.06·Re_x)]², Nu_u = Re_x·Pr·(c_f/2)/[1 + 12.7·(Pr^(2/3) − 1)·√(c_f/2)]",
            "Nu_x = [Nu_l⁵ + (Nu_t^(−10) + Nu_u^(−10))^(−1/2)]^(1/5), h_x = Nu_x·k/x, h_e = h_x(L)",
            "temperature: h_a = (1/L)·∫ h_x dx, Q = h_a·w·L·(t_s − t_f)",
            "flux: 1/h_a = (1/L)·∫ dx/h_x, Q = q_w·w·L, t_a = t_f + q_w/h_a, t_e = t_f + q_w/h_e",
            "Nu = h_a·L/k",
        ),
        assumptions=(
            "Smooth plate with a sharp front edge, stream parallel to it with little change of pressure.",
            "Properties are those at the mean of plate and stream temperature.",
            "Low speed, well below the speed of sound.",
        ),
        limitations=(
            "The start of the transition is uncertain; try both ends of its range.",
            "Pr has to be 0.6 or more: liquid metals are not covered.",
            "A blunt front edge, roughness or a tilted plate gives other values.",
        ),
        sources=(AHTT_PLATE,),
        related=(
            "mechanical/H-3002",
            "mechanical/H-3003",
            "mechanical/H-3201",
            "mechanical/H-4008",
        ),
        formula=_formula,
    )
)
