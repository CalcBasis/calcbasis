"""mechanical/Q-7201 — distance of a compressor from surge."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SIMILARITY

CALC_ID = "mechanical/Q-7201"


def _formula(v, ctx):
    q, head = v["flow"], v["head"]
    surge = v["surge_flow"] * math.sqrt(head / v["surge_head"])
    control = surge * (1.0 + v["control_margin"])
    top = v["surge_head"] * (q / v["surge_flow"]) ** 2
    out = {
        "surge_flow_now": surge,
        "margin": q / surge - 1.0,
        "control_flow": control,
        "recycle_flow": max(0.0, control - q),
        "largest_head": top,
        "head_reserve": top / head - 1.0,
    }
    if v["curve_surge_flow"] is not None:
        out["turndown"] = 1.0 - v["curve_surge_flow"] / q
    if q <= surge * (1.0 + 1e-12):
        ctx.warn("in_surge", "The point lies on or left of the surge line: the compressor surges.")
    elif q < control * (1.0 - 1e-12):
        ctx.warn("recycle", "The point lies between the surge line and the control line: the recycle valve must open.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Distance of a compressor from surge",
        version="1.0.0",
        summary="Flow at which a centrifugal compressor would surge at its present head, from one point of the surge line, with the surge margin, the turndown, the control line and the flow that must be recycled.",
        keywords=(
            "surge margin",
            "surge control line",
            "compressor turndown",
            "anti-surge control",
            "recycle flow",
            "喘振裕度",
            "喘振线",
            "防喘振",
            "控制线",
            "回流量",
        ),
        inputs=(
            Param("flow", "Suction volume flow now.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "head",
                "Polytropic or isentropic head now.",
                unit="kJ/kg",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "surge_flow",
                "Suction flow of a known point on the surge line, at any speed.",
                unit="m**3/h",
                symbol="Q_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "surge_head",
                "Head of that point, of the same kind.",
                unit="kJ/kg",
                symbol="H_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "control_margin",
                "Distance of the control line from the surge line, over the flow at surge.",
                symbol="b",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "curve_surge_flow",
                "Flow at surge on the curve of the present speed, for the turndown.",
                unit="m**3/h",
                symbol="Q_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("surge_flow_now", "Flow at surge with the present head.", "m**3/h", "Q_sg"),
            Output("margin", "Present flow over that at surge, less one.", "1", "m_s"),
            Output("control_flow", "Flow of the control line at the present head.", "m**3/h", "Q_r"),
            Output("recycle_flow", "Flow that the recycle valve must add to reach the control line.", "m**3/h", "ΔQ"),
            Output("largest_head", "Head at surge with the present flow.", "kJ/kg", "H_max"),
            Output("head_reserve", "That head over the present one, less one.", "1", "m_H"),
            Output(
                "turndown", "Reduction of the flow at the present speed until surge, over the present flow.", "1", "t_d"
            ),
        ),
        formulas=(
            "H = H_s·(Q/Q_s)² on the surge line",
            "Q_sg = Q_s·√(H/H_s), m_s = Q/Q_sg − 1",
            "Q_r = (1 + b)·Q_sg, ΔQ = max(0, Q_r − Q)",
            "H_max = H_s·(Q/Q_s)², t_d = 1 − Q_c/Q",
        ),
        assumptions=(
            "The surge line is a parabola through the origin in head over suction flow, as the similarity laws give for one stage.",
            "The head at surge and now are of the same kind and per kilogram of the gas.",
        ),
        limitations=(
            "With several stages or at high Mach number the surge line bends; take a point of it near the present head.",
            "Guide vanes move the surge line; use a point for the same vane angle.",
        ),
        sources=(SIMILARITY,),
        related=(
            "mechanical/Q-7001",
            "mechanical/Q-7008",
            "mechanical/Q-7209",
        ),
        formula=_formula,
    )
)
