"""mechanical/F-4111 — setting of a hose burst valve."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, Source, register

from ._common import MECHANICS
from ._oil import positive

BUCHER_RS = Source(
    title="Pipe rupture valves RSP/RSW, data sheet 300-P-9050071",
    publisher="Bucher Hydraulics",
    license_status="method_cited",
    url="https://www.bucherhydraulics.com/datacat/files/Katalog/Ventile/Rohrbruchsicherungen/RS/RSP-RSW_300-P-9050071-en.pdf",
    note="Read for the setting (the closing flow at least 40 % above the largest working flow), the ranges of the sizes and "
    "the warning that the fast closing slows the load down hard.",
)

CALC_ID = "mechanical/F-4111"


def _formula(v, ctx):
    closing = v["working_flow"] * (1.0 + v["margin"])
    if v["set_flow"] is not None:
        if v["set_flow"] < closing * (1.0 - 1e-9):
            ctx.warn(
                "closes_in_service", "The valve is set below the working flow with its margin and may close in service."
            )
        closing = v["set_flow"]
    out = {"closing_flow": closing}
    if v["load_pressure"] is not None:
        burst = v["rated_flow"] * math.sqrt(v["load_pressure"] / v["rated_pressure_drop"])
        out["burst_flow"] = burst
        out["burst_over_closing"] = burst / closing
        out["least_load_pressure"] = v["rated_pressure_drop"] * (closing / v["rated_flow"]) ** 2
        if burst <= closing * (1.0 + 1e-9):
            ctx.warn(
                "does_not_close",
                "With this load pressure a burst hose lets too little oil out to close the valve: the "
                "load comes down at the burst flow. Take a wider line, a lower setting, or a load holding valve.",
            )
    if v["bore_diameter"] is not None:
        area = math.pi * v["bore_diameter"] ** 2 / 400.0
        out["working_speed"] = v["working_flow"] / (6.0 * area)
        out["speed_at_closing"] = closing / (6.0 * area)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hose burst valve: closing flow and check with the load",
        version="1.0.0",
        summary=(
            "Closing flow a hose burst (pipe rupture) valve is set to above the working flow, and whether the "
            "load presses out enough oil through valve and broken line to close it, with the lowest load pressure "
            "that still does and the speed the load reaches before."
        ),
        keywords=(
            "hose burst valve setting",
            "pipe rupture valve",
            "velocity fuse hydraulic",
            "burst hose load drops",
            "closing flow line rupture valve",
            "管路防爆阀",
            "防爆阀 关闭流量",
            "软管爆裂 防坠",
            "限速切断阀",
            "破管保护",
        ),
        inputs=(
            positive(
                "working_flow",
                "Largest flow through the valve in service, mostly while the load goes down.",
                "L/min",
                "Q_w",
            ),
            Param(
                "margin",
                "Distance of the closing flow above the working flow, as a share.",
                symbol="x",
                required=False,
                default=0.4,
                default_reason="at least 40 %, Bucher Hydraulics",
                hard_min=0.0,
                hard_max=10.0,
            ),
            positive("set_flow", "Closing flow the valve is really set to.", "L/min", "Q_s", required=False),
            positive(
                "load_pressure",
                "Pressure of the load in the cylinder, for the lightest load that must be held.",
                "bar",
                "p_L",
                required=False,
            ),
            positive("rated_flow", "Flow at which the pressure drop below was found.", "L/min", "Q_N", required=False),
            positive(
                "rated_pressure_drop",
                "Pressure drop of the open valve and the line up to the break at that flow.",
                "bar",
                "Δp_N",
                required=False,
            ),
            positive(
                "bore_diameter",
                "Bore of the cylinder that carries the load on its piston side.",
                "mm",
                "D",
                required=False,
            ),
        ),
        checks=(
            Check(
                "pressure_drop_known",
                "hard",
                "The check with the load needs rated_flow and rated_pressure_drop.",
                lambda v: (
                    v["load_pressure"] is None or (v["rated_flow"] is not None and v["rated_pressure_drop"] is not None)
                ),
                hint="Give the pressure drop of the open valve at one flow, from its data sheet.",
            ),
        ),
        outputs=(
            Output("closing_flow", "Flow at which the valve closes.", "L/min", "Q_c"),
            Output("burst_flow", "Flow the load presses out through a broken line.", "L/min", "Q_b"),
            Output("burst_over_closing", "Burst flow over the closing flow; it must be above 1.", "1", "k"),
            Output("least_load_pressure", "Lowest load pressure that closes the valve.", "bar", "p_min"),
            Output("working_speed", "Speed of the load in service.", "m/s", "v_w"),
            Output("speed_at_closing", "Speed of the load when the valve closes.", "m/s", "v_c"),
        ),
        formulas=(
            "Q_c = (1 + x)·Q_w, or Q_s where given",
            "Q_b = Q_N·√(p_L/Δp_N)",
            "k = Q_b/Q_c",
            "p_min = Δp_N·(Q_c/Q_N)²",
            "v_w = 4·Q_w/(π·D²), v_c = 4·Q_c/(π·D²)",
        ),
        assumptions=(
            ("The pressure drop grows with the square of the flow, and the line is open to the air behind the break."),
        ),
        limitations=(
            ("A small leak or a torn seal never reaches the closing flow: the valve helps only against a full break."),
            (
                "The valve closes at once and the load stops with a jerk; the pressure peak is in "
                "mechanical/F-8106. Not for lifting people."
            ),
            ("The valve belongs straight on the port of the cylinder. Everything between them is not protected."),
        ),
        sources=(
            MECHANICS,
            BUCHER_RS,
        ),
        related=(
            "mechanical/F-4108",
            "mechanical/F-5112",
            "mechanical/F-4005",
        ),
        formula=_formula,
    )
)
