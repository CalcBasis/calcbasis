"""mechanical/F-5205 — pressure drop of quick couplings."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MECHANICS
from ._oil import positive

CALC_ID = "mechanical/F-5205"


def _formula(v, ctx):
    flow, count = v["flow"], v["couplings"]
    thick = v["density"] / v["curve_density"]
    one = v["rated_drop"] * (flow / v["rated_flow"]) ** 2 * thick
    total = count * one
    out = {
        "drop_of_one": one,
        "total_drop": total,
        "power_loss": total * flow / 600.0,
        "flow_coefficient": v["rated_flow"] / math.sqrt(v["rated_drop"]),
    }
    allowed = v["allowed_drop"]
    if allowed is not None:
        out["largest_flow"] = flow * math.sqrt(allowed / total)
        out["needed_rated_flow"] = v["rated_flow"] * math.sqrt(total / allowed)
        if total > allowed * (1.0 + 1e-9):
            ctx.warn("coupling_too_small", "The couplings take more pressure than allowed: take the next size.")
    if v["bore"] is not None:
        out["velocity"] = flow / 6.0e4 / (math.pi * v["bore"] ** 2 / 4.0e6)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic quick couplings: pressure and power lost",
        version="1.0.1",
        summary=(
            "Pressure and power lost in one or more hydraulic quick couplings at your flow, from one point of the "
            "maker's curve, with the largest flow for an allowed drop and the size to look for."
        ),
        keywords=(
            "quick coupling loss at your flow",
            "quick disconnect hydraulic flow",
            "flat face coupler pressure loss",
            "coupling rated flow",
            "quick release coupling heat loss",
            "快换接头 压降",
            "快速接头 流量",
            "平面快换接头 损失",
            "快插接头 压力损失",
            "快换接头 选型",
        ),
        inputs=(
            positive("flow", "Flow through the couplings.", "L/min", "Q"),
            positive("rated_flow", "Flow of one point of the maker's curve, or the rated flow.", "L/min", "Q_N"),
            positive("rated_drop", "Drop of one connected coupling at this flow.", "bar", "Δp_N"),
            Param(
                "couplings",
                "Couplings in a row; count the return line too when it carries the same flow.",
                symbol="z",
                required=False,
                default=1,
                default_reason="one coupling",
                whole=True,
                hard_min=1,
            ),
            positive("allowed_drop", "Drop you accept for all of them.", "bar", "Δp_a", required=False),
            positive("bore", "Smallest bore of the coupling.", "mm", "d", required=False),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
            positive(
                "curve_density",
                "Density for which the curve holds.",
                "kg/m**3",
                "ρ_N",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
        ),
        outputs=(
            Output("total_drop", "Drop of all couplings.", "bar", "Δp"),
            Output("drop_of_one", "Drop of one coupling.", "bar", "Δp_1"),
            Output("power_loss", "Power turned into heat.", "kW", "P"),
            Output(
                "flow_coefficient",
                "Flow through one coupling at a drop of 1 bar, with the liquid of the rated point.",
                "L/min",
                "Q_1",
            ),
            Output("largest_flow", "Flow at which the accepted drop is reached.", "L/min", "Q_max"),
            Output(
                "needed_rated_flow",
                "Flow a larger coupling should pass at the drop of the curve point.",
                "L/min",
                "Q_n",
            ),
            Output("velocity", "Velocity in the smallest bore.", "m/s", "v"),
        ),
        formulas=(
            "Δp_1 = Δp_N·(Q/Q_N)²·ρ/ρ_N",
            "Δp = z·Δp_1, P = Δp·Q",
            "Q_1 = Q_N/√Δp_N, in L/min with Δp_N in bar",
            "Q_max = Q·√(Δp_a/Δp), Q_n = Q_N·√(Δp/Δp_a)",
            "v = 4·Q/(π·d²)",
        ),
        assumptions=(("The drop grows with the square of the flow, as in a short passage with sharp turns."),),
        limitations=(
            ("With thick cold oil the drop is higher: use a point of the curve near your viscosity."),
            ("The two directions of a coupling can differ; take the worse curve."),
            ("A coupling left half open or damaged can shut a line: a relief valve must protect it."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/F-4005",
            "mechanical/F-5003",
            "mechanical/F-7101",
        ),
        formula=_formula,
    )
)
