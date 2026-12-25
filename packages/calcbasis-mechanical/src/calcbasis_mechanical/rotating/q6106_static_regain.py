"""mechanical/Q-6106 — duct size by static regain."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..piping.p303_friction_factor import colebrook
from ._common import DUCT, REGAIN, bisect, scope_error

CALC_ID = "mechanical/Q-6106"


def _formula(v, ctx):
    q, first, rho = v["flow"] / 3600.0, v["upstream_velocity"], v["density"]
    rough = v["roughness"] / 1000.0
    height = None if v["height"] is None else v["height"] / 1000.0

    def state(speed: float) -> tuple[float, float, float, float]:
        """Size and hydraulic diameter in m, friction factor and Reynolds number."""
        area = q / speed
        size = math.sqrt(4.0 * area / math.pi) if height is None else area / height
        hydraulic = size if height is None else 2.0 * size * height / (size + height)
        re = 1000.0 * rho * speed * hydraulic / v["viscosity"]
        return size, hydraulic, 64.0 / re if re < 2300.0 else colebrook(re, min(rough / hydraulic, 0.05)), re

    def excess(speed: float) -> float:
        """Loss less regain in units of the velocity pressure."""
        _, hydraulic, f, _ = state(speed)
        loss = (f * v["length"] / hydraulic + v["loss_factor"]) * speed * speed
        return loss - v["regain_factor"] * (first * first - speed * speed)

    speed = bisect(excess, 1e-6 * first, first)
    size, hydraulic, f, re = state(speed)
    if rough / hydraulic > 0.05:
        raise scope_error(CALC_ID, "the wall is rougher than 5 % of the duct.", "Check the roughness.")
    if re < 4000.0:
        ctx.warn("not_turbulent", "The flow is laminar or in between, where the friction is uncertain.")
    if speed < 0.3 * first:
        ctx.warn(
            "large_duct", "The velocity falls below a third: the duct gets very wide. A longer run needs a fan reserve."
        )
    dynamic = 0.5 * rho * speed * speed
    out = {
        "velocity": speed,
        "static_regain": v["regain_factor"] * 0.5 * rho * (first * first - speed * speed),
        "velocity_pressure": dynamic,
        "friction_factor": f,
    }
    out["diameter" if height is None else "width"] = 1000.0 * size
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Duct size by static regain",
        version="1.0.0",
        summary="Size of the duct behind a branch so that the static pressure won back by the slower air covers the loss up to the next branch, round or with a given height.",
        keywords=(
            "static regain method",
            "duct sizing static regain",
            "equal static pressure at outlets",
            "high velocity duct",
            "静压复得法",
            "静压复得",
            "风管设计",
            "均匀送风",
        ),
        inputs=(
            Param(
                "upstream_velocity",
                "Velocity before the branch.",
                unit="m/s",
                symbol="v_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("flow", "Flow behind the branch.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param("length", "Length to the next branch.", unit="m", symbol="L", hard_min=0.0),
            Param(
                "loss_factor",
                "Sum of the loss factors in that section, on its own velocity.",
                symbol="ζ",
                required=False,
                default=0.0,
                default_reason="straight duct",
                hard_min=0.0,
            ),
            Param(
                "regain_factor",
                "Share of the velocity pressure given up that returns as static pressure.",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "height",
                "Height of a rectangular duct; leave it out for a round one.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("roughness", "Roughness of the duct wall.", unit="mm", symbol="ε", hard_min=0.0),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1.2,
                default_reason="air at 20 °C near sea level",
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
                default_reason="air at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("diameter", "Diameter of a round duct.", "mm", "D"),
            Output("width", "Width of a rectangular duct.", "mm", "a"),
            Output("velocity", "Velocity behind the branch.", "m/s", "v_2"),
            Output("static_regain", "Static pressure won back, equal to the loss of the section.", "Pa", "Δp_r"),
            Output("velocity_pressure", "Velocity pressure behind the branch.", "Pa", "p_d"),
            Output("friction_factor", "Darcy friction factor.", "1", "f"),
        ),
        formulas=(
            "R·ρ/2·(v_1² − v_2²) = (f·L/D_h + ζ)·ρ/2·v_2²",
            "Q = v_2·π·D²/4 or v_2·a·b",
            "D_h = D or 2·a·b/(a + b)",
        ),
        assumptions=(
            "The density stays the same.",
            "The loss of the main at the branch is in the regain factor.",
        ),
        limitations=(
            "One section at a time: use the velocity found here as the upstream velocity of the next one.",
            "The regain factor depends on the shape of the branch and must come from data for it.",
        ),
        sources=(
            REGAIN,
            DUCT,
        ),
        related=(
            "mechanical/Q-6105",
            "mechanical/Q-6104",
            "mechanical/P-303",
        ),
        formula=_formula,
    )
)
