"""mechanical/Q-3009 — leakage through a wear ring."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..piping.p303_friction_factor import colebrook
from ._common import GAP_FLOW, bisect, scope_error

CALC_ID = "mechanical/Q-3009"


def _formula(v, ctx):
    rho, mu, diameter = v["density"], v["viscosity"] / 1000.0, v["ring_diameter"] / 1000.0
    drive, length = 1000.0 * v["pressure_difference"], v["length"] / 1000.0

    def leak(gap_mm):
        gap = gap_mm / 1000.0
        if gap > 0.05 * diameter:
            raise scope_error(CALC_ID, "the gap is not narrow against the ring.", "Give the gap on the radius in mm.")
        rough = v["roughness"] / 1000.0 / (2.0 * gap)
        if rough > 0.05:
            raise scope_error(CALC_ID, "the wall is rougher than 5 % of twice the gap.", "Check roughness and gap.")

        def factor(speed):
            re = 2.0 * gap * speed * rho / mu
            return 96.0 / re if re < LAMINAR else colebrook(re, rough)

        def excess(speed):
            return 0.5 * rho * speed**2 * (v["end_loss"] + factor(speed) * length / (2.0 * gap)) - drive

        limit = LAMINAR * mu / (2.0 * gap * rho)
        if excess(limit * (1.0 - 1e-12)) >= 0.0:  # all laminar: a quadratic
            a, b = 0.5 * rho * v["end_loss"], 12.0 * mu * length / gap**2
            speed = 2.0 * drive / (b + math.sqrt(b * b + 4.0 * a * drive))
        else:
            high = 2.0 * limit
            while excess(high) < 0.0:
                high *= 2.0
            speed = bisect(excess, limit, high)
        re = 2.0 * gap * speed * rho / mu
        return v["rings"] * math.pi * diameter * gap * speed * 3600.0, speed, re, factor(speed)

    flow, speed, re, friction = leak(v["clearance"])
    if LAMINAR * (1.0 - 1e-9) <= re < 4000.0:
        ctx.warn("in_between", "The flow in the gap is between laminar and turbulent, where the friction is uncertain.")
    out = {"leakage": flow, "gap_velocity": speed, "reynolds_number": re, "friction_factor": friction}
    if v["pump_flow"] is not None:
        out["volumetric_efficiency"] = v["pump_flow"] / (v["pump_flow"] + flow)
        if out["volumetric_efficiency"] < 0.8:
            ctx.warn("much_leakage", "More than a fifth of the flow through the impeller leaks back.")
    if v["pump_pressure"] is not None:
        out["wasted_power"] = v["pump_pressure"] * flow / 3600.0
    if v["worn_clearance"] is not None:
        out["worn_leakage"] = leak(v["worn_clearance"])[0]
        if v["pump_flow"] is not None:
            out["worn_volumetric_efficiency"] = v["pump_flow"] / (v["pump_flow"] + out["worn_leakage"])
    return out


LAMINAR = 2300.0  # Reynolds number up to which the gap flow is taken as laminar


register(
    Calculation(
        id=CALC_ID,
        name="Leakage through a wear ring",
        version="1.0.0",
        summary="Flow that leaks back through the gap of a wear ring from the pressure across it, gap, length and roughness, the volumetric efficiency and the power that the leak wastes, new and worn.",
        keywords=(
            "wear ring leakage",
            "wearing ring clearance",
            "volumetric efficiency pump",
            "neck ring gap",
            "口环泄漏",
            "密封环间隙",
            "容积效率",
            "口环磨损",
        ),
        inputs=(
            Param(
                "ring_diameter", "Diameter of the gap.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "clearance",
                "Gap on the radius, half of that on the diameter.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the gap in the direction of the flow.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_difference",
                "Pressure across the ring.",
                unit="kPa",
                symbol="Δp",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density", "Density of the liquid.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "viscosity",
                "Dynamic viscosity of the liquid.",
                unit="mPa*s",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roughness",
                "Roughness of the walls of the gap.",
                unit="mm",
                symbol="ε",
                required=False,
                default=0.0,
                default_reason="smooth",
                hard_min=0.0,
            ),
            Param(
                "end_loss",
                "Sum of the loss factors of entry and exit.",
                symbol="ζ",
                required=False,
                default=1.5,
                default_reason="sharp entry 0.5 and exit 1.0",
                hard_min=0.0,
            ),
            Param(
                "rings",
                "Number of such rings that leak to the suction side.",
                symbol="z",
                required=False,
                default=1.0,
                default_reason="one ring",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "pump_flow",
                "Flow that the pump delivers.",
                unit="m**3/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pump_pressure",
                "Pressure that the impeller gives, for the power.",
                unit="kPa",
                symbol="p_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "worn_clearance",
                "Gap on the radius after wear.",
                unit="mm",
                symbol="s_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("leakage", "Leak flow of all rings.", "m**3/h", "Q_L"),
            Output("gap_velocity", "Mean velocity in the gap.", "m/s", "v"),
            Output("reynolds_number", "Reynolds number of the gap, with twice the gap as size.", "1", "Re"),
            Output("friction_factor", "Friction factor of the gap.", "1", "f"),
            Output("volumetric_efficiency", "Delivered flow over the flow through the impeller.", "1", "η_v"),
            Output("wasted_power", "Hydraulic power of the leak flow.", "kW", "P_L"),
            Output("worn_leakage", "Leak flow after wear.", "m**3/h", "Q_Lw"),
            Output(
                "worn_volumetric_efficiency", "The same efficiency after wear, at the same delivered flow.", "1", "η_vw"
            ),
        ),
        formulas=(
            "v = √{2·Δp/[ρ·(ζ + f·L/(2·s))]}",
            "Re = 2·s·v·ρ/μ, laminar: f = 96/Re, turbulent: f from Colebrook with ε/(2·s)",
            "Q_L = z·π·D·s·v",
            "η_v = Q/(Q + Q_L), P_L = p_t·Q_L",
        ),
        assumptions=(
            "The gap is even around the ring and small against its diameter.",
            "The ring turns with the impeller, but the friction is taken for the flow along the gap only, which gives somewhat too much leakage.",
        ),
        limitations=(
            "Rings with grooves or steps leak less and are not covered.",
            "The pressure across the ring is less than that of the pump, because the liquid beside the impeller turns with it.",
        ),
        sources=(GAP_FLOW,),
        related=(
            "mechanical/P-303",
            "mechanical/Q-3002",
            "mechanical/Q-9303",
        ),
        formula=_formula,
    )
)
