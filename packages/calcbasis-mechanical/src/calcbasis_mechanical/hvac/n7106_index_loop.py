"""mechanical/N-7106 — index loop of direct and reverse return systems."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_WATER, GRAVITY, own

CALC_ID = "mechanical/N-7106"


def _formula(v, ctx):
    rows = v["branches"]
    loops = []
    for j, row in enumerate(rows):
        back = rows[: j + 1] if v["arrangement"] == "direct" else rows[j:]
        mains = sum(r["supply_loss"] for r in rows[: j + 1]) + sum(r["return_loss"] for r in back)
        loops.append(mains + row["branch_loss"])
    largest, smallest = max(loops), min(loops)
    pressure = (1.0 + v["margin"]) * (v["plant_loss"] + largest)
    difference = 100.0 * (1.0 - smallest / largest)
    if difference > 15.0 * (1.0 + 1e-9):
        ctx.warn("not_balanced", "The loops differ by more than 15 %. Change pipe sizes or add balancing valves.")
    return {
        "index_loss": v["plant_loss"] + largest,
        "pump_pressure": pressure,
        "pump_head": pressure / GRAVITY,
        "index_branch": loops.index(largest) + 1,
        "network_loss": largest,
        "smallest_loss": smallest,
        "imbalance": difference,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Index loop of a water system with direct or reverse return",
        version="1.0.0",
        summary=(
            "Pressure loss of every loop of a two-pipe water system with direct or reverse return from the losses "
            "of its sections, with the index loop, the head of the pump and the balance of the loops."
        ),
        keywords=(
            "index circuit",
            "reverse return",
            "direct return",
            "two-pipe system",
            "pump head",
            "critical loop",
            "同程系统",
            "异程系统",
            "最不利环路",
            "水泵扬程",
            "环路阻力",
        ),
        inputs=(
            Param(
                "arrangement",
                "Direct return, or reverse return with the first unit served and the last one returned.",
                kind="choice",
                choices=("direct", "reverse"),
                default="direct",
                default_reason="most common arrangement",
            ),
            Param(
                "branches",
                "Branches in the order in which the supply main reaches them.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param(
                        "supply_loss",
                        "Loss of the supply main between the branch before, or the plant, and this one.",
                        unit="kPa",
                        symbol="ΔP_si",
                        hard_min=0.0,
                    ),
                    Param(
                        "branch_loss",
                        "Loss of the branch with its unit and valves.",
                        unit="kPa",
                        symbol="ΔP_bi",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "return_loss",
                        "Loss of the return main from this branch to the next junction on its way back.",
                        unit="kPa",
                        symbol="ΔP_ri",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "plant_loss",
                "Loss of the plant: chiller or boiler, strainer and pipes that all loops share.",
                unit="kPa",
                symbol="ΔP_0",
                hard_min=0.0,
                default=0.0,
                default_reason="only the network",
            ),
            Param(
                "margin",
                "Allowance on the head of the pump.",
                symbol="m_p",
                hard_min=0.0,
                hard_max=0.5,
                default=0.05,
                default_reason="small allowance of 5 %",
            ),
        ),
        outputs=(
            Output("index_loss", "Pressure loss of the index loop with the plant.", "kPa", "ΔP"),
            Output("pump_pressure", "Pressure of the pump.", "kPa", "p_p"),
            Output("pump_head", "Head of the pump.", "m", "H"),
            Output("index_branch", "Number of the branch in the index loop.", "1", "j_m"),
            Output("network_loss", "Loss of the index loop without the plant.", "kPa", "ΔP_max"),
            Output("smallest_loss", "Smallest loss of a loop without the plant.", "kPa", "ΔP_min"),
            Output("imbalance", "Relative difference of the loops.", "percent", "x_m"),
        ),
        formulas=(
            "direct: ΔP_j = Σ(i ≤ j) (ΔP_si + ΔP_ri) + ΔP_bj",
            "reverse: ΔP_j = Σ(i ≤ j) ΔP_si + ΔP_bj + Σ(i ≥ j) ΔP_ri",
            "ΔP = ΔP_0 + max(ΔP_j)",
            "p_p = (1 + m_p)·ΔP",
            "H = 1000·p_p/(ρ·g), ρ = 1000 kg/m³",
            "x_m = 100·(1 − ΔP_min/ΔP_max)",
        ),
        assumptions=(
            "Every section carries its design flow. The losses are for this flow.",
            "The circuit is closed, so its height does not count.",
        ),
        limitations=(
            "In a reverse return system the index loop can be in the middle. This check finds it.",
            (
                "The balance here contains the mains. Clause 5.9.11 of GB 50736 leaves out the pipes that two loops "
                "share."
            ),
            "The allowance of 5 % is common practice and not a rule.",
        ),
        sources=(
            GB_50736_WATER,
            own(
                "Sum of the pressure losses along each loop",
                "In a closed circuit the pump covers the loss of the loop with the highest sum.",
            ),
        ),
        related=(
            "mechanical/N-7102",
            "mechanical/N-7104",
            "mechanical/Q-5201",
        ),
        formula=_formula,
    )
)
