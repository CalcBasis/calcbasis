"""mechanical/F-9405 — size of filter, regulator and lubricator."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._air import gauge
from ._oil import ATMOSPHERE, positive

FRL_SCALING = Source(
    title="CalcBasis derivation: pressure drop of a flow resistance for air at another flow and pressure",
    license_status="own_derivation",
    note="A small drop grows with density and the square of the velocity. Density goes with the absolute pressure and the "
    "velocity against it, so the drop goes with the square of the free air flow over the absolute pressure.",
)

CALC_ID = "mechanical/F-9405"


def _formula(v, ctx):
    patm, flow = v["atmospheric_pressure"], v["flow"]
    level = v["inlet_pressure"] + patm
    drops = []
    for i, row in enumerate(v["units"], start=1):
        rated = row["rated_pressure"] + patm
        drop = row["rated_drop"] * (flow / row["rated_flow"]) ** 2 * rated / level
        if drop >= 0.2 * level:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: unit {i} would take {drop:.3g} bar, more than a fifth of the pressure in front of it. No result "
                "is returned.",
                hint="The unit is far too small for this flow.",
            )
        drops.append(drop)
        level -= drop
    total = sum(drops)
    out = {
        "total_drop": total,
        "outlet_pressure": level - patm,
        "worst_unit": float(1 + max(range(len(drops)), key=drops.__getitem__)),
        "worst_drop": max(drops),
    }
    allowed = v["allowed_drop"]
    if allowed is not None:
        # drops are small, so that they grow with the square of the flow
        out["use_of_drop"] = total / allowed
        out["largest_flow"] = flow * math.sqrt(allowed / total)
        if total > allowed * (1.0 + 1e-9):
            ctx.warn("units_too_small", "The units take more pressure than allowed; begin with the worst one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compressed air filter, regulator and lubricator: loss at your flow and pressure",
        version="1.0.0",
        summary=(
            "Pressure lost in a row of compressed air filters, open regulators and lubricators at your flow and "
            "pressure, from one point of each maker's curve, with the worst unit and the largest flow for an "
            "allowed drop."
        ),
        keywords=(
            "FRL sizing",
            "air filter regulator lubricator selection",
            "compressed air filter curve at another pressure",
            "air preparation unit flow",
            "service unit size",
            "气源处理三联件 选型",
            "过滤减压阀 压降",
            "油雾器 流量 压降",
            "空气过滤器 压降 换压力",
            "三联件 流量",
        ),
        inputs=(
            positive("flow", "Largest air flow, as free air.", "L/min", "Q"),
            gauge("inlet_pressure", "Pressure in front of the units.", "p_1"),
            Param(
                "units",
                "One row for each unit in the order of the flow: a point of its curve.",
                kind="table",
                fields=(
                    positive("rated_flow", "Flow of the point, as free air.", "L/min", "Q_i"),
                    Param(
                        "rated_pressure", "Inlet pressure of the curve, gauge.", unit="bar", symbol="p_i", hard_min=0.0
                    ),
                    positive("rated_drop", "Pressure drop of the point.", "bar", "Δp_i"),
                ),
                min_rows=1,
                max_rows=20,
            ),
            positive("allowed_drop", "Drop you accept for all units.", "bar", "Δp_a", required=False),
            ATMOSPHERE,
        ),
        outputs=(
            Output("total_drop", "Drop of all units.", "bar", "Δp"),
            Output("outlet_pressure", "Gauge pressure behind the last unit.", "bar", "p_2"),
            Output("worst_unit", "Row with the largest drop.", "1", "i_w"),
            Output("worst_drop", "Drop of this unit.", "bar", "Δp_w"),
            Output("use_of_drop", "Total drop over the accepted one.", "1", "x"),
            Output("largest_flow", "Flow at which the accepted drop is reached.", "L/min", "Q_max"),
        ),
        formulas=(
            "δ_i = Δp_i·(Q/Q_i)²·(p_i + p_atm)/p_ein,i",
            "p_ein,1 = p_1 + p_atm, p_ein,i+1 = p_ein,i − δ_i",
            "Δp = Σδ_i, p_2 = p_1 − Δp",
            "x = Δp/Δp_a, Q_max ≈ Q·√(Δp_a/Δp)",
        ),
        assumptions=(("Each unit is a plain resistance; its drop is small against the absolute pressure."),),
        limitations=(
            (
                "A regulator that is throttling holds its outlet by itself: here it counts only when it is fully "
                "open. Its fall with the flow is in mechanical/F-9407."
            ),
            ("A dirty filter element takes several times the drop of a clean one: leave room for it."),
        ),
        sources=(FRL_SCALING,),
        related=(
            "mechanical/F-9407",
            "mechanical/F-9403",
            "mechanical/F-9206",
        ),
        formula=_formula,
    )
)
