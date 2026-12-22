"""mechanical/F-3015 — sinking of a held load by leakage."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BORE, MECHANICS, ROD_FITS, areas, exactly_one
from ._oil import positive

CALC_ID = "mechanical/F-3015"


def _formula(v, ctx):
    given = exactly_one(
        CALC_ID, v, ("leakage", "measured_drift"), "leakage gives the drift, measured_drift the leakage."
    )
    piston, ring, _ = areas(v["bore_diameter"], v["rod_diameter"])
    area = piston if v["load_side"] == "piston_side" else ring
    hours = v["holding_time"] / 60.0
    if given == "leakage":
        speed = 600.0 * v["leakage"] / area  # mL/min over cm² -> mm/h
    else:
        speed = v["measured_drift"] / hours
    out = {
        "drift_speed": speed,
        "drift": speed * hours,
        "leakage_flow": speed * area / 600.0,
        "load_area": area,
    }
    if v["allowed_drift"] is not None:
        out["allowed_leakage"] = v["allowed_drift"] / hours * area / 600.0
        if out["drift"] > v["allowed_drift"]:
            ctx.warn(
                "drift_too_large",
                f"The load sinks {out['drift']:.3g} mm in the holding time, more than the {v['allowed_drift']:.3g} mm "
                "allowed. Use a leak-free seat valve at the cylinder.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cylinder drift: sinking of a held load by leakage",
        version="1.0.0",
        summary=(
            "How fast a load sinks when oil leaks from the side of the cylinder that carries it, or the leakage that a "
            "measured sinking stands for, and the leakage that is allowed for a given drift."
        ),
        keywords=(
            "cylinder drift",
            "load sinking",
            "creep",
            "holding a load",
            "spool leakage drift",
            "internal leakage",
            "drift test",
            "油缸沉降",
            "负载下沉",
            "缸内泄漏",
            "下滑量",
            "保持位置",
            "沉降量",
        ),
        inputs=(
            BORE,
            Param("rod_diameter", "Diameter of the piston rod.", unit="mm", symbol="d", hard_min=0.0),
            Param(
                "load_side",
                "Side whose oil carries the load: piston_side when the load pushes the rod in, rod_side when it pulls.",
                kind="choice",
                choices=("piston_side", "rod_side"),
            ),
            positive("holding_time", "Time for which the load is held.", "min", "t"),
            Param(
                "leakage",
                "Oil lost from that side through the valve and the seals at the load pressure.",
                unit="mL/min",
                symbol="Q_L",
                required=False,
                hard_min=0.0,
            ),
            positive("measured_drift", "Measured sinking in the holding time.", "mm", "s_m", required=False),
            positive("allowed_drift", "Sinking that is allowed in the holding time.", "mm", "s_all", required=False),
        ),
        checks=(ROD_FITS,),
        outputs=(
            Output("drift", "Sinking in the holding time.", "mm", "s"),
            Output("drift_speed", "Speed of the sinking.", "mm/h", "v_s"),
            Output("leakage_flow", "Leakage from the side that carries the load.", "mL/min", "Q_L"),
            Output("allowed_leakage", "Leakage that gives the allowed sinking.", "mL/min", "Q_all"),
            Output("load_area", "Area on which the load rests.", "cm**2", "A", intermediate=True),
        ),
        formulas=(
            "A = π·D²/4 (piston side) or π·(D² − d²)/4 (rod side)",
            "v_s = Q_L/A",
            "s = v_s·t",
            "Q_all = A·s_all/t",
        ),
        assumptions=("The oil temperature stays the same during the test.",),
        limitations=(
            "Oil that cools down by 10 °C shrinks by about 0.7 %, which looks like a drift, see mechanical/F-1201.",
            "Oil that passes the piston seal only lets the load sink if it can leave the other side, or up to the "
            "volume the rod displaces.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/F-1406", "mechanical/F-8101", "mechanical/F-4109", "mechanical/F-1201"),
        formula=_formula,
    )
)
