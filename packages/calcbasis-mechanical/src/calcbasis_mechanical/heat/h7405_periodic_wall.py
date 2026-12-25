"""mechanical/H-7405 — periodic heat transfer of a layered wall."""

from __future__ import annotations

import cmath
import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error

CALC_ID = "mechanical/H-7405"


MATRIX = own(
    "Periodic heat flow through a layered wall",
    "Derived as the exact solution of the heat equation for a sine wave in each layer; the delay is counted beyond a "
    "whole period by following it from slow to fast swings.",
)
STEPS = 200


def _layers(rows) -> list[tuple[float, float]]:
    """Resistance and heat capacity of each layer per area."""
    out = []
    for n, row in enumerate(rows, 1):
        solid = [row[x] for x in ("thickness", "conductivity", "density", "specific_heat")]
        if row["resistance"] > 0.0 and not any(solid):
            out.append((row["resistance"], 0.0))
        elif row["resistance"] == 0.0 and all(solid):
            d, k, density, heat = solid
            out.append((d / 1000.0 / k, density * heat * d / 1000.0))
        else:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: layer {n} needs thickness, conductivity, density and specific_heat, or only a resistance.",
                hint="Give the one or the other.",
            )
    return out


def _matrix(layers, omega: float) -> tuple[complex, complex, complex]:
    """First, second and last entry of the matrix from the outside to the inside."""
    a, b, c, d = 1.0 + 0j, 0j, 0j, 1.0 + 0j
    for r, heat in layers:
        g = cmath.sqrt(1j * omega * r * heat)
        if abs(g) < 1e-6:
            p, q, s = 1.0 + 0j, r + 0j, 1j * omega * heat
        else:
            p, wave = cmath.cosh(g), cmath.sinh(g)
            q, s = r * wave / g, g * wave / r
        a, b, c, d = a * p + b * s, a * q + b * p, c * p + d * s, c * q + d * p
    return a, b, d


def _formula(v, ctx):
    layers = [(v["inner_film"], 0.0), *_layers(v["layers"]), (v["outer_film"], 0.0)]
    omega = 2.0 * math.pi / (v["period"] * 3600.0)
    if sum(math.sqrt(omega * r * c) for r, c in layers) > 100.0:
        raise scope_error(CALC_ID, "no swing of this period passes such a thick wall.", "Check the layers.")
    phase = 0.0
    for n in range(1, STEPS + 1):
        a, b, d = _matrix(layers, omega * (n / STEPS) ** 2)
        phase += (cmath.phase(b) - phase + math.pi) % (2.0 * math.pi) - math.pi
    hours = v["period"] / (2.0 * math.pi)
    steady = 1.0 / sum(r for r, _ in layers)
    through = 1.0 / abs(b)
    out = {
        "periodic_transmittance": through,
        "time_lag": phase * hours,
        "decrement": through / steady,
        "transmittance": steady,
        "inner_admittance": abs(d / b),
        "inner_lead": cmath.phase(d / b) * hours,
        "outer_admittance": abs(a / b),
        "inner_capacity": abs((d - 1.0) / b) / omega / 1000.0,
        "outer_capacity": abs((a - 1.0) / b) / omega / 1000.0,
    }
    if v["outdoor_amplitude"] is not None:
        out["inner_flux"] = through * v["outdoor_amplitude"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Layered wall with a daily swing: periodic transmittance, admittance and heat storage",
        version="1.0.0",
        summary=(
            "How a wall, roof or floor of any layers answers to a temperature that swings with a period such as a "
            "day: the heat let through, its delay, the admittance of both sides and the heat stored per area."
        ),
        keywords=(
            "periodic thermal transmittance",
            "dynamic thermal characteristics of building components",
            "thermal admittance wall",
            "areal heat capacity",
            "thermal mass wall",
            "heat transfer matrix method",
            "周期传热系数",
            "构件动态热特性",
            "热导纳",
            "单位面积蓄热量",
            "传热矩阵法",
            "墙体蓄热与延迟",
        ),
        inputs=(
            Param(
                "layers",
                "Layers from the inside to the outside; an air gap as a resistance alone.",
                kind="table",
                fields=(
                    Param(
                        "thickness",
                        "Thickness of the layer.",
                        unit="mm",
                        symbol="d_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="layer given by its resistance",
                    ),
                    Param(
                        "conductivity",
                        "Thermal conductivity.",
                        unit="W/(m*K)",
                        symbol="k_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="layer given by its resistance",
                    ),
                    Param(
                        "density",
                        "Density.",
                        unit="kg/m**3",
                        symbol="ρ_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="layer given by its resistance",
                    ),
                    Param(
                        "specific_heat",
                        "Specific heat.",
                        unit="J/(kg*K)",
                        symbol="c_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="layer given by its resistance",
                    ),
                    Param(
                        "resistance",
                        "Resistance of a layer without mass.",
                        unit="m**2*K/W",
                        symbol="r_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="layer given by its material",
                    ),
                ),
                min_rows=1,
                max_rows=12,
            ),
            Param(
                "inner_film",
                "Surface resistance inside.",
                unit="m**2*K/W",
                symbol="R_si",
                hard_min=0.0,
                default=0.13,
                default_reason="wall, level heat flow",
            ),
            Param(
                "outer_film",
                "Surface resistance outside.",
                unit="m**2*K/W",
                symbol="R_se",
                hard_min=0.0,
                default=0.04,
                default_reason="usual wind",
            ),
            positive("period", "Period of the swing.", "h", "T", default=24.0, default_reason="a day"),
            positive(
                "outdoor_amplitude",
                "Amplitude of the outdoor swing, for the swing of the heat flux.",
                "delta_degC",
                "A_e",
                required=False,
            ),
        ),
        outputs=(
            Output(
                "periodic_transmittance",
                "Swing of the heat flux inside per kelvin of swing outside.",
                "W/(m**2*K)",
                "Y_12",
            ),
            Output("time_lag", "Delay of this heat flux behind the temperature outside.", "h", "φ_12"),
            Output("decrement", "Periodic over steady transmittance.", "1", "f"),
            Output("transmittance", "Steady transmittance.", "W/(m**2*K)", "U"),
            Output(
                "inner_admittance", "Swing of the heat flux inside per kelvin of swing inside.", "W/(m**2*K)", "Y_11"
            ),
            Output("inner_lead", "Time by which this heat flux leads the temperature.", "h", "φ_11"),
            Output(
                "outer_admittance", "Swing of the heat flux outside per kelvin of swing outside.", "W/(m**2*K)", "Y_22"
            ),
            Output("inner_capacity", "Heat stored per area and kelvin for a swing inside.", "kJ/(m**2*K)", "C_1"),
            Output("outer_capacity", "Heat stored per area and kelvin for a swing outside.", "kJ/(m**2*K)", "C_2"),
            Output("inner_flux", "Swing of the heat flux inside for the swing outside.", "W/m**2", "q_1"),
        ),
        formulas=(
            "g_i = (j·ω·r_i·C_i)^(1/2), ω = 2·π/T, r_i = d_i/k_i, C_i = d_i·ρ_i·c_i",
            "Z_i = [cosh g_i, r_i·sinh(g_i)/g_i; g_i·sinh(g_i)/r_i, cosh g_i]",
            "Z = Z_si·Z_1·Z_2·…·Z_n·Z_se",
            "Y_12 = 1/|Z_B|, Y_11 = |Z_D/Z_B|, Y_22 = |Z_A/Z_B|",
            "φ_12 = T/(2·π)·arg Z_B, φ_11 = T/(2·π)·arg(Z_D/Z_B)",
            "C_1 = T/(2·π)·|(Z_D − 1)/Z_B|, C_2 = T/(2·π)·|(Z_A − 1)/Z_B|",
            "U = 1/(R_si + Σ r_i + R_se), f = Y_12/U",
            "q_1 = Y_12·A_e",
        ),
        assumptions=(
            "Heat flows square to the wall through layers that are even and touch each other.",
            "For the admittance and the stored heat of one side, the temperature of the other side is steady.",
            (
                "Z_A, Z_B and Z_D are the first, second and last entry of the matrix Z that turns temperature and "
                "heat flux outside into those inside."
            ),
        ),
        limitations=(
            (
                "These are the quantities that ISO 13786 deals with; its text was not read, so check its rules for "
                "air gaps, surface resistances and rounding."
            ),
            "Heat bridges, floors on the ground and layers with cavities open to the air need other methods.",
            "For the damping of the inner surface to the Chinese code use mechanical/H-7007.",
        ),
        sources=(MATRIX,),
        related=(
            "mechanical/H-2010",
            "mechanical/H-7007",
            "mechanical/H-7401",
            "mechanical/H-7001",
        ),
        formula=_formula,
    )
)
