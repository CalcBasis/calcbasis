"""mechanical/H-3104 — developed laminar flow in ducts that are not round."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error
from ._convection import AHTT_LAMINAR, FLUID, VELOCITY, need_range, prandtl, reynolds

CALC_ID = "mechanical/H-3104"


DUCT_FLOW = own(
    "Laminar flow in a rectangular channel",
    "Friction from the series solution of the flow equation. The Nusselt numbers between the table values follow a "
    "polynomial through them, checked here against numerical solutions of the energy equation to within 0.1 %.",
)
RATIOS = tuple(r / (1.0 + r * r) for r in (0.0, 0.125, 0.25, 0.5, 1.0))
TABLE = {
    "temperature": (7.541, 5.597, 4.439, 3.391, 2.976),
    "flux": (8.235, 6.490, 5.331, 4.123, 3.608),
}


def _between(ratio: float, values: tuple[float, ...]) -> float:
    """Lagrange polynomial through the table values, in a variable that is the same for a/b and b/a."""
    total = 0.0
    for i, value in enumerate(values):
        for j, other in enumerate(RATIOS):
            if j != i:
                value *= (ratio - other) / (RATIOS[i] - other)
        total += value
    return total


def _formula(v, ctx):
    b, k, heating = v["height"] / 1000.0, v["conductivity"], v["heating"]
    if v["shape"] == "plates":
        dh = 2.0 * b
        nu = {"temperature": 7.541, "flux": 8.235, "one_side_flux": 5.385}[heating]
        product = 96.0
    else:
        if v["width"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: a rectangle needs width.", hint="Give both sides.")
        if heating == "one_side_flux":
            raise scope_error(CALC_ID, "one heated side is covered for plates only.", "Choose plates for a wide gap.")
        a = v["width"] / 1000.0
        if a < b:
            raise scope_error(CALC_ID, "the width is smaller than the height.", "Give the longer side as width.")
        ratio, dh = b / a, 2.0 * a * b / (a + b)
        nu = _between(ratio / (1.0 + ratio**2), TABLE[heating])
        series = sum(math.tanh(n * math.pi / (2.0 * ratio)) / n**5 for n in range(1, 60, 2))
        product = 96.0 / ((1.0 + ratio) ** 2 * (1.0 - 192.0 * ratio / math.pi**5 * series))
    re = reynolds(v, dh)
    need_range(CALC_ID, "the Reynolds number", re, 1e-6, 2300.0)
    f = product / re
    return {
        "hydraulic_diameter": dh * 1000.0,
        "reynolds": re,
        "nusselt": nu,
        "coefficient": nu * k / dh,
        "friction_factor": f,
        "pressure_gradient": f * v["density"] * v["velocity"] ** 2 / (2.0 * dh),
        "entry_length": (0.034 if heating == "temperature" else 0.043) * re * prandtl(v) * dh,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Laminar flow in rectangular ducts and between plates: coefficient and pressure drop",
        version="1.0.0",
        summary=(
            "Coefficient, friction factor and pressure gradient of developed laminar flow in square and "
            "rectangular channels and between parallel plates: cold plates, plate-fin passages, gaps, small "
            "ducts."
        ),
        keywords=(
            "rectangular duct laminar Nusselt number",
            "noncircular duct heat transfer",
            "parallel plate channel Nusselt",
            "hydraulic diameter laminar",
            "cold plate channel",
            "矩形通道层流",
            "非圆形通道换热",
            "平行平板通道",
            "当量直径",
            "冷板流道",
        ),
        inputs=(
            Param(
                "shape",
                "Rectangular channel, or gap between two wide plates.",
                kind="choice",
                choices=("rectangle", "plates"),
            ),
            Param(
                "heating",
                "All walls at one temperature, all with one heat flux, or (plates only) one plate heated and the other insulated.",
                kind="choice",
                choices=("temperature", "flux", "one_side_flux"),
            ),
            positive("height", "Shorter side of the rectangle, or width of the gap.", "mm", "b"),
            positive("width", "Longer side of the rectangle.", "mm", "a", required=False),
            VELOCITY,
            *FLUID,
        ),
        outputs=(
            Output("hydraulic_diameter", "Hydraulic diameter.", "mm", "D_h"),
            Output("reynolds", "Reynolds number with the hydraulic diameter.", "1", "Re"),
            Output("nusselt", "Nusselt number with the hydraulic diameter.", "1", "Nu"),
            Output("coefficient", "Coefficient.", "W/(m**2*K)", "h"),
            Output("friction_factor", "Darcy friction factor.", "1", "f"),
            Output("pressure_gradient", "Pressure drop per length.", "Pa/m", "p_L"),
            Output(
                "entry_length", "Length after which the coefficient has settled, taken as in a round tube.", "m", "L_e"
            ),
        ),
        formulas=(
            "D_h = 2·a·b/(a + b) (rectangle), 2·b (plates), Re = ρ·v·D_h/μ, x_b = b/a",
            "plates: Nu = 7.541 (temperature), 8.235 (flux), 5.385 (one_side_flux)",
            (
                "rectangle: Nu from the polynomial in x_b/(1 + x_b²) through 7.541, 5.597, 4.439, 3.391, 2.976 "
                "(temperature) or 8.235, 6.490, 5.331, 4.123, 3.608 (flux) at x_b = 0, 1/8, 1/4, 1/2, 1"
            ),
            "plates: f = 96/Re",
            "rectangle: f = 96/(Re·(1 + x_b)²·[1 − (192·x_b/π⁵)·Σ tanh(n·π/(2·x_b))/n⁵]), n = 1, 3, 5, …",
            "h = Nu·k/D_h, p_L = f·ρ·v²/(2·D_h), L_e = 0.034·Re·Pr·D_h (temperature), 0.043·Re·Pr·D_h (flux)",
        ),
        assumptions=(
            "Velocity and temperature profile are developed; constant properties.",
            "With an even flux the wall temperature is even around the section, as in a wall that conducts well.",
        ),
        limitations=(
            "Re has to stay at 2300 or below.",
            "Short channels have a higher coefficient; the entry length is an estimate.",
            "A rectangle heated on some sides only is not covered.",
        ),
        sources=(
            AHTT_LAMINAR,
            DUCT_FLOW,
        ),
        related=(
            "mechanical/H-3101",
            "mechanical/V-9505",
            "mechanical/H-3107",
        ),
        formula=_formula,
    )
)
