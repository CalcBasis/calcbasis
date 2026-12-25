"""mechanical/H-3002 — laminar flow along a plate whose heated part starts late."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._convection import AHTT_PLATE, FLUID, FLUID_TEMPERATURE, VELOCITY, need_range, prandtl, reynolds, simpson

CALC_ID = "mechanical/H-3002"


def _formula(v, ctx):
    first, long_, k = v["unheated_length"] / 1000.0, v["heated_length"] / 1000.0, v["conductivity"]
    flux = v["heating"] == "flux"
    given = "heat_flux" if flux else "surface_temperature"
    if v[given] is None:
        raise CalcError("missing_input", f"{CALC_ID}: this heating needs {given}.", hint="Give it.")
    last = first + long_
    re, pr = reynolds(v, last), prandtl(v)
    need_range(CALC_ID, "the Prandtl number", pr, 0.6, 1e5)
    need_range(CALC_ID, "the Reynolds number", re, 1000.0, 500000.0)
    base = (0.4587 if flux else 0.332) * k * math.sqrt(re / last) * pr ** (1.0 / 3.0)

    def local(x, start):
        return base / math.sqrt(x) / (1.0 - (start / x) ** 0.75) ** (1.0 / 3.0)

    def mean(start):
        if not flux:
            return (
                2.0
                * base
                * ((last**0.75 - start**0.75) ** (2.0 / 3.0) - (first**0.75 - start**0.75) ** (2.0 / 3.0))
                / long_
            )
        low, high = ((x**0.75 - start**0.75) ** (1.0 / 3.0) for x in (first, last))

        # With w = (x^(3/4) − x_0^(3/4))^(1/3), dx/h_x becomes a smooth function of w.
        def resistance(w):
            x = (w**3 + start**0.75) ** (4.0 / 3.0)
            return 4.0 * w**3 * math.sqrt(x) / base

        return long_ / simpson(resistance, low, high)

    h, end = mean(first), local(last, first)
    q = v["heat_flux"] if flux else h * (v["surface_temperature"] - v["fluid_temperature"])
    out = {
        "reynolds": re,
        "prandtl": pr,
        "end_coefficient": end,
        "mean_coefficient": h,
        "gain": h / mean(0.0),
        "mean_flux": q,
        "mean_temperature": v["fluid_temperature"] + q / h,
        "end_temperature": v["fluid_temperature"] + q / end if flux else v["surface_temperature"],
    }
    if min(out["mean_temperature"], out["end_temperature"]) < -273.15:
        raise scope_error(CALC_ID, "the plate falls below absolute zero.", "Check the heat flux.")
    if re > 1e5:
        ctx.warn("may_be_turbulent", "Above Re = 100 000 only a very smooth stream stays laminar.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Laminar convection on a plate with an unheated start",
        version="1.0.0",
        summary=(
            "Local and mean coefficient of a heated strip that begins some way behind the front edge of a plate "
            "in laminar flow, at an even temperature or an even heat flux: chips on a board, film heaters, "
            "sensors in a wall."
        ),
        keywords=(
            "unheated starting length",
            "heated strip on a plate",
            "laminar plate uniform heat flux",
            "film heater in an air stream",
            "hot film sensor convection",
            "未加热起始段",
            "平板局部加热",
            "层流平板换热",
            "恒热流平板",
            "薄膜加热片",
        ),
        inputs=(
            Param(
                "heating",
                "Heated part at an even temperature or with an even heat flux.",
                kind="choice",
                choices=("temperature", "flux"),
            ),
            VELOCITY,
            Param(
                "unheated_length",
                "Distance from the front edge to the start of the heated part.",
                unit="mm",
                symbol="x_0",
                hard_min=0.0,
            ),
            positive("heated_length", "Length of the heated part along the stream.", "mm", "L"),
            FLUID_TEMPERATURE,
            temperature(
                "surface_temperature", "Temperature of the heated part, when that is even.", "t_s", required=False
            ),
            Param(
                "heat_flux",
                "Heat flux from the heated part, when that is even.",
                unit="W/m**2",
                symbol="q_w",
                required=False,
            ),
            *FLUID,
        ),
        outputs=(
            Output("reynolds", "Reynolds number at the end of the heated part.", "1", "Re"),
            Output("prandtl", "Prandtl number.", "1", "Pr"),
            Output("end_coefficient", "Coefficient at the end of the heated part.", "W/(m**2*K)", "h_e"),
            Output("mean_coefficient", "Mean coefficient of the heated part.", "W/(m**2*K)", "h_a"),
            Output(
                "gain", "Mean coefficient over that of the same strip on a plate heated from its front.", "1", "x_g"
            ),
            Output("mean_flux", "Mean heat flux.", "W/m**2", "q_A"),
            Output("mean_temperature", "Mean temperature of the heated part.", "degC", "t_a"),
            Output("end_temperature", "Temperature at its end.", "degC", "t_e"),
        ),
        formulas=(
            "Re = ρ·v·(x_0 + L)/μ, Pr = μ·c/k, x_e = x_0 + L",
            (
                "h_x = C·k·√(ρ·v/(μ·x))·Pr^(1/3)/[1 − (x_0/x)^(3/4)]^(1/3), C = 0.332 (temperature), 0.4587 (flux), "
                "h_e = h_x(x_e)"
            ),
            "temperature: h_a = 2·C·k·√(ρ·v/μ)·Pr^(1/3)·(x_e^(3/4) − x_0^(3/4))^(2/3)/L",
            "flux: 1/h_a = (1/L)·∫ dx/h_x from x_0 to x_e",
            "q_A = h_a·(t_s − t_f) (temperature), q_w (flux), t_a = t_f + q_A/h_a, t_e = t_f + q_A/h_e (flux)",
            "x_g = h_a/h_a0, h_a0 from h_x with x_0 = 0 inside the bracket only",
        ),
        assumptions=(
            ("Laminar flow parallel to a smooth plate; the part before the strip takes the temperature of the fluid."),
            "Properties are those at the mean of surface and stream temperature.",
        ),
        limitations=(
            "Above a Reynolds number of about 100 000 the flow may be turbulent: use mechanical/H-3001 there.",
            "Heat that spreads inside the plate makes the real strip longer.",
        ),
        sources=(AHTT_PLATE,),
        related=(
            "mechanical/H-3001",
            "mechanical/H-3003",
        ),
        formula=_formula,
    )
)
