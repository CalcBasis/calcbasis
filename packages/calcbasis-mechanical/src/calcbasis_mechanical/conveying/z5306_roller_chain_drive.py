"""mechanical/Z-5306 — longest length of a chain driven roller conveyor."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CONVEYOR_CHAINS, ROLLER_CHAIN, G

CALC_ID = "mechanical/Z-5306"


def _formula(v, ctx):
    strength = v["breaking_load"]
    if strength is None:
        if v["chain"] == "other":
            raise CalcError("missing_input", f"{CALC_ID}: this chain needs breaking_load.", hint="See its data sheet.")
        strength = CONVEYOR_CHAINS[v["chain"]]
    halves = 2.0 if v["drive_in_middle"] == "yes" else 1.0
    allowed = strength / v["safety"]
    distance = v["speed"] * v["cycle_time"]
    per_metre = v["roller_resistance"] * v["load_mass"] * G / distance
    longest = halves * allowed / per_metre
    length = longest if v["length"] is None else v["length"]
    out = {
        "working_load": allowed,
        "longest_length": longest,
        "power": length * per_metre * v["speed"] / v["efficiency"],
        "load_distance": distance,
    }
    if v["length"] is not None:
        out["chain_pull"] = length / halves * per_metre
        out["utilization"] = length / longest
        out["loads_on_conveyor"] = length / distance
        if length > longest * (1.0 + 1e-12):
            ctx.warn("too_long", "The chain cannot drive this length: split the conveyor or take a stronger chain.")
    if v["speed"] > 0.5:
        ctx.warn("fast_chain", "The guide does not recommend chains above 0.5 m/s: they get loud.")
    if length / halves > 15.0 * (1.0 + 1e-12):
        ctx.warn("long_drive", "Drive lengths above 15 m have often caused trouble, whatever the chain can carry.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Longest length of a chain driven roller conveyor",
        version="1.0.0",
        summary="Chain pull and drive power of a roller conveyor whose rollers are driven by one chain, and the longest length that the chain can drive.",
        keywords=(
            "chain driven roller conveyor",
            "pallet conveyor",
            "drive length",
            "chain pull",
            "roller resistance",
            "链传动辊筒",
            "托盘输送机",
            "驱动长度",
            "辊道链条",
            "链条拉力",
        ),
        inputs=(
            Param(
                "load_mass",
                "Mass of one load, for example a pallet.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cycle_time",
                "Time between two loads that follow each other.",
                unit="s",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Conveying speed.", unit="m/s", symbol="S", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "roller_resistance",
                "Resistance factor of the roller track.",
                symbol="μ",
                required=False,
                default=0.1,
                default_reason="usual value in the guide",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "chain", "Chain size; gives its breaking load.", kind="choice", choices=("06B", "08B", "10B", "other")
            ),
            Param(
                "breaking_load",
                "Breaking load of the chain; needed for other sizes.",
                unit="N",
                symbol="F_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "safety",
                "Breaking load over working load.",
                symbol="s",
                required=False,
                default=7.0,
                default_reason="usual value in the guide",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the conveyor.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "drive_in_middle",
                "The drive stands in the middle and drives both halves.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="the usual case",
            ),
            Param(
                "efficiency",
                "Efficiency of the gear motor.",
                symbol="η",
                required=False,
                default=1.0,
                default_reason="power at the drive sprocket",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("working_load", "Allowed chain pull.", "N", "F_max"),
            Output("longest_length", "Longest length from one drive.", "m", "L_max"),
            Output("chain_pull", "Greatest chain pull at this length.", "N", "F"),
            Output("utilization", "Chain pull over allowed pull.", "1", "u"),
            Output("loads_on_conveyor", "Loads on the conveyor.", "1", "n"),
            Output("power", "Drive power; at the longest length if none is given.", "W", "P"),
            Output("load_distance", "Distance between the loads.", "m", "e"),
        ),
        formulas=(
            "F_max = F_b/s",
            "L_max = F_max·S·t/(μ·m·g)",
            "P = L·μ·m·g/(t·η)",
        ),
        assumptions=(
            "The loads follow each other evenly, so that a mean load per metre can be used.",
            "The chain drives from roller to roller or along all rollers; its pull is greatest at the drive.",
        ),
        limitations=(
            "Starting with full load needs more pull than steady running.",
            "Flanged rollers that guide pallets raise the resistance.",
            "Stopped loads on driven rollers are not covered.",
            "The breaking loads are the ones the guide lists for three sizes; check them for your chain.",
        ),
        sources=(ROLLER_CHAIN,),
        related=(
            "mechanical/Z-5311",
            "mechanical/Z-5301",
            "mechanical/M-6307",
        ),
        formula=_formula,
    )
)
