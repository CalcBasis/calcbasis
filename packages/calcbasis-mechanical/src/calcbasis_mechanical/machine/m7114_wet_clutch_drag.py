"""mechanical/M-7114 — drag torque of an open wet clutch."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import optional

CALC_ID = "mechanical/M-7114"
FILM = Source(
    title="Oil film between two parallel discs (laminar flow)",
    license_status="own_derivation",
    note="The speed changes evenly across the gap, which gives the shear torque π·η·Δω·(r_o⁴ − r_i⁴)/(2·h). The spin throws the oil outwards. Solving the "
    "radial balance across the gap without a pressure difference gives the flow π·h³·ρ·Ω²·(r_o² − r_i²)/[12·η·ln(r_o/r_i)] with "
    "Ω² = ω_1² + ω_1·Δω + 0.3·Δω². When less oil comes in, the gap is no longer full.",
)


def _formula(v, ctx):
    outer, inner = v["outer_diameter"] / 2e3, v["inner_diameter"] / 2e3  # m
    if inner >= outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the inner diameter is not smaller than the outer diameter.",
            hint="Give the outer and inner diameter of the friction faces.",
        )
    gaps = whole(CALC_ID, v["gaps"], "the number of gaps", 1)
    first, second = v["speed_1"] * math.pi / 30.0, v["speed_2"] * math.pi / 30.0
    slip = second - first
    if slip == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: both sets of discs turn at the same speed, so there is no drag.",
            hint="Give the speeds of the outer and of the inner discs, with a minus for opposite directions.",
        )
    h, eta, rho = v["clearance"] / 1e3, v["dynamic_viscosity"] / 1e3, v["density"]
    full = gaps * math.pi * eta * abs(slip) * (outer**4 - inner**4) / (2.0 * h)
    spin = first**2 + first * slip + 0.3 * slip**2  # never negative: its smallest value is 0.05·Δω²
    flow = math.pi * h**3 * rho * spin * (outer**2 - inner**2) / (12.0 * eta * math.log(outer / inner))
    speed = abs(slip) * outer
    # the gap is a thin channel; above about 1000 the flow turns turbulent
    reynolds = rho * speed * h / eta
    out = {
        "full_film_torque": full,
        "full_film_loss": full * abs(slip),
        "flow_to_fill": gaps * flow * 6e4,
        "reynolds_number": reynolds,
        "sliding_speed": speed,
        "shear_rate": speed / h,
    }
    share = 1.0
    if v["oil_flow"] is not None:
        supply = v["oil_flow"] / 6e4 / gaps
        share = min(1.0, supply / flow)
        peak = math.sqrt(supply / flow)
        out["peak_slip_speed"] = abs(slip) * peak * 30.0 / math.pi
        out["peak_torque"] = full * peak
    out["filled_share"] = 100.0 * share
    out["drag_torque"] = full * share
    out["drag_loss"] = full * share * abs(slip)
    if v["oil_flow"] is not None:
        out["oil_heating"] = out["drag_loss"] / (rho * v["heat_capacity"] * v["oil_flow"] / 6e4)
    if reynolds > 1000.0:
        ctx.warn("not_laminar", "The flow in the gap is probably turbulent, so the drag is larger than calculated.")
    if share < 1.0 - 1e-9:
        ctx.warn("film_breaks", "The oil supply does not fill the gaps. The drag is estimated with the filled share.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Drag torque of an open wet clutch",
        version="1.0.0",
        summary="Drag torque and power loss of an open multi-disc clutch in oil, the oil flow that keeps the gaps full, and the speed at which the drag is "
        "largest.",
        keywords=(
            "wet clutch drag",
            "drag torque open clutch",
            "multi-disc clutch drag loss",
            "oil shear loss clutch",
            "viscous drag discs",
            "idle torque wet clutch",
            "湿式离合器带排",
            "带排转矩",
            "拖曳转矩",
            "离合器空转损失",
            "油膜剪切损失",
        ),
        inputs=(
            positive("outer_diameter", "Outer diameter of the friction faces.", "mm", "d_o"),
            positive("inner_diameter", "Inner diameter of the friction faces.", "mm", "d_i"),
            Param("gaps", "Number of gaps between the discs.", unit="1", symbol="z", hard_min=1.0),
            positive("clearance", "Width of one gap in the open clutch.", "mm", "h"),
            positive("dynamic_viscosity", "Dynamic viscosity of the oil at its temperature.", "mPa*s", "η"),
            positive(
                "density", "Density of the oil.", "kg/m**3", "ρ", default=850.0, default_reason="mineral oil, warm"
            ),
            Param(
                "speed_1",
                "Speed of the outer discs.",
                unit="rpm",
                symbol="n_1",
                default=0.0,
                default_reason="outer discs stand still",
            ),
            Param("speed_2", "Speed of the inner discs; minus for the opposite direction.", unit="rpm", symbol="n_2"),
            optional("oil_flow", "Cooling oil flow through all gaps together.", "L/min", "Q"),
            positive(
                "heat_capacity",
                "Specific heat capacity of the oil.",
                "J/(kg*K)",
                "c",
                default=2000.0,
                default_reason="mineral oil",
            ),
        ),
        outputs=(
            Output("drag_torque", "Drag torque.", "N*m", "T"),
            Output("drag_loss", "Power lost in the oil.", "W", "P"),
            Output("filled_share", "Share of the gaps that is filled with oil.", "percent", "φ"),
            Output("full_film_torque", "Drag torque with full gaps.", "N*m", "T_f"),
            Output("full_film_loss", "Power lost with full gaps.", "W", "P_f"),
            Output("flow_to_fill", "Oil flow that keeps all gaps full.", "L/min", "Q_f"),
            Output("peak_slip_speed", "Slip speed at which the drag is largest for this oil flow.", "rpm", "Δ n"),
            Output("peak_torque", "Drag torque at this speed.", "N*m", "T_p"),
            Output("oil_heating", "Temperature rise of the oil.", "delta_degC", "Δ t"),
            Output("sliding_speed", "Sliding speed at the outer edge.", "m/s", "v"),
            Output("shear_rate", "Shear rate at the outer edge.", "1/s", "γ"),
            Output("reynolds_number", "Reynolds number of the gap at the outer edge.", "1", "Re"),
        ),
        formulas=(
            "ω_1 = 2·π·n_1, Δω = 2·π·(n_2 − n_1), r = d/2",
            "T_f = z·π·η·|Δω|·(r_o⁴ − r_i⁴)/(2·h)",
            "Q_f = z·π·h³·ρ·(ω_1² + ω_1·Δω + 0.3·Δω²)·(r_o² − r_i²)/[12·η·ln(r_o/r_i)]",
            "φ = min(1, Q/Q_f), T = φ·T_f, P = T·|Δω|, P_f = T_f·|Δω|",
            "Δn = |n_2 − n_1|·√(Q/Q_f), T_p = T_f·√(Q/Q_f), Δt = P/(ρ·c·Q)",
            "v = |Δω|·r_o, γ = v/h, Re = ρ·v·h/η",
        ),
        assumptions=(
            "Smooth, flat discs with equal gaps and laminar flow; oil comes in at the inner edge without pressure.",
            "Where the gap is not full the drag falls with the filled share.",
        ),
        limitations=(
            "Above the peak real clutches differ: grooves, waviness and tumbling discs change the drag strongly. Treat T there as an order of magnitude.",
            "Oil that splashes in from outside keeps the gaps full longer.",
            "All discs are taken to float with equal gaps.",
        ),
        sources=(FILM,),
        related=("mechanical/M-7102", "mechanical/M-7104", "mechanical/M-1421"),
        formula=_formula,
    )
)
