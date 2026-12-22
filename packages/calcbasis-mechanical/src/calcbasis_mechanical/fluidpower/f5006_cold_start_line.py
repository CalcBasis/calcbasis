"""mechanical/F-5006 — cold, thick oil in a hydraulic line."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._lines import LAMINAR_LIMIT, LINE_BORE, LINE_FLOW, velocity_of
from ._oil import DENSITY, positive

CALC_ID = "mechanical/F-5006"

HAGEN = Source(
    title="CalcBasis derivation: laminar pipe flow (Hagen-Poiseuille), solved for viscosity, flow and bore",
    license_status="own_derivation",
    note="Balance of pressure and wall friction for a parabolic speed profile.",
)


def _formula(v, ctx):
    rho, nu = v["density"], v["kinematic_viscosity"] * 1e-6
    bore, length = v["bore"] / 1000.0, v["length"]
    flow, allowed = v["flow"] / 6e4, 1e5 * v["available_pressure"]
    per_flow = 128.0 * nu * rho * length / (math.pi * bore**4)  # Pa/(m³/s)
    drop = per_flow * flow
    speed = velocity_of(v["flow"], v["bore"])
    reynolds = speed * bore / nu
    passed = allowed / per_flow
    out = {
        "pressure_drop": drop / 1e5,
        "possible_flow": 6e4 * min(passed, flow),
        "flow_share": min(1.0, passed / flow),
        "reynolds_number": reynolds,
        "smallest_bore": 1000.0 * (128.0 * nu * rho * length * flow / (math.pi * allowed)) ** 0.25,
    }
    if reynolds > LAMINAR_LIMIT:
        ctx.warn(
            "not_laminar",
            f"The Reynolds number is {reynolds:.0f}: the flow is no longer laminar and loses more pressure than shown. Use "
            "mechanical/F-5003.",
        )
    limit = nu * allowed / drop
    if speed * bore / limit <= LAMINAR_LIMIT:
        out["largest_viscosity"] = 1e6 * limit
    if passed < flow:
        ctx.warn("flow_not_reached", "At this viscosity the line does not let the whole flow through.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold start: pressure drop of thick oil and the viscosity a line can stand",
        version="1.0.0",
        summary=(
            "Pressure drop of a hydraulic line with cold oil, the flow it still lets through at the pressure you "
            "have, and the largest viscosity at which the full flow passes, for suction, return and pilot lines."
        ),
        keywords=(
            "cold start hydraulic",
            "maximum viscosity cold start",
            "thick oil pressure drop",
            "suction line cold oil",
            "winter start",
            "冷启动压降",
            "低温启动 液压",
            "油太稠 吸不上",
            "最大允许粘度",
            "冬天液压油",
        ),
        inputs=(
            LINE_FLOW,
            LINE_BORE,
            positive("length", "Length of the line, with the equivalent length of the bends.", "m", "L"),
            DENSITY,
            positive("kinematic_viscosity", "Viscosity of the cold oil, see mechanical/F-1103.", "mm**2/s", "ν"),
            positive(
                "available_pressure",
                "Pressure drop you can spend: relief setting, bypass pressure of a filter, or "
                "0.2 to 0.3 bar in a suction line.",
                "bar",
                "Δp_v",
            ),
        ),
        outputs=(
            Output("pressure_drop", "Pressure drop at the full flow.", "bar", "Δp"),
            Output("possible_flow", "Flow that passes with the pressure you have.", "L/min", "Q_v"),
            Output("flow_share", "That flow over the full flow.", "1", "x_Q"),
            Output("largest_viscosity", "Largest viscosity for the full flow.", "mm**2/s", "ν_max"),
            Output("smallest_bore", "Bore that would pass the full flow at this viscosity.", "mm", "d_min"),
            Output("reynolds_number", "Reynolds number at the full flow.", "1", "Re"),
        ),
        formulas=(
            "Δp = 128·ν·ρ·L·Q/(π·d⁴)",
            "Q_v = min(Q, Q·Δp_v/Δp), x_Q = Q_v/Q",
            "ν_max = ν·Δp_v/Δp, given while the flow stays laminar",
            "d_min = [128·ν·ρ·L·Q/(π·Δp_v)]^(1/4)",
            "Re = 4·Q/(π·d·ν)",
        ),
        assumptions=(
            ("The oil has the same temperature over the whole line."),
            ("The flow is laminar, as it nearly always is with cold oil."),
        ),
        limitations=(
            ("Bends and filters cost extra pressure; a cold filter often opens its bypass first."),
            ("The oil warms at the wall while it flows, so the real drop falls soon after the start."),
        ),
        sources=(HAGEN,),
        related=(
            "mechanical/F-5003",
            "mechanical/F-2007",
            "mechanical/F-1103",
            "mechanical/F-7207",
        ),
        formula=_formula,
    )
)
