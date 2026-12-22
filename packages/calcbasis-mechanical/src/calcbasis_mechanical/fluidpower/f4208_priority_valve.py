"""mechanical/F-4208 — flow split of a priority valve."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import MECHANICS
from ._oil import positive

BUCHER_PRIORITY = Source(
    title="Priority valve, data sheet 301-P-900002",
    publisher="Bucher Hydraulics",
    license_status="method_cited",
    url="https://www.bucherhydraulics.com/datacat/files/Katalog/Ventile/SonstigeVentile/Prioritätsventil/"
    "MP%20Priority%20valve_301-P-900002-en.pdf",
    note="Read for the function: the priority side gets its flow first, the rest goes on, and when the pump gives too little "
    "the other side is cut off; and for the control pressure difference of about 12 to 15 bar.",
)

CALC_ID = "mechanical/F-4208"


def _formula(v, ctx):
    pump, wanted = v["pump_flow"], v["priority_flow"]
    served = min(pump, wanted)
    rest = pump - served
    first, second = v["priority_pressure"], v["other_pressure"]
    if rest > 0.0:
        level = max(first + v["control_difference"], second)
    else:
        # the spool is fully open to the priority side and no longer throttles
        level = first + v["control_difference"] * (served / wanted) ** 2
    out = {
        "priority_flow_served": served,
        "other_flow": rest,
        "pump_pressure": level,
        "pump_power": level * pump / 600.0,
        "useful_power": (first * served + second * rest) / 600.0,
        "priority_loss": (level - first) * served / 600.0,
        "other_loss": (level - second) * rest / 600.0 if rest > 0.0 else 0.0,
    }
    out["efficiency"] = out["useful_power"] / out["pump_power"]
    if v["pump_displacement"] is not None:
        out["least_speed"] = 1000.0 * wanted / (v["pump_displacement"] * v["volumetric_efficiency"])
    if pump < wanted * (1.0 - 1e-9):
        ctx.warn("priority_short", "The pump gives less than the priority side asks for; the other side gets nothing.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Priority valve: flow split between steering and the other functions",
        version="1.0.0",
        summary=(
            "Flow the priority side (steering, brakes) and the other functions get from one pump, the pressure "
            "the pump must reach, the losses in the valve and the pump speed at which the priority side is served "
            "in full."
        ),
        keywords=(
            "priority valve flow split",
            "priority flow divider steering",
            "load sensing priority valve",
            "excess flow priority valve",
            "steering priority pump flow",
            "优先阀 流量分配",
            "转向优先阀",
            "单稳分流阀",
            "优先阀 剩余流量",
            "负荷传感 优先阀",
        ),
        inputs=(
            positive("pump_flow", "Flow of the pump.", "L/min", "Q_p"),
            positive("priority_flow", "Flow the priority side asks for.", "L/min", "Q_w"),
            Param("priority_pressure", "Load pressure on the priority side.", unit="bar", symbol="p_1", hard_min=0.0),
            Param(
                "other_pressure",
                "Load pressure of the other functions; 0 when they idle.",
                unit="bar",
                symbol="p_2",
                required=False,
                default=0.0,
                default_reason="other functions idle",
                hard_min=0.0,
            ),
            positive(
                "control_difference",
                "Pressure difference the valve keeps on the priority side.",
                "bar",
                "Δp_c",
                required=False,
                default=14.0,
                default_reason="within the 12 to 15 bar of Bucher",
            ),
            positive(
                "pump_displacement",
                "Displacement of the pump, for the least speed.",
                "cm**3/rev",
                "V_g",
                required=False,
            ),
            Param(
                "volumetric_efficiency",
                "Volumetric efficiency of the pump.",
                symbol="η_v",
                required=False,
                default=1.0,
                default_reason="pump without leakage",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("priority_flow_served", "Flow the priority side gets.", "L/min", "Q_1"),
            Output("other_flow", "Flow left for the other functions.", "L/min", "Q_2"),
            Output("pump_pressure", "Pressure at the pump.", "bar", "p_p"),
            Output("pump_power", "Hydraulic power of the pump.", "kW", "P_p"),
            Output("useful_power", "Power that reaches both loads.", "kW", "P_u"),
            Output("priority_loss", "Loss on the way to the priority side.", "kW", "P_1"),
            Output("other_loss", "Loss on the way to the other functions.", "kW", "P_2"),
            Output("efficiency", "Useful power over pump power.", "1", "η"),
            Output("least_speed", "Pump speed that just serves the priority side.", "rpm", "n_min"),
        ),
        formulas=(
            "Q_1 = min(Q_p, Q_w), Q_2 = Q_p − Q_1",
            "Q_2 > 0: p_p = max(p_1 + Δp_c, p_2)",
            "Q_2 = 0: p_p = p_1 + Δp_c·(Q_1/Q_w)²",
            "P_p = p_p·Q_p, P_u = p_1·Q_1 + p_2·Q_2",
            "P_1 = (p_p − p_1)·Q_1, P_2 = (p_p − p_2)·Q_2",
            "η = P_u/P_p",
            "n_min = Q_w/(V_g·η_v)",
        ),
        assumptions=(
            (
                "The pump has a fixed flow. The valve holds the priority flow steady, whatever the pressure on "
                "either side."
            ),
        ),
        limitations=(
            (
                "The pressure drop of the valve towards the other side at full flow is left out; it is in the "
                "curves of the maker."
            ),
            (
                "A steering system also needs its flow at the lowest engine speed and with a warm, worn pump: use "
                "the volumetric efficiency of that state."
            ),
        ),
        sources=(
            BUCHER_PRIORITY,
            MECHANICS,
        ),
        related=(
            "mechanical/F-4207",
            "mechanical/F-8008",
            "mechanical/F-2001",
        ),
        formula=_formula,
    )
)
