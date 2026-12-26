"""mechanical/Z-6309 — tube chain conveyor: filling, chain pull and power."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CHAIN_SECTION, TUBE_CHAIN, G, scope_error

CALC_ID = "mechanical/Z-6309"


def _formula(v, ctx):
    line = v["mass_flow"] / 3.6 / v["speed"]
    area = math.pi * (v["tube_diameter"] / 1000.0) ** 2 / 4.0 * (1.0 - v["solid_share"])
    filling = line / (v["bulk_density"] * area)
    if filling > 1.0 + 1e-9:
        raise scope_error(
            CALC_ID, f"the tube would be {filling:.3g} times full.", "Take a wider tube or a faster chain."
        )
    chain, pull, lift = v["chain_mass"], v["pretension"], 0.0
    pulls = [pull]
    for row in v["route"]:
        if abs(row["rise"]) > row["length"] * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value", f"{CALC_ID}: a section rises more than its length.", hint="Check the route."
            )
        flat = math.sqrt(max(0.0, row["length"] ** 2 - row["rise"] ** 2))
        goods = row["load_share"] * line
        lift += G * goods * row["rise"]
        pull += G * (
            (v["chain_friction"] * chain + v["material_friction"] * goods) * flat + (chain + goods) * row["rise"]
        )
        pulls.append(pull)
        # a slack chain gains nothing in a bend
        pull *= math.exp(v["chain_friction"] * math.radians(row["bend"])) if pull > 0.0 else 1.0
        pulls.append(pull)
    force = pull - v["pretension"]
    out = {
        "filling": filling,
        "material_mass": line,
        "end_pull": pull,
        "greatest_pull": max(pulls),
        "least_pull": min(pulls),
        "drive_force": force,
        "shaft_power": force * v["speed"] / 1000.0,
    }
    if min(pulls) < 0.0:
        ctx.warn("chain_slack", "The chain goes slack in the loop: raise the pretension.")
    if force > 0.0:
        out["lift_share"] = lift / force
        if v["efficiency"] is not None:
            out["motor_power"] = out["shaft_power"] / v["efficiency"]
    else:
        ctx.warn("runs_down", "The load drives the chain: the drive must hold it back.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tube chain conveyor: filling, chain pull and power",
        version="1.0.0",
        summary="Filling of a tube chain conveyor for a flow, the chain pull followed through straight sections, rises and bends of the loop, the greatest and least pull, and the drive power.",
        keywords=(
            "tube chain conveyor",
            "tubular drag conveyor",
            "disc conveyor",
            "chain pull",
            "bends",
            "管链输送机",
            "管链机",
            "圆盘输送",
            "链条牵引力",
            "弯管",
        ),
        inputs=(
            Param(
                "route",
                "Sections of the loop in the running direction, from behind the drive back to it.",
                kind="table",
                fields=(*CHAIN_SECTION,),
                min_rows=1,
                max_rows=40,
            ),
            Param("mass_flow", "Flow of material.", unit="t/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "tube_diameter",
                "Inner diameter of the tube.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed of the chain.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "solid_share",
                "Share of the tube that chain and discs take up.",
                symbol="k_s",
                required=False,
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
                hard_max=0.9,
            ),
            Param("chain_mass", "Mass per length of chain and discs.", unit="kg/m", symbol="q_K", hard_min=0.0),
            Param(
                "chain_friction",
                "Friction factor of the discs in the tube.",
                symbol="μ_K",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "material_friction",
                "Friction factor of the material in the tube.",
                symbol="μ_M",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param("pretension", "Pull behind the drive.", unit="N", symbol="T_0", hard_min=0.0),
            Param(
                "efficiency",
                "Efficiency of the drive.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("filling", "Share of the free section that is filled.", "1", "φ"),
            Output("material_mass", "Material per length.", "kg/m", "q_M"),
            Output("end_pull", "Pull in front of the drive.", "N", "T_n"),
            Output("greatest_pull", "Greatest pull in the loop.", "N", "T_max"),
            Output("least_pull", "Least pull in the loop.", "N", "T_min"),
            Output("drive_force", "Force of the drive.", "N", "F"),
            Output("shaft_power", "Power at the drive wheel.", "kW", "P"),
            Output("motor_power", "Power of the motor.", "kW", "P_M"),
            Output("lift_share", "Share of the lift in the drive force.", "1", "k_H"),
        ),
        formulas=(
            "q_M = Q/(3.6·v), φ = 4·q_M/(ρ·π·D²·(1 − k_s))",
            "T_j = {T_(j−1) + g·[(μ_K·q_K + μ_M·k_j·q_M)·a_j + (q_K + k_j·q_M)·H_j]}·exp(μ_K·β_j)",
            "a_j = √(L_j² − H_j²)",
            "F = T_n − T_0, P = F·v/1000, P_M = P/η",
        ),
        assumptions=(
            "Friction in a section acts on its horizontal length; upright tubes have none.",
            "In bends the pull presses the discs to the wall. The weight in the bend itself is part of the section before it.",
        ),
        limitations=(
            "Material that jams between disc and wall can add far more friction than this. Tests with the material decide.",
            "Upright sections need a filling close to full, or the material falls back past the discs.",
        ),
        sources=(TUBE_CHAIN,),
        related=(
            "mechanical/Z-6301",
            "mechanical/Z-6404",
            "mechanical/Z-5205",
            "mechanical/M-6307",
        ),
        formula=_formula,
    )
)
