"""mechanical/N-9105 — water a cooling system holds and how long the chemicals stay in it."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GB_50050_VOLUME

CALC_ID = "mechanical/N-9105"


def _formula(v, ctx):
    closed = v["system_type"] == "closed"
    if closed:
        volume = v["process_volume"] + v["equipment_volume"] + v["pipe_volume"] + v["tank_volume"]
    else:
        volume = v["equipment_volume"] + v["pipe_volume"] + v["basin_volume"]
    if volume <= 0.0:
        raise CalcError(
            "invalid_value",
            "The parts given hold no water at all.",
            hint="Give the water in the plant, in the pipes and in the basin or the process equipment.",
        )
    leaving = v["blowdown"] + v["drift"]
    out = {"volume": volume}
    if leaving > 0.0:
        out["retention_time"] = volume / leaving
    else:
        ctx.warn(
            "no_water_leaves",
            "No blowdown and no drift were given, so the retention time of clause 3.2.1 cannot be worked out.",
        )
    flow = v["circulating_flow"]
    if flow is not None:
        out["volume_share"] = volume / flow
        if not closed and out["volume_share"] > 1.0 / 3.0:
            ctx.warn(
                "volume_above_third",
                "The volume is more than a third of the hourly circulating flow, which clause 3.2.2 wants it "
                "to stay below outside metallurgy, power and refining.",
            )
    allowed = v["allowed_time"]
    if allowed is not None and "retention_time" in out:
        out["time_margin"] = allowed - out["retention_time"]
        if out["time_margin"] < 0.0:
            ctx.warn(
                "chemicals_stay_too_long",
                "The chemicals stay longer than the formulation allows, so clause 3.2.1 asks for a smaller "
                "volume or another formulation.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Water a recirculating cooling system holds, and the time its chemicals stay in it (GB/T 50050)",
        version="1.0.0",
        summary=(
            "Water volume of an industrial recirculating cooling system and the design retention time of its "
            "treatment chemicals, after clauses 3.2.1 to 3.2.3 of GB/T 50050: the volume is the water in the "
            "pumps, the exchangers and the other plant, in the pipes and in the basin of an open system or in the "
            "process equipment and the expansion tank of a closed one, and the retention time is that volume "
            "divided by the water that leaves as blowdown and drift."
        ),
        keywords=(
            "water volume of a cooling water system",
            "retention time of a water treatment chemical",
            "design retention time",
            "cooling tower basin volume",
            "closed cooling system volume",
            "循环冷却水系统水容积",
            "药剂停留时间",
            "设计停留时间",
            "冷却塔集水池容积",
            "闭式系统水容积",
        ),
        inputs=(
            Param(
                "system_type",
                "Kind of system. An open system runs over a cooling tower and holds water in its basin; a closed system is filled and sealed, with an expansion tank.",
                kind="choice",
                choices=["open", "closed"],
                default="open",
                default_reason="the open system of clause 3.2.2, which is the usual one",
            ),
            Param(
                "blowdown",
                "Water bled off the system, forced and natural together.",
                unit="m**3/h",
                symbol="Q_b",
                hard_min=0.0,
                hard_max=1e5,
                default=0.0,
                default_reason="no bleed given",
            ),
            Param(
                "drift",
                "Water the tower throws out as drift.",
                unit="m**3/h",
                symbol="Q_w",
                hard_min=0.0,
                hard_max=1e5,
                default=0.0,
                default_reason="no drift given",
            ),
            Param(
                "equipment_volume",
                "Water in the pumps, the exchangers and the other treatment plant.",
                unit="m**3",
                symbol="V_e",
                hard_min=0.0,
                hard_max=1e5,
            ),
            Param(
                "pipe_volume",
                "Water in the pipes of the system.",
                unit="m**3",
                symbol="V_r",
                hard_min=0.0,
                hard_max=1e5,
            ),
            Param(
                "basin_volume",
                "Water in the basin of the tower and in the suction pit, for an open system.",
                unit="m**3",
                symbol="V_t",
                hard_min=0.0,
                hard_max=1e5,
                default=0.0,
                default_reason="no basin, as in a closed system",
            ),
            Param(
                "process_volume",
                "Water inside the process equipment, for a closed system.",
                unit="m**3",
                symbol="V_p",
                hard_min=0.0,
                hard_max=1e5,
                default=0.0,
                default_reason="none, as in an open system",
            ),
            Param(
                "tank_volume",
                "Water in the expansion tank or the break tank, for a closed system.",
                unit="m**3",
                symbol="V_k",
                hard_min=0.0,
                hard_max=1e5,
                default=0.0,
                default_reason="none, as in an open system",
            ),
            Param(
                "circulating_flow",
                "Water the pumps move round the system. Leave it out not to compare the volume against it.",
                unit="m**3/h",
                symbol="Q_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
                required=False,
            ),
            Param(
                "allowed_time",
                "Time the chemicals of the chosen formulation may stay in the system, which the maker of the chemicals gives. Leave it out not to compare.",
                unit="h",
                symbol="T_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e4,
                required=False,
            ),
        ),
        outputs=(
            Output("volume", "Water the system holds.", "m**3", "V"),
            Output("retention_time", "Design retention time of the chemicals.", "h", "T_d"),
            Output("volume_share", "Volume against the hourly circulating flow.", "1", "x_v"),
            Output(
                "time_margin",
                "Allowed time less the design retention time. Below zero the chemicals stay too long.",
                "h",
                "T_m",
            ),
        ),
        formulas=(
            "open system: V = V_e + V_r + V_t",
            "closed system: V = V_p + V_e + V_r + V_k",
            "T_d = V/(Q_b + Q_w)",
            "x_v = V/Q_r",
        ),
        assumptions=(
            "The system runs steadily, so the blowdown and the drift are the only ways water leaves it.",
            "The volumes handed in are the water the parts really hold, not the volume of their shells.",
            "The chemicals leave with the water, which is what the retention time of the clause stands for.",
        ),
        limitations=(
            (
                "The retention time of clause 3.2.1 is a design figure for the chemicals, not the time a tracer needs "
                "to go round the system."
            ),
            (
                "Clause 3.2.2 wants the volume of an open system below a third of the hourly circulating flow, and "
                "the explanation says metallurgy, power and refining plants may go above it. The check here reports "
                "the share and leaves the judgement to the designer."
            ),
            (
                "The volume of the process equipment of a closed system comes from the process side, as the "
                "explanation of clause 3.2.3 says."
            ),
            (
                "A closed system has no drift and usually no bleed, so its retention time only means something where "
                "water really leaves it."
            ),
        ),
        sources=(GB_50050_VOLUME,),
        related=(
            "mechanical/N-9103",
            "mechanical/N-9106",
            "mechanical/N-9108",
            "mechanical/N-7201",
        ),
        formula=_formula,
    )
)
