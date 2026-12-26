"""mechanical/N-7009 — pressure loss of plastic and copper heating pipes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..piping.p122_water_properties import density, viscosity
from ._common import JGJ_142_PIPES, missing, scope_error

CALC_ID = "mechanical/N-7009"


def _friction(pipe: str, reynolds: float, diameter: float) -> float:
    """Friction factor of clause 3.6.2 or 3.6.3; the diameter is in m."""
    if pipe == "copper":
        root = 0.15
        for _ in range(60):
            root = -0.5 / math.log10(2.51 / (reynolds * root) + 1e-5 / (3.72 * diameter))
        return root**2
    rough = math.log10(3.7 * diameter / 1e-5)
    b = min(2.0, 1.0 + math.log10(reynolds) / math.log10(500.0 * diameter / 1e-5))
    return (0.5 * (b / 2.0 + 1.312 * (2.0 - b) * rough / (math.log10(reynolds) - 1.0)) / rough) ** 2


def _formula(v, ctx):
    inner, outer, wall = v["inner_diameter"], v["outer_diameter"], v["wall"]
    if inner is None and (outer is None or wall is None):
        raise missing(CALC_ID, "the size of the pipe is missing.", "Give inner_diameter, or outer_diameter and wall.")
    if inner is not None and (outer is not None or wall is not None):
        raise scope_error(CALC_ID, "the size is given twice.", "Give inner_diameter, or outer_diameter and wall.")
    if inner is None:
        inner = 0.5 * (2.0 * outer + v["outer_tolerance"] - 4.0 * wall - 2.0 * v["wall_tolerance"])
    if not 3.0 <= inner <= 200.0:
        raise scope_error(CALC_ID, f"the inner diameter is {inner:.3g} mm.", "The method is for pipes of 3 to 200 mm.")
    if (v["flow"] is None) == (v["velocity"] is None):
        if v["flow"] is None:
            raise missing(CALC_ID, "the water flow is missing.", "Give flow or velocity.")
        raise scope_error(CALC_ID, "flow and velocity are both given.", "Give one of flow and velocity.")
    d, t = inner / 1000.0, v["water_temperature"]
    speed = v["velocity"] if v["flow"] is None else 4.0 * v["flow"] / (3600.0 * math.pi * d**2)
    if speed > 10.0:
        raise scope_error(CALC_ID, f"the water would flow at {speed:.0f} m/s.", "Check the flow and the diameter.")
    rho = density(t)
    reynolds = d * speed * rho / (viscosity(t) / 1000.0)
    if reynolds < 100.0:
        raise scope_error(CALC_ID, f"the Reynolds number is only {reynolds:.0f}.", "Use λ = 64/Re for this flow.")
    factor, dynamic = _friction(v["pipe"], reynolds, d), rho * speed**2 / 2.0
    friction, local = factor * dynamic / d, v["local_coefficients"] * dynamic
    loss = friction * v["length"] + local
    if reynolds < 2320.0:
        ctx.warn("laminar", "The flow is laminar (Re below 2320). The equation of the code is for turbulent flow.")
    if speed < 0.25 * (1.0 - 1e-9):
        ctx.warn("slow_water", "Clause 3.5.11 advises at least 0.25 m/s so that the water carries air along.")
    if loss > 30000.0 * (1.0 + 1e-9):
        ctx.warn("high_loss", "Clause 3.6.7 advises at most 30 kPa for a loop with its manifold.")
    return {
        "pressure_loss": loss / 1000.0,
        "friction_per_length": friction,
        "water_velocity": speed,
        "friction_factor": factor,
        "reynolds": reynolds,
        "diameter": inner,
        "local_loss": local / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure loss of plastic, composite and copper heating pipes (JGJ 142)",
        version="1.0.0",
        summary=(
            "Friction factor, friction per metre and pressure loss of plastic, aluminium-plastic composite and "
            "copper pipes of radiant heating and cooling after clause 3.6 of JGJ 142-2012, with the inner "
            "diameter from the tolerances."
        ),
        keywords=(
            "plastic pipe friction",
            "PEX pipe pressure loss",
            "composite pipe",
            "copper pipe",
            "floor heating pressure loss",
            "PE-RT pipe",
            "塑料管比摩阻",
            "铝塑复合管",
            "铜管阻力",
            "地暖管阻力",
            "加热管水力计算",
        ),
        inputs=(
            Param(
                "pipe",
                "Plastic or aluminium-plastic composite pipe, or copper pipe.",
                kind="choice",
                choices=("plastic", "copper"),
                default="plastic",
                default_reason="most common pipe",
            ),
            Param(
                "inner_diameter",
                "Inner diameter; or give outer diameter and wall.",
                unit="mm",
                symbol="d_n",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "outer_diameter",
                "Outer diameter.",
                unit="mm",
                symbol="d_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "wall", "Wall thickness.", unit="mm", symbol="δ", hard_min=0.0, hard_min_exclusive=True, required=False
            ),
            Param(
                "outer_tolerance",
                "Tolerance of the outer diameter.",
                unit="mm",
                symbol="Δd_w",
                hard_min=0.0,
                default=0.0,
                default_reason="nominal size",
            ),
            Param(
                "wall_tolerance",
                "Tolerance of the wall thickness.",
                unit="mm",
                symbol="Δδ",
                hard_min=0.0,
                default=0.0,
                default_reason="nominal size",
            ),
            Param(
                "flow",
                "Water flow; or give the velocity.",
                unit="m**3/h",
                symbol="G",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "velocity",
                "Water velocity, instead of the flow.",
                unit="m/s",
                symbol="v_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
                required=False,
            ),
            Param(
                "water_temperature",
                "Mean temperature of the water.",
                unit="degC",
                symbol="t_m",
                hard_min=2.0,
                hard_max=95.0,
            ),
            Param("length", "Length of the pipe.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "local_coefficients",
                "Sum of the local loss coefficients.",
                unit="1",
                symbol="ζ",
                hard_min=0.0,
                default=0.0,
                default_reason="friction only",
            ),
        ),
        outputs=(
            Output("pressure_loss", "Pressure loss.", "kPa", "ΔP"),
            Output("friction_per_length", "Friction loss per metre.", "Pa/m", "R"),
            Output("water_velocity", "Water velocity.", "m/s", "v"),
            Output("friction_factor", "Friction factor.", "1", "λ"),
            Output("reynolds", "Reynolds number.", "1", "Re"),
            Output("diameter", "Inner diameter used.", "mm", "d_c"),
            Output("local_loss", "Loss of bends and fittings.", "kPa", "ΔP_j"),
        ),
        formulas=(
            "d_c = d_n, or 0.5·(2·d_w + Δd_w − 4·δ − 2·Δδ)",
            "v = v_g, or 4·G/(3600·π·d_c²), Re = d_c·v/μ_t",
            "plastic: b = 1 + lg Re/lg(500·d_c/k_d), not above 2, k_d = 1·10⁻⁵ m",
            "plastic: λ = {0.5·[b/2 + 1.312·(2 − b)·lg(3.7·d_c/k_d)/(lg Re − 1)]/lg(3.7·d_c/k_d)}²",
            "copper: 1/√λ = −2·lg[2.51/(Re·√λ) + K/(3.72·d_c)], K = 1·10⁻⁵ m",
            "R = λ·ρ·v²/(2·d_c)",
            "ΔP_j = ζ·ρ·v²/2, ΔP = R·l + ΔP_j",
        ),
        assumptions=(
            ("The pipe is full of clean water. Density and viscosity follow from the temperature (mechanical/P-122)."),
            ("The equation for plastic pipes was made for composite pipes; the code uses it for all plastic pipes."),
        ),
        limitations=(
            "The equations are for turbulent flow. Below Re = 2320 use λ = 64/Re.",
            "Tables of annex D take 1000 kg/m³ and 55 °C, so they give about 1.5 % more than this.",
            "Water with glycol needs its own density and viscosity: use mechanical/P-303 and mechanical/P-304.",
            "Panels and mats of capillary tubes: use the test report of the maker.",
        ),
        sources=(JGJ_142_PIPES,),
        related=(
            "mechanical/N-7008",
            "mechanical/P-303",
            "mechanical/P-304",
        ),
        formula=_formula,
    )
)
