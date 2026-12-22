"""mechanical/F-4002 — pressure drop or flow of a hydraulic valve from one point of its catalogue."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import MECHANICS, exactly_one, pressure
from ._oil import AALTO_FLOW, positive

CALC_ID = "mechanical/F-4002"


def _formula(v, ctx):
    given = exactly_one(
        CALC_ID, v, ("flow", "pressure_drop"), "Give the flow to get the pressure drop, or the reverse."
    )
    q1, dp1 = v["rated_flow"], v["rated_pressure_drop"]
    ratio = v["density"] / v["rated_density"]
    if given == "flow":
        q = v["flow"]
        dp = dp1 * ratio * (q / q1) ** 2
    else:
        dp = v["pressure_drop"]
        q = q1 * math.sqrt(dp / (dp1 * ratio))
    relative = q / q1
    if relative > 2.0 or relative < 0.25:
        ctx.warn(
            "far_from_rated_point",
            f"The flow is {relative:.2f} times the rated flow. The square law gets less exact far from the point it "
            "starts from: at small flow the viscosity counts, at large flow the valve may not open or may close by "
            "itself. Read the curve of the valve.",
        )
    return {"flow_rate": q, "valve_pressure_drop": dp, "flow_ratio": relative, "power_loss": q * dp / 600.0}


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic valve pressure drop or flow from its rated point",
        version="1.0.0",
        summary=(
            "Turns one point of a valve catalogue, such as 60 L/min at 5 bar, into the pressure drop at another flow "
            "or the flow at another pressure drop, with the square law Δp ~ ρ·Q² of turbulent flow. Also the power "
            "that the valve turns into heat."
        ),
        keywords=(
            "valve pressure drop",
            "rated flow",
            "nominal flow",
            "directional valve",
            "proportional valve",
            "servo valve",
            "square law",
            "catalogue point",
            "阀压降",
            "额定流量",
            "换向阀",
            "比例阀",
            "伺服阀",
            "样本额定点",
        ),
        inputs=(
            positive("rated_flow", "Flow of the known point.", "L/min", "Q_N"),
            positive(
                "rated_pressure_drop",
                "Pressure drop of the known point over the same flow path: per edge, or for both edges together.",
                "bar",
                "Δp_N",
            ),
            positive("flow", "Flow for which the pressure drop is wanted.", "L/min", "Q", required=False),
            pressure("pressure_drop", "Pressure drop for which the flow is wanted.", "Δp", required=False),
            positive(
                "density",
                "Density of the oil in use.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil, the same as in the catalogue",
            ),
            positive(
                "rated_density",
                "Density of the oil in the catalogue test.",
                "kg/m**3",
                "ρ_N",
                required=False,
                default=870.0,
                default_reason="mineral oil, the same as the oil in use",
            ),
        ),
        outputs=(
            Output("flow_rate", "Flow.", "L/min", "Q"),
            Output("valve_pressure_drop", "Pressure drop.", "bar", "Δp"),
            Output("flow_ratio", "Flow over the rated flow.", "1", "k_Q"),
            Output("power_loss", "Hydraulic power turned into heat.", "kW", "P_v"),
        ),
        formulas=(
            "Δp = Δp_N·(ρ/ρ_N)·(Q/Q_N)²",
            "Q = Q_N·√(Δp/Δp_N·ρ_N/ρ)",
            "k_Q = Q/Q_N",
            "P_v = Q·Δp",
        ),
        assumptions=("Turbulent flow through the same opening of the valve at both points.",),
        limitations=(
            "The working limit of a directional valve, set by the flow forces, is lower than this formula suggests; "
            "take it from the catalogue.",
            "Cold, thick oil gives a higher pressure drop.",
        ),
        sources=(AALTO_FLOW, MECHANICS),
        related=("mechanical/F-1401", "mechanical/F-3004", "mechanical/F-7103"),
        formula=_formula,
    )
)
