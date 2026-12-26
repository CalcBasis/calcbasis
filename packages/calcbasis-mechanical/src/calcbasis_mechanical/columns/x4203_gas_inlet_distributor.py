"""mechanical/X-4203 — gas inlet pipe with holes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, scope_error

CALC_ID = "mechanical/X-4203"


MANIFOLD = own(
    "Pressure along a closed pipe with holes",
    "The velocity head turns into pressure towards the closed end; each hole follows the orifice equation.",
)


def _formula(v, ctx):
    rho, pipe = v["gas_density"], v["pipe_diameter"]
    speed = 4.0 * v["gas_flow"] / 3600.0 / (math.pi * (pipe / 1000.0) ** 2)
    head = rho * speed**2 / 2.0
    share = v["holes"] * (v["hole_diameter"] / pipe) ** 2
    rise = v["recovery"] * head
    # root of the first loss a and of the last b: a + b = 2·mean, b² − a² = rise
    mean = math.sqrt(rho / 2.0) * speed / share / v["discharge_coefficient"]
    first = mean - rise / (4.0 * mean)
    if first <= 0.0:
        raise scope_error(CALC_ID, "the first holes would suck gas in.", "Take fewer or smaller holes.")
    spread = (mean + rise / (4.0 * mean)) / first - 1.0
    wanted = v["wanted_spread"]
    out = {
        "pipe_velocity": speed,
        "velocity_head": head,
        "hole_velocity": speed / share,
        "hole_loss": first**2,
        "spread": spread,
        "hole_share": share,
    }
    if v["recovery"] > 0.0:
        out["largest_hole_share"] = (
            2.0 / v["discharge_coefficient"] * math.sqrt(wanted / (2.0 + wanted) / v["recovery"])
        )
    if v["bed_loss"] is not None:
        out["bed_ratio"] = head / v["bed_loss"]
    if spread > wanted:
        ctx.warn("uneven", "The last holes give more gas than allowed: reduce the hole area or widen the pipe.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas distributor below a packing: pressure loss and evenness",
        version="1.0.0",
        summary=(
            "Pressure loss of a pipe with holes that spreads gas below a packed bed, how much more gas the last "
            "holes give than the first, and the number of holes for a wanted evenness."
        ),
        keywords=(
            "vapor distributor packed column",
            "gas inlet distributor",
            "sparger pipe hole pressure drop",
            "maldistribution of vapor",
            "perforated pipe evenness",
            "气体分布器 填料塔",
            "进气分布管",
            "开孔管 均匀度",
            "气体进料 分布",
            "分布器 压降",
        ),
        inputs=(
            positive("gas_flow", "Gas flow at the state in the pipe.", "m**3/h", "Q_G"),
            positive("gas_density", "Density of the gas.", "kg/m**3", "ρ"),
            positive("pipe_diameter", "Inside diameter of the pipe.", "mm", "D_p"),
            positive("hole_diameter", "Diameter of a hole.", "mm", "d_h"),
            Param("holes", "Number of holes.", symbol="n_h", whole=True, hard_min=1.0, hard_max=1e6),
            positive(
                "discharge_coefficient",
                "Discharge coefficient of the holes.",
                "1",
                "C_d",
                default=0.62,
                default_reason="sharp-edged holes",
                hard_max=1.0,
            ),
            Param(
                "recovery",
                "Part of the velocity head that comes back as pressure at the closed end.",
                symbol="k",
                default=1.0,
                default_reason="no friction, the least even case",
                hard_min=0.0,
                hard_max=1.0,
            ),
            inner_fraction(
                "wanted_spread",
                "Difference between last and first hole allowed, over the flow of the first.",
                "s_w",
                default=0.1,
                default_reason="a value to start with",
            ),
            positive("bed_loss", "Pressure loss of the packed bed above.", "Pa", "Δp_b", required=False),
        ),
        outputs=(
            Output("pipe_velocity", "Velocity at the inlet of the pipe.", "m/s", "u_p"),
            Output("velocity_head", "Velocity head there.", "Pa", "p_u"),
            Output("hole_velocity", "Mean velocity in the holes.", "m/s", "u_h"),
            Output("hole_loss", "Pressure loss of the first hole.", "Pa", "Δp_h"),
            Output("spread", "Flow of the last hole over that of the first, less 1.", "1", "s"),
            Output("largest_hole_share", "Hole area over pipe area that keeps the wanted spread.", "1", "r_m"),
            Output("hole_share", "Hole area over pipe area.", "1", "r_A"),
            Output("bed_ratio", "Velocity head over the pressure loss of the bed.", "1", "r_b"),
        ),
        formulas=(
            "u_p = 4·Q_G/(π·D_p²), p_u = ρ·u_p²/2",
            "r_A = n_h·d_h²/D_p², u_h = u_p/r_A",
            "Σ q = Q_G: Δp_h from the mean of √Δp_h and √(Δp_h + k·p_u) = √(ρ/2)·u_h/C_d",
            "s = √(1 + k·p_u/Δp_h) − 1",
            "r_m: r_A at which s = s_w",
            "r_b = p_u/Δp_b",
        ),
        assumptions=(
            "Closed pipe with even holes; the gas does not change its density.",
            "The flow of the holes grows evenly from the first to the last.",
        ),
        limitations=(
            (
                "Friction in a long pipe works against the rise of pressure and can make the first holes the stronger "
                "ones."
            ),
            (
                "An open inlet without a distributor is good enough only when its velocity head is small against the "
                "loss of the bed."
            ),
        ),
        sources=(MANIFOLD,),
        related=(
            "mechanical/S-4109",
            "mechanical/X-4010",
            "mechanical/X-4109",
        ),
        formula=_formula,
    )
)
