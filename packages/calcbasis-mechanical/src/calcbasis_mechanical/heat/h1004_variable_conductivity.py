"""mechanical/H-1004 — conduction with a conductivity that depends on the temperature."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import FOURIER, positive, scope_error, temperature

CALC_ID = "mechanical/H-1004"


def _formula(v, ctx):
    t1, t2, d = v["temperature_1"], v["temperature_2"], v["thickness"] / 1000.0
    k0, ka, kb = v["conductivity_0"], v["conductivity_slope"], v["conductivity_square"]
    shape = v["shape"]

    def k(t):
        return k0 + ka * t + kb * t * t

    low, high = min(t1, t2), max(t1, t2)
    points = [low, high]
    if kb != 0.0 and low < -ka / (2.0 * kb) < high:
        points.append(-ka / (2.0 * kb))
    if min(k(t) for t in points) <= 0.0:
        raise scope_error(
            CALC_ID,
            "the conductivity is not positive in the whole range of temperature.",
            "Check the terms; they belong to temperatures in °C.",
        )
    if shape == "plane":
        surface_1 = surface_2 = v["area"]
        factor, middle = v["area"] / d, 0.5
    else:
        if v["inner_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a {shape} needs its inner_diameter.",
                hint="For a flat layer set shape to plane.",
            )
        r1 = v["inner_diameter"] / 2000.0
        r2 = r1 + d
        if shape == "cylinder":
            surface_1, surface_2 = (2.0 * math.pi * r * v["length"] for r in (r1, r2))
            log = math.log1p(d / r1)
            factor, middle = 2.0 * math.pi * v["length"] / log, math.log1p(d / 2.0 / r1) / log
        else:
            surface_1, surface_2 = (4.0 * math.pi * r**2 for r in (r1, r2))
            factor, middle = 4.0 * math.pi * r1 * r2 / d, r2 / (r1 + r2)

    def mean(a, b):
        return k0 + ka * (a + b) / 2.0 + kb * (a * a + a * b + b * b) / 3.0

    k_mean = mean(t1, t2)
    flow = k_mean * factor * (t1 - t2)
    # share of the conductivity integral used up between side 1 and the middle
    near, far = 0.0, 1.0
    for _ in range(100):
        x = (near + far) / 2.0
        t = t1 + x * (t2 - t1)
        if x * mean(t1, t) < middle * k_mean:
            near = x
        else:
            far = x
    return {
        "mean_conductivity": k_mean,
        "conductivity_1": k(t1),
        "conductivity_2": k(t2),
        "heat_flow": flow,
        "flux_1": flow / surface_1,
        "flux_2": flow / surface_2,
        "middle_temperature": t1 + (near + far) / 2.0 * (t2 - t1),
        "constant_middle_temperature": t1 + middle * (t2 - t1),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Conduction with a temperature dependent conductivity (wall, cylinder, sphere)",
        version="1.0.0",
        summary=(
            "Heat flow through one layer whose conductivity changes with the temperature as a polynomial of "
            "second degree, for a plane wall, a cylinder and a spherical shell, with the mean conductivity and "
            "the temperature in the middle of the layer."
        ),
        keywords=(
            "temperature dependent conductivity",
            "conductivity integral",
            "mean conductivity",
            "refractory conductivity",
            "variable k conduction",
            "变导热系数导热",
            "平均导热系数",
            "导热系数积分",
            "耐火材料导热",
        ),
        inputs=(
            Param("shape", "Shape of the layer.", kind="choice", choices=("plane", "cylinder", "sphere")),
            temperature("temperature_1", "Surface temperature on side 1, inside for a cylinder or a sphere.", "t_1"),
            temperature("temperature_2", "Surface temperature on side 2.", "t_2"),
            positive("thickness", "Thickness of the layer.", "mm", "d"),
            Param("conductivity_0", "Conductivity at 0 °C, the constant term.", unit="W/(m*K)", symbol="k_0"),
            Param(
                "conductivity_slope",
                "Linear term of the conductivity.",
                unit="W/(m*K**2)",
                symbol="k_a",
                required=False,
                default=0.0,
                default_reason="constant conductivity",
            ),
            Param(
                "conductivity_square",
                "Quadratic term of the conductivity.",
                unit="W/(m*K**3)",
                symbol="k_b",
                required=False,
                default=0.0,
                default_reason="conductivity linear in the temperature",
            ),
            positive("inner_diameter", "Inner diameter of a cylinder or a sphere.", "mm", "D_i", required=False),
            positive(
                "area",
                "Area of a plane layer.",
                "m**2",
                "A",
                required=False,
                default=1.0,
                default_reason="result per square metre",
            ),
            positive(
                "length",
                "Length of a cylinder.",
                "m",
                "L",
                required=False,
                default=1.0,
                default_reason="result per metre",
            ),
        ),
        outputs=(
            Output("mean_conductivity", "Mean conductivity between the two temperatures.", "W/(m*K)", "k_m"),
            Output("conductivity_1", "Conductivity on side 1.", "W/(m*K)", "k_1"),
            Output("conductivity_2", "Conductivity on side 2.", "W/(m*K)", "k_2"),
            Output("heat_flow", "Heat flow from side 1 to side 2.", "W", "Q"),
            Output("flux_1", "Heat flux at side 1.", "W/m**2", "q_1"),
            Output("flux_2", "Heat flux at side 2.", "W/m**2", "q_2"),
            Output("middle_temperature", "Temperature in the middle of the thickness.", "degC", "t_m"),
            Output("constant_middle_temperature", "The same with a constant conductivity.", "degC", "t_mc"),
        ),
        formulas=(
            "k(t) = k_0 + k_a·t + k_b·t²",
            "k_m = k_0 + k_a·(t_1 + t_2)/2 + k_b·(t_1² + t_1·t_2 + t_2²)/3",
            "Q = k_m·S_c·(t_1 − t_2)",
            "S_c = A/d (plane), 2·π·L/ln(r_2/r_1) (cylinder), 4·π·r_1·r_2/(r_2 − r_1) (sphere)",
            "∫k dt from t_m to t_1 = f_m·k_m·(t_1 − t_2)",
            ("f_m = 1/2 (plane), ln(r_m/r_1)/ln(r_2/r_1) (cylinder), r_2/(r_1 + r_2) (sphere), r_m = (r_1 + r_2)/2"),
        ),
        assumptions=("Steady heat flow without a heat source. The conductivity depends on the temperature only.",),
        limitations=(
            (
                "The polynomial must stay positive between the two temperatures and should not be used outside the "
                "range it was fitted in."
            ),
            (
                "Give surface temperatures; films and further layers need an iteration with mechanical/H-1001 and the "
                "mean conductivity."
            ),
        ),
        sources=(FOURIER,),
        related=(
            "mechanical/H-1001",
            "mechanical/H-1002",
            "mechanical/H-1003",
            "mechanical/P-127",
        ),
        formula=_formula,
    )
)
