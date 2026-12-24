"""mechanical/R-7004 — Prestress loss from relaxation of the steel (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._prestress import (
    CONTROL,
    SCOPE,
    gb50010,
    interpolate,
)

CALC_ID = "mechanical/R-7004"
# days and share of the final loss, Table K.0.2
TIME = ((2.0, 0.50), (10.0, 0.77), (20.0, 0.88), (30.0, 0.95), (40.0, 1.00))


def _formula(v, ctx):
    control, kind = v["control_stress"], v["tendon"]
    result = {}
    if kind in ("normal", "low"):
        if v["strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: strands and wires need the tensile strength.",
                hint="Enter strength, for example 1860 MPa.",
            )
        ratio = control / v["strength"]
        if ratio > 0.8 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the stress is above 0.8 of the tensile strength.",
                hint="The formulas end at 0.8, and mechanical/R-7001 does not allow more.",
            )
        if ratio <= 0.5:
            share = 0.0
            ctx.warn("no_relaxation", "Up to half of the tensile strength the standard takes no loss from relaxation.")
        elif kind == "normal":
            share = 0.4 * (ratio - 0.5)
        elif ratio <= 0.7:
            share = 0.125 * (ratio - 0.5)
        else:
            share = 0.2 * (ratio - 0.575)
        result["stress_ratio"] = ratio
    else:
        share = 0.08 if kind == "medium_wire" else 0.03
    loss = share * control
    result.update({"loss": loss, "loss_share": 100.0 * share, "stress_left": control - loss})
    days = v["days"]
    if days is not None:
        if days < 2.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the table of the standard starts at 2 days.",
                hint="Enter 2 days or more, or leave days out.",
            )
        factor = interpolate(TIME, days)
        result.update({"time_factor": factor, "loss_so_far": factor * loss, "loss_to_come": (1.0 - factor) * loss})
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Prestress loss from relaxation of the steel (GB/T 50010)",
        version="1.0.0",
        summary="Loss when stretched steel relaxes to GB/T 50010, Table 10.2.1, for normal and low relaxation strands, medium wires and threaded bars, also after some days.",
        keywords=(
            "relaxation",
            "low relaxation strand",
            "prestress loss",
            "time-dependent loss",
            "GB/T 50010",
            "应力松弛损失",
            "低松弛钢绞线",
            "预应力损失",
            "附录K",
        ),
        inputs=(
            Param(
                "tendon",
                "normal: strands and stress-relieved wires with normal relaxation. low: with low relaxation. medium_wire: wires of medium strength. threaded_bar: threaded bars.",
                kind="choice",
                choices=("normal", "low", "medium_wire", "threaded_bar"),
            ),
            CONTROL,
            positive("strength", "Characteristic tensile strength of strands and wires.", "MPa", "f_ptk", False),
            positive("days", "Days since the tendon was stressed, to get the loss up to then.", "day", "t", False),
        ),
        outputs=(
            Output("loss", "Final loss from relaxation.", "MPa", "σ_l4"),
            Output("loss_share", "Loss over the control stress.", "percent", "p_l"),
            Output("stress_left", "Control stress less this loss.", "MPa", "σ_4"),
            Output("stress_ratio", "Control stress over tensile strength.", "1", "r"),
            Output("time_factor", "Share of the loss after these days.", "1", "β_t"),
            Output("loss_so_far", "Loss up to then.", "MPa", "σ_4t"),
            Output("loss_to_come", "Loss that still comes.", "MPa", "σ_4r"),
        ),
        formulas=(
            "r = σ_con/f_ptk",
            "Normal relaxation: σ_l4 = 0.4·(r − 0.5)·σ_con",
            "Low relaxation: σ_l4 = 0.125·(r − 0.5)·σ_con for r ≤ 0.7, 0.2·(r − 0.575)·σ_con for 0.7 < r ≤ 0.8",
            "r ≤ 0.5: σ_l4 = 0",
            "Medium wires: σ_l4 = 0.08·σ_con. Threaded bars: σ_l4 = 0.03·σ_con",
            "p_l = σ_l4/σ_con, σ_4 = σ_con − σ_l4",
            "β_t = 0.50, 0.77, 0.88, 0.95, 1.00 after 2, 10, 20, 30, 40 days",
            "σ_4t = β_t·σ_l4, σ_4r = (1 − β_t)·σ_l4",
        ),
        assumptions=("Between the days of the table the share grows in a straight line.",),
        limitations=(
            SCOPE,
            "The formula uses the stress at the jack, also where friction has lowered it. This is on the safe side.",
            "The steel is near 20 °C. Heat makes relaxation much larger.",
        ),
        sources=(
            gb50010("10.2.1", "Table 10.2.1, relaxation."),
            gb50010("K.0.2", "Share of the loss over time."),
        ),
        related=(
            "mechanical/R-7005",
            "mechanical/R-7007",
            "mechanical/R-7001",
        ),
        formula=_formula,
    )
)
