"""mechanical/Z-6304 — chain pull and power of a scraper conveyor or scraper reclaimer."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SCRAPER_BALANCE, SCRAPER_CHAIN, G

CALC_ID = "mechanical/Z-6304"


def _formula(v, ctx):
    slope, length = math.radians(v["slope"]), v["length"]
    goods, chain = v["material_mass"], v["chain_mass"]
    mixed = (v["material_friction"] * goods + v["chain_friction"] * chain) / (goods + chain)
    empty = G * chain * length * (v["chain_friction"] * math.cos(slope) - math.sin(slope))
    loaded = G * (goods + chain) * length * (mixed * math.cos(slope) + math.sin(slope)) + v["digging_force"]
    start = v["pretension"]
    tail = start + empty
    behind = tail * v["wheel_factor"] if tail > 0.0 else tail
    head = behind + loaded
    force = head - start
    greatest, least = max(start, tail, behind, head), min(start, tail, behind, head)
    out = {
        "empty_force": empty,
        "loaded_force": loaded,
        "mixed_friction": mixed,
        "tail_pull": behind,
        "greatest_pull": greatest,
        "least_pull": least,
        "strand_pull": greatest / v["strands"] * (1.2 if v["strands"] > 1.0 else 1.0),
        "drive_force": force,
        "mass_flow": 3.6 * goods * v["speed"],
    }
    if force >= 0.0:
        out["motor_power"] = force * v["speed"] / 1000.0 / v["efficiency"]
    else:
        ctx.warn("runs_down", "Chain and load run down by themselves: the drive must hold them back.")
    if least < 0.0:
        ctx.warn("chain_slack", "The chain goes slack: raise the pretension.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Chain pull and power of a scraper conveyor or scraper reclaimer",
        version="1.0.0",
        summary="Pull of a scraper chain in the empty and the loaded run from friction, lift and digging, the mixed friction factor, the greatest and least pull, the pull per strand and the motor power.",
        keywords=(
            "scraper conveyor",
            "drag chain conveyor",
            "armoured face conveyor",
            "scraper reclaimer",
            "chain pull",
            "刮板输送机",
            "刮板取料机",
            "刮板链",
            "牵引力",
            "功率",
        ),
        inputs=(
            Param("length", "Length between the wheels.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "slope",
                "Slope of the conveyor, negative if it runs down with its load.",
                unit="deg",
                symbol="δ",
                required=False,
                default=0.0,
                default_reason="level",
                hard_min=-60.0,
                hard_max=90.0,
            ),
            Param(
                "material_mass",
                "Material per length in the loaded run.",
                unit="kg/m",
                symbol="q_M",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "chain_mass",
                "Mass per length of chain and scrapers.",
                unit="kg/m",
                symbol="q_K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "material_friction",
                "Friction factor of the material in the trough or on the pile.",
                symbol="μ_M",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "chain_friction",
                "Friction factor of the chain on its guide.",
                symbol="μ_K",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "digging_force",
                "Force to cut the material out of a pile.",
                unit="N",
                symbol="F_G",
                required=False,
                default=0.0,
                default_reason="no digging",
                hard_min=0.0,
            ),
            Param("pretension", "Pull behind the drive.", unit="N", symbol="T_0", hard_min=0.0),
            Param(
                "wheel_factor",
                "Pull behind over pull before the tail wheel.",
                symbol="c_u",
                required=False,
                default=1.05,
                default_reason="assumed for a wheel in roller bearings",
                hard_min=1.0,
            ),
            Param(
                "strands",
                "Number of chain strands.",
                symbol="z",
                required=False,
                default=1.0,
                default_reason="one strand",
                hard_min=1.0,
                whole=True,
                hard_max=6.0,
            ),
            Param("speed", "Speed of the chain.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "efficiency",
                "Efficiency of the drive.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("empty_force", "Force of the empty run.", "N", "F_e"),
            Output("loaded_force", "Force of the loaded run.", "N", "F_l"),
            Output("mixed_friction", "Friction force over the weight of chain and material.", "1", "μ_mix"),
            Output("tail_pull", "Pull behind the tail wheel.", "N", "T_2"),
            Output("greatest_pull", "Greatest pull, in front of the drive if the chain pulls upwards.", "N", "T_max"),
            Output("least_pull", "Least pull.", "N", "T_min"),
            Output("strand_pull", "Greatest pull per strand if one of several takes a fifth more.", "N", "T_z"),
            Output("drive_force", "Force of the drive.", "N", "F"),
            Output("motor_power", "Motor power.", "kW", "P_M"),
            Output("mass_flow", "Flow.", "t/h", "Q"),
        ),
        formulas=(
            "μ_mix = (μ_M·q_M + μ_K·q_K)/(q_M + q_K)",
            "F_e = g·q_K·L·(μ_K·cos δ − sin δ)",
            "F_l = g·(q_M + q_K)·L·(μ_mix·cos δ + sin δ) + F_G",
            "T_2 = c_u·(T_0 + F_e), T_max = T_2 + F_l",
            "F = T_2 + F_l − T_0, P_M = F·v/(1000·η)",
        ),
        assumptions=(
            "The drive sits at the head and pulls the loaded run. The empty run lies on a guide as long as the loaded one.",
            "The material lies evenly along the loaded run.",
        ),
        limitations=(
            "A start under a settled load needs far more force than the steady run.",
            "Damp, sticky or lumpy material rubs harder. The report measured factors well above the usual 0.35 with lumps and rock.",
        ),
        sources=(
            SCRAPER_BALANCE,
            SCRAPER_CHAIN,
        ),
        related=(
            "mechanical/Z-6301",
            "mechanical/Z-6303",
            "mechanical/Z-6404",
            "mechanical/Z-9005",
            "mechanical/M-6307",
        ),
        formula=_formula,
    )
)
