"""mechanical/Q-2008 — pressure drop and authority of a control valve behind a pump."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CURVE, VALVE, G, scope_error

CALC_ID = "mechanical/Q-2008"


def _formula(v, ctx):
    if v["shutoff_head"] <= v["full_head"]:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the head of the pump must fall with the flow.", hint="H_0 must exceed H_1."
        )
    if v["reduced_flow"] >= v["full_flow"]:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the smallest flow must be below the largest.", hint="Swap the two flows."
        )

    def drop(flow: float) -> float:
        square = (flow / v["full_flow"]) ** 2
        pump = v["shutoff_head"] - (v["shutoff_head"] - v["full_head"]) * square
        return v["density"] * G * (pump - v["static_head"] - v["friction_loss"] * square) / 1000.0

    def coefficient(flow: float, pressure: float) -> float:
        return flow * math.sqrt(100.0 / pressure * v["density"] / 1000.0)

    full, part = drop(v["full_flow"]), drop(v["reduced_flow"])
    if full <= 0.0:
        raise scope_error(CALC_ID, "nothing is left for the valve at the largest flow.", "Choose a larger pump head.")
    kv1, kv2 = coefficient(v["full_flow"], full), coefficient(v["reduced_flow"], part)
    out = {
        "valve_drop": full,
        "valve_drop_reduced": part,
        "authority": full / part,
        "flow_coefficient": kv1,
        "flow_coefficient_reduced": kv2,
        "share_of_friction": full / (full + v["density"] * G * v["friction_loss"] / 1000.0),
    }
    if (v["rangeability"] is None) != (v["valve_coefficient"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the openings need both rangeability and valve_coefficient.",
            hint="Both are in the data sheet of the valve.",
        )
    if v["rangeability"] is not None:
        kvs, span = v["valve_coefficient"], math.log(v["rangeability"])
        out["opening"] = 1.0 + math.log(kv1 / kvs) / span
        out["opening_reduced"] = 1.0 + math.log(kv2 / kvs) / span
        if kv1 > kvs * (1.0 + 1e-9):
            ctx.warn("valve_too_small", "The valve is too small for the largest flow even when fully open.")
        if kv2 < kvs / v["rangeability"] * (1.0 - 1e-9):
            ctx.warn("below_range", "The smallest flow lies below the range in which the valve can control.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure drop and authority of a control valve behind a pump",
        version="1.0.0",
        summary="Pressure left for the control valve between a pump and its system at full and at reduced flow, the authority of the valve, the flow coefficient it needs at both, and its opening with an equal percentage trim.",
        keywords=(
            "valve authority",
            "control valve pressure drop",
            "pump and control valve",
            "equal percentage valve opening",
            "阀权度",
            "调节阀压差",
            "调节阀压降",
            "等百分比",
            "阀门开度",
        ),
        inputs=(
            Param("full_flow", "Largest flow.", unit="m**3/h", symbol="Q_1", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "reduced_flow",
                "Smallest flow to control.",
                unit="m**3/h",
                symbol="Q_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shutoff_head",
                "Head of the pump at zero flow.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "full_head",
                "Head of the pump at the largest flow.",
                unit="m",
                symbol="H_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "static_head",
                "Static head of the system with the pressure difference of its ends.",
                unit="m",
                symbol="H_s",
                hard_min=0.0,
            ),
            Param(
                "friction_loss",
                "Loss of pipes and apparatus at the largest flow, without the valve.",
                unit="m",
                symbol="H_f",
                hard_min=0.0,
            ),
            Param(
                "density", "Density of the liquid.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "rangeability",
                "Largest over smallest controllable flow coefficient of the valve, to find the openings.",
                symbol="R",
                required=False,
                hard_min=1.0,
                hard_min_exclusive=True,
            ),
            Param(
                "valve_coefficient",
                "Kv of the chosen valve when fully open, to find the openings.",
                unit="m**3/h",
                symbol="K_vs",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("valve_drop", "Pressure drop left for the valve at the largest flow.", "kPa", "Δp_1"),
            Output("valve_drop_reduced", "Pressure drop of the valve at the smallest flow.", "kPa", "Δp_2"),
            Output("authority", "Drop of the valve at the largest flow over that at the smallest.", "1", "N_v"),
            Output("flow_coefficient", "Kv needed at the largest flow.", "m**3/h", "K_v1"),
            Output("flow_coefficient_reduced", "Kv needed at the smallest flow.", "m**3/h", "K_v2"),
            Output("share_of_friction", "Drop of the valve over all losses that change with the flow.", "1", "s_v"),
            Output("opening", "Opening at the largest flow, equal percentage trim.", "1", "h_1"),
            Output("opening_reduced", "Opening at the smallest flow, equal percentage trim.", "1", "h_2"),
        ),
        formulas=(
            "H_p(Q) = H_0 − (H_0 − H_1)·(Q/Q_1)²",
            "Δp = ρ·g·[H_p(Q) − H_s − H_f·(Q/Q_1)²]",
            "N_v = Δp_1/Δp_2, s_v = Δp_1/(Δp_1 + ρ·g·H_f)",
            "K_v = Q·√[(100 kPa/Δp)·ρ/1000]",
            "h = 1 + ln(K_v/K_vs)/ln R",
        ),
        assumptions=(
            "The flow through the valve is turbulent and does not cavitate.",
            "The smallest flow gives the largest drop of the valve, so the authority uses it in place of the shut valve.",
        ),
        limitations=(
            "Check cavitation and noise of the valve on their own; the drop at the smallest flow is the hard case.",
            "The flow coefficient holds for thin liquids.",
        ),
        sources=(
            CURVE,
            VALVE,
        ),
        related=(
            "mechanical/P-315",
            "mechanical/P-341",
            "mechanical/Q-1105",
        ),
        formula=_formula,
    )
)
