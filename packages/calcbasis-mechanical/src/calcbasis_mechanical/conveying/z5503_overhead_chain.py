"""mechanical/Z-5503 — chain pull and power of an overhead conveyor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HUNG_SECTION, OVERHEAD_CHAIN, G

CALC_ID = "mechanical/Z-5503"


def _formula(v, ctx):
    pull, length, climb = v["pretension"], 0.0, 0.0
    pulls = [pull]
    speed = v["speed"] / 60.0
    empty = v["chain_mass"] + v["carrier_mass"] / v["spacing"]
    for row in v["route"]:
        if abs(row["rise"]) > row["length"] * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value", f"{CALC_ID}: a section rises more than its length.", hint="Check the route."
            )
        flat = math.sqrt(max(0.0, row["length"] ** 2 - row["rise"] ** 2))
        goods = row["load_share"] * v["load_mass"] / v["spacing"]
        pull += G * (empty + goods) * (v["friction"] * flat + row["rise"])
        pulls.append(pull)
        pull *= row["bend_factor"] if pull > 0.0 else 1.0
        pulls.append(pull)
        length += row["length"]
        climb += goods * speed * row["rise"]
    force = pull - v["pretension"]
    out = {
        "end_pull": pull,
        "greatest_pull": max(pulls),
        "least_pull": min(pulls),
        "drive_force": force,
        "lifted_mass": climb,
        "take_up_weight": 2.0 * v["pretension"] / G,
        "track_length": length,
        "carriers": length / v["spacing"],
    }
    if min(pulls) < 0.0:
        ctx.warn("chain_slack", "The chain goes slack on the way: raise the pretension.")
    if force >= 0.0:
        out["motor_power"] = force * speed / 1000.0 / v["efficiency"]
    else:
        ctx.warn("runs_down", "The loads drive the chain: the drive must hold it back.")
    if v["allowed_pull"] is not None:
        out["utilization"] = max(pulls) / v["allowed_pull"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("chain_overloaded", "The pull is above the allowed one: move the drive or add a second one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Chain pull and power of an overhead conveyor",
        version="1.0.0",
        summary="Pull of the chain of an overhead conveyor followed through its track with loads, slopes and bends, the greatest and least pull, the drive force and power, and the weight of the take-up.",
        keywords=(
            "overhead conveyor",
            "trolley conveyor",
            "chain pull",
            "take-up weight",
            "power",
            "悬挂输送机",
            "悬挂链",
            "牵引链",
            "链条张力",
            "张紧重锤",
            "功率",
        ),
        inputs=(
            Param(
                "route",
                "Sections of the track in the running direction, from behind the drive back to it.",
                kind="table",
                fields=(*HUNG_SECTION,),
                min_rows=1,
                max_rows=80,
            ),
            Param("chain_mass", "Mass per length of chain and trolleys.", unit="kg/m", symbol="q_K", hard_min=0.0),
            Param("carrier_mass", "Mass of one carrier.", unit="kg", symbol="m_c", hard_min=0.0),
            Param("load_mass", "Mass of one load.", unit="kg", symbol="m_L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "spacing",
                "Distance of the carriers along the track.",
                unit="m",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction",
                "Friction factor of the trolleys on the track.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("pretension", "Pull behind the drive.", unit="N", symbol="T_0", hard_min=0.0),
            Param("speed", "Speed of the chain.", unit="m/min", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "efficiency",
                "Efficiency of the drive.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "allowed_pull",
                "Allowed pull of the chain.",
                unit="N",
                symbol="T_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("end_pull", "Pull in front of the drive.", "N", "T_n"),
            Output("greatest_pull", "Greatest pull in the track.", "N", "T_max"),
            Output("least_pull", "Least pull in the track.", "N", "T_min"),
            Output("drive_force", "Force of the drive.", "N", "F"),
            Output("motor_power", "Motor power.", "kW", "P_M"),
            Output(
                "lifted_mass",
                "Mass per time that is lifted, times its height; negative if it is lowered.",
                "kg*m/s",
                "W",
            ),
            Output(
                "take_up_weight",
                "Mass of a weight that holds a take-up bend of 180 degrees behind the drive.",
                "kg",
                "m_G",
            ),
            Output("track_length", "Length of the track.", "m", "L"),
            Output("carriers", "Number of carriers.", "1", "n_c"),
            Output("utilization", "Greatest over allowed pull.", "1", "u"),
        ),
        formulas=(
            "q_j = q_K + (m_c + k_j·m_L)/p",
            "T_j = c_j·[T_(j−1) + g·q_j·(μ·√(L_j² − H_j²) + H_j)]",
            "F = T_n − T_0, P_M = F·v/(60000·η)",
            "m_G = 2·T_0/g",
        ),
        assumptions=(
            "Friction acts on the level length of a section. The loads are spread evenly along the chain.",
            "Bend factors cover wheels, roller rows and vertical bends, as given by the maker of the track.",
        ),
        limitations=(
            "Check the route again with only the rising parts loaded: that is often the worst case.",
            "Drying ovens and paint raise the friction of the trolleys.",
        ),
        sources=(OVERHEAD_CHAIN,),
        related=(
            "mechanical/Z-5502",
            "mechanical/Z-6309",
            "mechanical/Z-6404",
            "mechanical/M-6307",
        ),
        formula=_formula,
    )
)
