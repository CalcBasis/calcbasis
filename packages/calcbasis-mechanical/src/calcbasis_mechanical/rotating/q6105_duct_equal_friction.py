"""mechanical/Q-6105 — air duct size by equal friction."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..piping.p303_friction_factor import colebrook
from ._common import DUCT, scope_error

CALC_ID = "mechanical/Q-6105"


def _formula(v, ctx):
    q = v["flow"] / 3600.0
    rho, mu = v["density"], v["viscosity"] / 1000.0
    rough = v["roughness"] / 1000.0
    height = None if v["height"] is None else v["height"] / 1000.0

    def state(size: float) -> tuple[float, float, float, float, float]:
        """Velocity, hydraulic diameter, Reynolds number, friction factor and loss per metre; size in m."""
        if height is None:
            area, hydraulic = math.pi / 4.0 * size**2, size
        else:
            area, hydraulic = size * height, 2.0 * size * height / (size + height)
        u = q / area
        re = rho * u * hydraulic / mu
        relative = min(rough / hydraulic, 0.05)
        f = 64.0 / re if re < 2300.0 else colebrook(re, relative)
        return u, hydraulic, re, f, f / hydraulic * 0.5 * rho * u * u

    low, high = 1e-3, 100.0
    if state(high)[4] > v["friction_rate"] or state(low)[4] < v["friction_rate"]:
        raise scope_error(
            CALC_ID, "no size between 1 mm and 100 m gives this friction loss.", "Check flow, friction rate and height."
        )
    for _ in range(200):
        middle = math.sqrt(low * high)
        if state(middle)[4] > v["friction_rate"]:
            low = middle
        else:
            high = middle
        if high / low - 1.0 < 1e-13:
            break
    size = high
    limit = v["largest_velocity"]
    if limit is not None and state(size)[0] > limit:
        size = math.sqrt(4.0 * q / (math.pi * limit)) if height is None else q / (limit * height)
        ctx.warn(
            "velocity_decides",
            f"The friction alone would give {state(high)[0]:.3g} m/s; the size follows the velocity.",
        )
    u, hydraulic, re, f, rate = state(size)
    if rough / hydraulic > 0.05:
        raise scope_error(CALC_ID, "the wall is rougher than 5 % of the duct.", "Check the roughness.")
    if re < 4000.0:
        ctx.warn("not_turbulent", "The flow is laminar or in between, where the friction is uncertain.")
    out = {
        "velocity": u,
        "friction_result": rate,
        "velocity_pressure": 0.5 * rho * u * u,
        "hydraulic_diameter": 1000.0 * hydraulic,
        "reynolds": re,
        "friction_factor": f,
    }
    if height is None:
        out["diameter"] = 1000.0 * size
    else:
        out["width"] = 1000.0 * size
        if max(size / height, height / size) > 4.0:
            ctx.warn("flat_duct", "The sides differ by more than four times: more sheet, more noise and more friction.")
    if v["length"] is not None:
        out["loss"] = rate * v["length"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air duct size by equal friction",
        version="1.0.0",
        summary="Diameter of a round duct, or width of a rectangular duct of given height, for a flow and a friction loss per metre, with a limit on the velocity, and the friction loss over a length.",
        keywords=(
            "duct sizing",
            "equal friction method",
            "rectangular duct",
            "duct velocity",
            "air duct friction",
            "风管计算",
            "等摩阻法",
            "矩形风管",
            "风管风速",
            "比摩阻",
        ),
        inputs=(
            Param("flow", "Volume flow.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "friction_rate",
                "Wanted friction loss per metre.",
                unit="Pa/m",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Height of a rectangular duct. Leave it out for a round one.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "largest_velocity",
                "Velocity that must not be exceeded.",
                unit="m/s",
                symbol="u_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("roughness", "Roughness of the wall.", unit="mm", symbol="ε", hard_min=0.0),
            Param(
                "length",
                "Length, for the loss.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1.2,
                default_reason="air of 20 °C at sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "viscosity",
                "Dynamic viscosity of the air.",
                unit="mPa*s",
                symbol="μ",
                required=False,
                default=0.0181,
                default_reason="air of 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("diameter", "Diameter of the round duct.", "mm", "D"),
            Output("width", "Width of the rectangular duct.", "mm", "a"),
            Output("velocity", "Mean velocity.", "m/s", "u"),
            Output("friction_result", "Friction loss per metre with this size.", "Pa/m", "R_1"),
            Output("velocity_pressure", "Velocity pressure, for the fittings.", "Pa", "p_d"),
            Output("hydraulic_diameter", "Hydraulic diameter.", "mm", "D_h"),
            Output("reynolds", "Reynolds number.", "1", "Re"),
            Output("friction_factor", "Darcy friction factor.", "1", "f"),
            Output("loss", "Friction loss over the length.", "Pa", "Δp"),
        ),
        formulas=(
            "R = f/D_h·ρ·u²/2",
            "1/√f = −2·lg(ε/(3.7·D_h) + 2.51/(Re·√f)), laminar f = 64/Re",
            "round: D_h = D, rectangular: D_h = 2·a·b/(a + b)",
            "u = Q/A ≤ u_x, Re = ρ·u·D_h/μ",
            "p_d = ρ·u²/2, Δp = R_1·L",
        ),
        assumptions=(
            "Straight duct with fully developed flow.",
            "A rectangular duct behaves like a round one with the same hydraulic diameter at the same velocity.",
        ),
        limitations=(
            "Bends, branches, dampers and joints come on top; use the velocity pressure for them.",
            "Commercial sizes are stepped: enter the next size up and check the friction with mechanical/P-304.",
            "Flexible duct has several times the friction of smooth sheet.",
        ),
        sources=(DUCT,),
        related=(
            "mechanical/P-303",
            "mechanical/P-304",
            "mechanical/Q-6006",
            "mechanical/Q-6001",
        ),
        formula=_formula,
    )
)
