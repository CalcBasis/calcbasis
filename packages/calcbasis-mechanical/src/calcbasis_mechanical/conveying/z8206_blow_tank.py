"""mechanical/Z-8206 — size and cycle time of a blow tank."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BLOW_TANK, one_of, scope_error

CALC_ID = "mechanical/Z-8206"


def _formula(v, ctx):
    one_of(CALC_ID, v, ("tank_volume", "conveying_flow"))
    share = v["mean_flow"] / v["tanks"]  # of one tank, t/h
    full = v["bulk_density"] * v["filling"] / 1000.0  # t per m³ of tank
    if v["tank_volume"] is not None:
        batch = full * v["tank_volume"]
        cycle = 3600.0 * batch / share
        if cycle <= v["idle_time"]:
            raise scope_error(CALC_ID, "the idle time alone takes the whole cycle.", "Take a larger or a further tank.")
        busy = cycle - v["idle_time"]
    else:
        part = share / v["conveying_flow"]
        if part >= 1.0:
            raise scope_error(CALC_ID, "the flow while conveying must exceed the mean flow of a tank.", "Raise it.")
        cycle = v["idle_time"] / (1.0 - part)
        busy = cycle * part
        batch = share * cycle / 3600.0
    if v["tanks"] > 1.0 and busy * v["tanks"] > cycle * (1.0 + 1e-9):
        ctx.warn("overlap", "The tanks would convey at the same time: each needs its own line, or a faster discharge.")
    return {
        "batch_mass": batch,
        "vessel_volume": batch / full,
        "cycle_time": cycle,
        "conveying_time": busy,
        "batches_per_hour": 3600.0 * v["tanks"] / cycle,
        "flow_while_conveying": 3600.0 * batch / busy,
        "conveying_share": busy / cycle,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Size and cycle time of a blow tank",
        version="1.0.0",
        summary="Batch, cycle time, batches per hour and size of a blow tank for a mean flow, with the flow needed while it conveys; one or several tanks that share the flow.",
        keywords=(
            "blow tank",
            "transporter vessel",
            "batch conveying",
            "conveying cycle",
            "dense phase vessel",
            "仓泵",
            "发送罐",
            "批次",
            "循环时间",
            "输送周期",
        ),
        inputs=(
            Param(
                "mean_flow",
                "Mean mass flow over the whole time, all tanks together.",
                unit="t/h",
                symbol="Q_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "filling",
                "Share of the tank that a batch fills.",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "idle_time",
                "Time per cycle in which a tank does not convey: filling, pressurising, venting, valves.",
                unit="s",
                symbol="t_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tank_volume",
                "Volume of one tank. Give this or the flow while conveying.",
                unit="m**3",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "conveying_flow",
                "Mass flow while a tank conveys.",
                unit="t/h",
                symbol="Q_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tanks",
                "Number of tanks that share the flow.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="single tank",
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("batch_mass", "Mass of one batch.", "t", "m_b"),
            Output("vessel_volume", "Volume of one tank.", "m**3", "V_1"),
            Output("cycle_time", "Time from batch to batch of one tank.", "s", "t_c"),
            Output("conveying_time", "Time in which a tank conveys.", "s", "t_f"),
            Output("batches_per_hour", "Batches of all tanks.", "1/hour", "z_h"),
            Output("flow_while_conveying", "Mass flow while a tank conveys.", "t/h", "Q_1"),
            Output("conveying_share", "Share of the cycle in which a tank conveys.", "1", "r"),
        ),
        formulas=(
            "m_b = ρ·φ·V, t_c = n·m_b/Q_m",
            "t_f = t_c − t_0, Q_1 = m_b/t_f",
            "t_c = t_0/(1 − Q_m/(n·Q_c))",
        ),
        assumptions=(
            "Every batch is equal and leaves the tank completely.",
            "The flow while conveying is the mean over the discharge, with the slow start and the clearing of the pipe.",
        ),
        limitations=(
            "The flow that a pipe can carry in dense phase follows from tests, not from this page.",
            "The idle time must hold the slowest filling and the venting.",
        ),
        sources=(BLOW_TANK,),
        related=(
            "mechanical/Z-8207",
            "mechanical/Z-8001",
            "mechanical/F-9303",
        ),
        formula=_formula,
    )
)
