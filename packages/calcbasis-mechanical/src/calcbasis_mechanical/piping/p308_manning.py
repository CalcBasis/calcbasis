"""mechanical/P-308 — Manning formula for gravity flow in a circular pipe, full or part full."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DIAMETER

CALC_ID = "mechanical/P-308"

MANNING = Source(
    title="Manning formula for uniform open-channel flow, v = (1/n)·R^(2/3)·S^(1/2) in SI units",
    license_status="public_domain",
    note="Nineteenth-century empirical formula (Gauckler 1867, Manning 1889) given in every hydraulics text. The "
    "circular-segment geometry is elementary. The roughness coefficient n is an input; typical values quoted in "
    "the input description are from general knowledge, not from a particular table.",
)

MAX_FLOW_DEPTH = 0.938


def segment(d: float, ratio: float) -> tuple[float, float]:
    """Flow area and wetted perimeter of a circular pipe of bore d filled to depth ratio y/d."""
    theta = 2.0 * math.acos(1.0 - 2.0 * ratio)
    return d**2 / 8.0 * (theta - math.sin(theta)), d * theta / 2.0


def manning_flow(d: float, ratio: float, n: float, slope: float) -> tuple[float, float, float, float]:
    area, perimeter = segment(d, ratio)
    radius = area / perimeter
    velocity = radius ** (2.0 / 3.0) * math.sqrt(slope) / n
    return velocity * area, velocity, area, radius


def _formula(v, ctx):
    d = v["inside_diameter"] * 1.0e-3
    ratio, n, slope = v["depth_ratio"], v["manning_n"], v["slope"]
    flow, velocity, area, radius = manning_flow(d, ratio, n, slope)
    full_flow, full_velocity, _, _ = manning_flow(d, 1.0, n, slope)
    if MAX_FLOW_DEPTH < ratio < 1.0:
        ctx.warn(
            "above_maximum_flow_depth",
            f"At y/d = {ratio:.3f} the formula gives more flow than the full pipe. Above about y/d = 0.94 the "
            "flow is unstable and the pipe can jump to running full; size on the full-pipe flow.",
        )
    if velocity < 0.6:
        ctx.warn(
            "low_velocity",
            f"Velocity {velocity:.2f} m/s is below about 0.6 m/s, the usual self-cleansing minimum for drains "
            "carrying solids.",
        )
    return {
        "volumetric_flow": flow * 3600.0,
        "velocity": velocity,
        "flow_area": area,
        "hydraulic_radius": radius * 1.0e3,
        "full_pipe_flow": full_flow * 3600.0,
        "flow_ratio": flow / full_flow,
        "velocity_ratio": velocity / full_velocity,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Manning formula for gravity flow in a circular pipe",
        version="1.0.0",
        summary=(
            "Flow and velocity in a sloping circular pipe running full or part full under gravity, from the "
            "Manning formula with the exact circular-segment geometry. Also gives the full-pipe flow and the "
            "ratios of part-full to full flow and velocity."
        ),
        keywords=(
            "Manning formula",
            "gravity flow pipe",
            "partially full pipe flow",
            "drain sewer capacity",
            "曼宁公式",
            "重力流",
            "非满管流",
            "排水管流量",
        ),
        inputs=(
            DIAMETER,
            Param(
                "slope",
                "Slope of the pipe (fall per unit length), equal to the energy gradient in uniform flow.",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=0.1,
                range_reason="above about 10 % slope the flow is steep and air-entrained; the formula is not "
                "reliable there.",
            ),
            Param(
                "manning_n",
                "Manning roughness coefficient, in SI form. No default: it depends on material and condition. "
                "Typical: plastic 0.009 to 0.011, concrete 0.012 to 0.015, cast iron 0.012 to 0.015, corrugated "
                "metal 0.022 to 0.026.",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.008,
                soft_max=0.035,
                range_reason="closed conduits in common materials lie between about 0.008 and 0.035.",
            ),
            Param(
                "depth_ratio",
                "Depth of flow over inside diameter, y/d.",
                symbol="y/d",
                default=1.0,
                default_reason="pipe running full",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("volumetric_flow", "Flow at the given depth.", "m**3/h", "Q"),
            Output("velocity", "Mean velocity at the given depth.", "m/s", "v"),
            Output("flow_area", "Cross-section of the flow.", "m**2", "A", intermediate=True),
            Output("hydraulic_radius", "Flow area over wetted perimeter.", "mm", "R", intermediate=True),
            Output("full_pipe_flow", "Flow with the pipe just full at the same slope.", "m**3/h", "Q_full"),
            Output("flow_ratio", "Flow over full-pipe flow.", "1", intermediate=True),
            Output("velocity_ratio", "Velocity over full-pipe velocity.", "1", intermediate=True),
        ),
        formulas=(
            "theta = 2*acos(1 - 2*y/d)",
            "A = d^2/8*(theta - sin(theta)); P = d*theta/2; R = A/P",
            "v = (1/n)*R^(2/3)*S^(1/2)",
            "Q = v*A",
        ),
        assumptions=(
            "Steady uniform flow: the water surface is parallel to the pipe, so the energy slope is the pipe slope.",
            "Fully rough turbulent flow of water; n does not vary with depth.",
            "A full pipe here is one flowing just full under gravity, not under pressure.",
        ),
        limitations=(
            "Not for pressurised flow (use mechanical/P-304) or for backwater, inlet or outlet control.",
            "Not for liquids much more viscous than water, or for laminar flow.",
            "Other channel shapes are not covered.",
        ),
        sources=(MANNING,),
        related=("mechanical/P-304", "mechanical/P-307", "mechanical/P-324"),
        formula=_formula,
    )
)
