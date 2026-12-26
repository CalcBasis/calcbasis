"""mechanical/Y-6009 — forging hammer: energy and number of blows."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, IMPACT, many

CALC_ID = "mechanical/Y-6009"


def _formula(v, ctx):
    ram, rebound = v["ram_mass"], v["rebound"]
    energy = (ram * GRAVITY + 1000.0 * v["cylinder_force"]) * v["drop_height"]
    speed = math.sqrt(2.0 * energy / ram)
    anvil = v["anvil_mass"]
    share = 1.0 if anvil is None else anvil / (anvil + ram)
    efficiency = share * (1.0 - rebound**2)
    useful = efficiency * energy / 1000.0
    out = {
        "ram_speed": speed,
        "blow_energy": energy / 1000.0,
        "efficiency": efficiency,
        "useful_energy": useful,
        "anvil_speed": 0.0 if anvil is None else ram * speed * (1.0 + rebound) / (anvil + ram),
    }
    if anvil is not None and anvil < 10.0 * ram:
        ctx.warn(
            "light_anvil", "The anvil has less than 10 times the mass of the ram: more energy goes into the ground."
        )
    if v["work"] is not None:
        out["blows"] = many(CALC_ID, v["work"] / useful, "blows")
        if out["blows"] > 20:
            ctx.warn("many_blows", "More than 20 blows: the piece cools down. Use a larger hammer.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Forging hammer: energy and number of blows",
        version="1.0.0",
        summary="Energy of a drop or power hammer, the share that reaches the forging through anvil and rebound, and the number of blows for a given work.",
        keywords=(
            "forging hammer",
            "drop hammer",
            "blow energy",
            "blow efficiency",
            "锻锤",
            "打击能量",
            "打击效率",
            "打击次数",
        ),
        inputs=(
            Param(
                "ram_mass", "Mass of the falling parts.", unit="kg", symbol="m_r", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("drop_height", "Stroke of the ram.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "cylinder_force",
                "Mean force of steam or air on the ram on its way down.",
                unit="kN",
                symbol="F_z",
                required=False,
                default=0.0,
                default_reason="gravity drop hammer",
                hard_min=0.0,
            ),
            Param(
                "anvil_mass",
                "Mass of anvil and lower die; leave out for an anvil that does not move.",
                unit="kg",
                symbol="m_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rebound",
                "Coefficient of rebound: near 0 on hot soft metal, up to 0.5 or more in the last blows.",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="soft blow",
                hard_max=0.99,
                hard_min=0.0,
            ),
            Param(
                "work",
                "Work the forging needs.",
                unit="kJ",
                symbol="W",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("ram_speed", "Speed of the ram at the blow.", "m/s", "v"),
            Output("blow_energy", "Energy of the ram.", "kJ", "E"),
            Output("efficiency", "Share of the energy that shapes the forging.", "1", "η"),
            Output("useful_energy", "Energy that goes into the forging per blow.", "kJ", "E_u"),
            Output("anvil_speed", "Speed of the anvil just after the blow.", "m/s", "v_a"),
            Output("blows", "Number of blows.", "1", "n"),
        ),
        formulas=(
            "E = (m_r·g + F_z)·H = m_r·v²/2",
            "η = m_a/(m_a + m_r)·(1 − e²)",
            "v_a = m_r·v·(1 + e)/(m_a + m_r)",
            "n = ⌈W/(η·E)⌉",
        ),
        assumptions=(
            "Friction of the guides is neglected.",
            "The anvil moves freely during the short blow; its foundation acts only later.",
        ),
        limitations=(
            "The rebound rises from blow to blow as the piece gets thinner and colder, so the last blows do less.",
            "The work must be that at the temperature and speed of the hammer.",
            "The load on the foundation is in mechanical/C-8301.",
        ),
        sources=(IMPACT,),
        related=(
            "mechanical/Y-6001",
            "mechanical/Y-6005",
            "mechanical/C-8301",
        ),
        formula=_formula,
    )
)
