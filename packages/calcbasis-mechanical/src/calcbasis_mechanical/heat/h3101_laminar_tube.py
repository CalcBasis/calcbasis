"""mechanical/H-3101 — laminar flow in a tube with a thermal entry length."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._convection import AHTT_LAMINAR, ENERGY, FLUID, VELOCITY, need_range, prandtl, reynolds

CALC_ID = "mechanical/H-3101"


def _formula(v, ctx):
    d, length, k = v["diameter"] / 1000.0, v["length"], v["conductivity"]
    flux = v["heating"] == "flux"
    given = "heat_flux" if flux else "wall_temperature"
    if v[given] is None:
        raise CalcError("missing_input", f"{CALC_ID}: this heating needs {given}.", hint="Give it.")
    re, pr = reynolds(v, d), prandtl(v)
    need_range(CALC_ID, "the Reynolds number", re, 1e-6, 2300.0)
    gz = re * pr * d / length
    need_range(CALC_ID, "the Graetz number", gz, 1e-6, 1e7)
    root = gz ** (1.0 / 3.0)
    stream = v["density"] * v["velocity"] * v["specific_heat"]  # W/(m²·K) of the section
    out = {"reynolds": re, "prandtl": pr, "graetz": gz, "entry_length": (0.043 if flux else 0.034) * re * pr * d}
    if flux:
        if gz <= 667.0:
            end = 4.364 + 0.263 * gz**0.506 * math.exp(-41.0 / gz)
        else:
            end = 1.302 * root - (0.5 if gz <= 2e4 else 1.0)
        outlet = v["inlet_temperature"] + 4.0 * v["heat_flux"] * length / (stream * d)
        wall = outlet + v["heat_flux"] * d / (end * k)
        if min(outlet, wall) < -273.15:
            raise scope_error(CALC_ID, "the fluid falls below absolute zero.", "Check the heat flux.")
        out["end_wall_temperature"] = wall
    else:
        end = 3.657 + 0.2362 * gz**0.488 * math.exp(-57.2 / gz) if gz <= 1000.0 else 1.077 * root - 0.7
        mean = 3.657 / math.tanh(2.264 / root + 1.7 / root**2) + 0.0499 * gz * math.tanh(1.0 / gz)
        out["mean_coefficient"] = mean * k / d
        gap = v["inlet_temperature"] - v["wall_temperature"]
        outlet = v["wall_temperature"] + gap * math.exp(-4.0 * mean / gz)
    out["end_coefficient"] = end * k / d
    out["outlet_temperature"] = outlet
    out["heat_flow"] = stream * math.pi * d**2 / 4.0 * (outlet - v["inlet_temperature"])
    if re * pr < 100.0:
        ctx.warn("axial_conduction", "Pe is below 100, so heat that flows along the axis is no longer small.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Laminar flow in a round tube: entry length, coefficient and outlet temperature",
        version="1.0.0",
        summary=(
            "Local and mean coefficient, outlet and wall temperature of slow or viscous flow in a tube whose "
            "temperature profile still develops, with an even wall temperature or an even heat flux: oil lines, "
            "capillaries, small channels."
        ),
        keywords=(
            "Graetz problem",
            "thermal entry length laminar",
            "laminar pipe flow Nusselt number",
            "oil in a heated tube",
            "microchannel heat transfer",
            "格雷茨数",
            "热入口段",
            "层流换热",
            "管内层流",
            "微通道换热",
        ),
        inputs=(
            Param(
                "heating",
                "Wall at an even temperature or with an even heat flux.",
                kind="choice",
                choices=("temperature", "flux"),
            ),
            positive("diameter", "Inside diameter.", "mm", "D"),
            VELOCITY,
            positive("length", "Heated or cooled length, behind an unheated start.", "m", "L"),
            temperature("inlet_temperature", "Mean temperature of the fluid at the inlet.", "t_1"),
            temperature("wall_temperature", "Temperature of the wall, when that is even.", "t_w", required=False),
            Param(
                "heat_flux",
                "Heat flux into the fluid, when that is even; negative for cooling.",
                unit="W/m**2",
                symbol="q_w",
                required=False,
            ),
            *FLUID,
        ),
        outputs=(
            Output("reynolds", "Reynolds number.", "1", "Re"),
            Output("prandtl", "Prandtl number.", "1", "Pr"),
            Output("graetz", "Graetz number at the end.", "1", "Gz"),
            Output("entry_length", "Length after which the coefficient is within 5 % of its final value.", "m", "L_e"),
            Output("end_coefficient", "Local coefficient at the end.", "W/(m**2*K)", "h_e"),
            Output("mean_coefficient", "Mean coefficient, for an even wall temperature.", "W/(m**2*K)", "h_a"),
            Output("outlet_temperature", "Mean temperature of the fluid at the outlet.", "degC", "t_2"),
            Output("end_wall_temperature", "Temperature of the wall at the end, for an even flux.", "degC", "t_we"),
            Output("heat_flow", "Heat flow into the fluid.", "W", "Q"),
        ),
        formulas=(
            "Re = ρ·v·D/μ, Pr = μ·c/k, Gz = Re·Pr·D/L",
            "L_e = 0.034·Re·Pr·D (temperature), 0.043·Re·Pr·D (flux)",
            ("temperature: Nu_e = 3.657 + 0.2362·Gz^0.488·exp(−57.2/Gz) (Gz ≤ 1000), 1.077·Gz^(1/3) − 0.7 (Gz > 1000)"),
            "temperature: Nu_a = 3.657/tanh(2.264·Gz^(−1/3) + 1.7·Gz^(−2/3)) + 0.0499·Gz·tanh(1/Gz)",
            (
                "flux: Nu_e = 4.364 + 0.263·Gz^0.506·exp(−41/Gz) (Gz ≤ 667), 1.302·Gz^(1/3) − 0.5 (Gz ≤ 20 000), "
                "1.302·Gz^(1/3) − 1 (above)"
            ),
            "h_e = Nu_e·k/D, h_a = Nu_a·k/D",
            "temperature: t_2 = t_w + (t_1 − t_w)·exp(−4·h_a·L/(ρ·v·c·D)), Q = ρ·v·c·(π·D²/4)·(t_2 − t_1)",
            "flux: Q = q_w·π·D·L, t_2 = t_1 + 4·q_w·L/(ρ·v·c·D), t_we = t_2 + q_w/h_e",
        ),
        assumptions=(
            "The velocity profile is developed before the heating starts.",
            "Constant properties, taken at the mean temperature of the fluid.",
        ),
        limitations=(
            "Re has to stay at 2300 or below.",
            "In wide tubes with a large temperature difference natural convection adds to the coefficient.",
            "A strong change of the viscosity at the wall is not included.",
            "Pe = Re·Pr has to be large, about 100 or more, or heat also flows along the axis.",
        ),
        sources=(
            AHTT_LAMINAR,
            ENERGY,
        ),
        related=(
            "mechanical/H-3104",
            "mechanical/H-3107",
            "mechanical/V-9102",
            "mechanical/P-813",
        ),
        formula=_formula,
    )
)
