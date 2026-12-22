"""mechanical/F-4104 — cracking, full flow and reseating of a relief valve."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS
from ._oil import positive

HYDRAFORCE_RESEAT = Source(
    title="Relief valve selection guide",
    publisher="HydraForce",
    license_status="method_cited",
    url="https://www.hydraforce.com/globalassets/technical-documents/rv_sel_guide_bultn.pdf",
    note="Read for the reseating pressure of pilot-operated spool valves, 90 % of the cracking pressure.",
)

CALC_ID = "mechanical/F-4104"


def _formula(v, ctx):
    full, rise = v["full_flow_pressure"], v["pressure_rise"]
    ratio = v["reseat_ratio"]
    crack = full - rise
    if crack <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressure rise is larger than the full flow pressure. No result is returned.",
            hint="The rise is the difference between the pressures at full flow and at the first drops.",
        )
    reseat = ratio * crack
    out = {
        "cracking_pressure": crack,
        "reseat_pressure": reseat,
        "cracking_share": crack / full,
        "closing_band": full - reseat,
    }
    work = v["working_pressure"]
    if work is not None:
        out["margin_to_cracking"] = crack - work
        out["margin_to_reseat"] = reseat - work
        out["least_full_flow_pressure"] = work / ratio + rise
        if work >= crack:
            ctx.warn("valve_open_at_work", "The valve is already open at the working pressure and heats the oil.")
        elif work > reseat:
            ctx.warn("valve_stays_open", "After a peak the valve does not close again at the working pressure.")
    if v["flow"] is not None:
        out["heat_at_full_flow"] = full * v["flow"] / 600.0
    if v["weakest_rating"] is not None:
        out["use_of_rating"] = full / v["weakest_rating"]
        if full > v["weakest_rating"]:
            ctx.warn("part_overloaded", "At full flow the pressure exceeds the rating of the weakest part.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic relief valve: cracking, full flow and reseat pressure",
        version="1.0.0",
        summary=(
            "Pressures at which a hydraulic relief valve opens, passes the whole flow and closes again, their "
            "distance from the working pressure, the lowest setting with which it closes after a peak, and the "
            "check against the weakest part of the system."
        ),
        keywords=(
            "relief valve reseat pressure",
            "relief valve cracking and full flow pressure",
            "relief valve setting above working pressure",
            "relief valve does not close",
            "pressure override relief valve",
            "溢流阀 开启压力 闭合压力",
            "溢流阀 启闭特性",
            "溢流阀 关闭压力",
            "安全阀 设定 高于工作压力",
            "溢流阀 不关闭",
        ),
        inputs=(
            positive(
                "full_flow_pressure",
                "Pressure at which the valve passes the whole flow of the pump, normally the setting.",
                "bar",
                "p_v",
            ),
            Param(
                "pressure_rise",
                "Rise from the first drops to the full flow, from the curve of the valve.",
                unit="bar",
                symbol="Δp_o",
                hard_min=0.0,
            ),
            Param(
                "reseat_ratio",
                "Reseating pressure over cracking pressure.",
                symbol="k_r",
                required=False,
                default=0.9,
                default_reason="pilot-operated spool valves of HydraForce",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("working_pressure", "Highest pressure in normal work.", "bar", "p_w", required=False),
            positive("flow", "Flow of the pump.", "L/min", "Q", required=False),
            positive(
                "weakest_rating", "Rated pressure of the weakest part behind the pump.", "bar", "p_N", required=False
            ),
        ),
        outputs=(
            Output("cracking_pressure", "Pressure at which the valve begins to open.", "bar", "p_o"),
            Output("reseat_pressure", "Pressure at which it has closed again.", "bar", "p_r"),
            Output("cracking_share", "Cracking pressure over full flow pressure.", "1", "k_o"),
            Output("closing_band", "Distance from full flow to closed.", "bar", "Δp_c"),
            Output("margin_to_cracking", "Cracking pressure less working pressure.", "bar", "m_o"),
            Output("margin_to_reseat", "Reseating pressure less working pressure.", "bar", "m_r"),
            Output(
                "least_full_flow_pressure",
                "Lowest setting with which the valve closes again at the working pressure.",
                "bar",
                "p_vmin",
            ),
            Output("heat_at_full_flow", "Heat while the whole flow passes the valve.", "kW", "P"),
            Output("use_of_rating", "Setting over the rating of the weakest part.", "1", "x"),
        ),
        formulas=(
            "p_o = p_v − Δp_o, k_o = p_o/p_v",
            "p_r = k_r·p_o, Δp_c = p_v − p_r",
            "m_o = p_o − p_w, m_r = p_r − p_w",
            "p_vmin = p_w/k_r + Δp_o",
            "P = p_v·Q, x = p_v/p_N",
        ),
        assumptions=(("The tank line has no pressure; add its pressure to all values if it has."),),
        limitations=(
            ("Direct acting poppet valves have other ratios: take them from the data sheet."),
            ("The pressure peak before the valve opens is higher than all these values, see mechanical/F-8204."),
            ("Rules on the setting of a relief valve in ISO 4413 were not read."),
        ),
        sources=(
            HYDRAFORCE_RESEAT,
            MECHANICS,
        ),
        related=(
            "mechanical/F-4101",
            "mechanical/F-4102",
            "mechanical/F-8204",
            "mechanical/F-7101",
        ),
        formula=_formula,
    )
)
