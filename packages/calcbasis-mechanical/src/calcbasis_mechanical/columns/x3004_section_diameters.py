"""mechanical/X-3004 — diameters of the sections of a tray column."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, value_error

CALC_ID = "mechanical/X-3004"


SECTIONS = own(
    "Flooding velocity applied to each section",
    "Definition of the capacity factor after Souders and Brown, solved for the diameter of each section.",
)


def _formula(v, ctx):
    rows, share = v["sections"], v["flooding_share"]
    sizes = []
    for n, row in enumerate(rows, 1):
        gas, liquid = row["vapor_density"], row["liquid_density"]
        if liquid <= gas:
            raise value_error(CALC_ID, f"in section {n} the liquid is not heavier than the vapour.", "Check the row.")
        flood = row["capacity"] * math.sqrt((liquid - gas) / gas)
        area = row["vapor_flow"] / 3600.0 / (share * flood * (1.0 - row["downcomer_share"]) * gas)
        sizes.append(1000.0 * math.sqrt(4.0 * area / math.pi))
    large, small = max(sizes), min(sizes)
    ratio = small / large
    if share * ratio**2 < 0.4 * share:
        ctx.warn("wide_section", "One section carries less than 40 % of the load the shell can take: check weeping.")
    used = sum(d * row["height"] for d, row in zip(sizes, rows, strict=True))
    return {
        "diameter": large,
        "governing_section": sizes.index(large) + 1,
        "smallest_diameter": small,
        "smallest_section": sizes.index(small) + 1,
        "diameter_ratio": ratio,
        "least_approach": share * ratio**2,
        "shell_saving": 1.0 - used / (large * sum(row["height"] for row in rows)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tray column with sections: governing diameter and one shell or two",
        version="1.0.0",
        summary=(
            "Diameter that each section of a tray column needs, for example above and below the feed, the section "
            "that decides, how far the others are from flooding in a shell of one diameter, and the shell area "
            "saved by a stepped column."
        ),
        keywords=(
            "rectifying and stripping section diameter",
            "swaged column",
            "stepped column diameter",
            "governing section diameter",
            "two diameter column",
            "精馏段塔径",
            "提馏段塔径",
            "变径塔",
            "分段塔径",
            "控制塔径",
        ),
        inputs=(
            Param(
                "sections",
                "The sections of the column from top to bottom, each at its highest load.",
                kind="table",
                min_rows=2,
                max_rows=10,
                fields=(
                    positive("vapor_flow", "Vapour flow.", "kg/h", "m_V"),
                    positive("vapor_density", "Density of the vapour.", "kg/m**3", "ρ_V"),
                    positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_L"),
                    positive(
                        "capacity",
                        "Capacity factor with all corrections, for example from mechanical/X-3002.",
                        "m/s",
                        "C",
                        hard_max=1.0,
                    ),
                    Param(
                        "downcomer_share",
                        "Downcomer area over column area.",
                        symbol="r_d",
                        default=0.1,
                        default_reason="little liquid",
                        hard_min=0.0,
                        hard_max=0.5,
                    ),
                    positive("height", "Height of the section.", "m", "h"),
                ),
            ),
            Param(
                "flooding_share",
                "Vapour velocity over the flooding velocity.",
                symbol="f",
                default=0.8,
                default_reason="usual value for liquids that do not foam",
                hard_min=0.1,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("diameter", "Diameter of the section that decides.", "mm", "D"),
            Output("governing_section", "Number of the section that decides, counted from the top.", "1", "n_g"),
            Output("smallest_diameter", "Smallest diameter that a section needs.", "mm", "D_s"),
            Output("smallest_section", "Number of the section with the smallest diameter.", "1", "n_s"),
            Output("diameter_ratio", "Smallest over largest diameter.", "1", "r_D"),
            Output("least_approach", "Share of flooding in that section when the shell has one diameter.", "1", "f_s"),
            Output("shell_saving", "Cylinder area saved when each section has its own diameter.", "1", "s_A"),
        ),
        formulas=(
            "u_F = C·√[(ρ_L − ρ_V)/ρ_V]",
            "D_i = √{4·m_V/[f·u_F·π·(1 − r_d)·ρ_V]}",
            "D = max D_i, D_s = min D_i, r_D = D_s/D",
            "f_s = f·r_D²",
            "s_A = 1 − Σ(D_i·h_i)/(D·Σh_i)",
        ),
        assumptions=(
            "Each section is described by the tray with its highest load.",
            "The saving counts the cylinder only, without the cone between two diameters.",
        ),
        limitations=(
            "A section far below flooding can weep: check it with mechanical/S-4005 or give it fewer holes.",
            "Pressure, wind and the cost of the cone decide too if a stepped shell is worth it.",
        ),
        sources=(SECTIONS,),
        related=(
            "mechanical/S-4001",
            "mechanical/S-4005",
            "mechanical/X-3002",
            "mechanical/X-7006",
        ),
        formula=_formula,
    )
)
