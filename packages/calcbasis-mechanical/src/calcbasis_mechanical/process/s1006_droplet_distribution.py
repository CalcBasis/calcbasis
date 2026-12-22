"""mechanical/S-1006 — separation efficiency from the droplet size distribution."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MECHANICS, positive

CALC_ID = "mechanical/S-1006"


def _caught_below(top, spread):
    """Share of the liquid in droplets below the cut that settles, when a droplet is caught as its diameter squared."""
    end = min(1.0, (700.0 / top) ** (1.0 / spread))
    steps = 4000
    width = end / steps

    def density(s):
        return s ** (spread + 1.0) * math.exp(-top * s**spread) * top * spread

    inner = sum((4.0 if i % 2 else 2.0) * density(i * width) for i in range(1, steps))
    return (inner + density(end)) * width / 3.0


def _formula(v, ctx):
    size, spread, cut = v["characteristic_diameter"], v["spread"], v["cut_diameter"]
    top = (cut / size) ** spread
    above = math.exp(-top)
    settled = above + _caught_below(top, spread)
    out = {
        "share_above": above,
        "efficiency": settled,
        "carried_share": 1.0 - settled,
        "median_diameter": size * math.log(2.0) ** (1.0 / spread),
        "fine_diameter": size * (-math.log(0.95)) ** (1.0 / spread),
        "coarse_diameter": size * math.log(20.0) ** (1.0 / spread),
    }
    if v["droplet_flow"] is not None:
        out["carryover"] = (1.0 - settled) * v["droplet_flow"]
        out["carryover_sharp"] = (1.0 - above) * v["droplet_flow"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Separation efficiency from the droplet size distribution",
        version="1.0.0",
        summary=(
            "Share of the entrained liquid that a separator catches when the droplets have many sizes, after the "
            "Rosin-Rammler distribution. For a sharp cut and for settling in a horizontal vessel, where part of "
            "the smaller droplets is caught too."
        ),
        keywords=(
            "droplet size distribution",
            "Rosin-Rammler",
            "separation efficiency",
            "liquid carryover separator",
            "cut diameter efficiency",
            "grade efficiency",
            "液滴粒径分布",
            "分离效率",
            "罗辛拉姆勒分布",
            "液滴夹带量",
            "粒级效率",
        ),
        inputs=(
            positive(
                "cut_diameter",
                "Smallest droplet that the separator catches completely, for example from mechanical/S-1005 or S-2101.",
                "um",
                "d_c",
            ),
            positive(
                "characteristic_diameter",
                "Characteristic size: 36.8 per cent of the liquid is in larger droplets.",
                "um",
                "d_r",
            ),
            Param(
                "spread",
                "Spread of the sizes, 0.2 to 10. A larger number means more even droplets.",
                unit="1",
                symbol="n",
                hard_min=0.2,
                hard_max=10.0,
            ),
            positive(
                "droplet_flow", "Liquid that arrives as droplets, for the carryover.", "kg/h", "W_d", required=False
            ),
        ),
        outputs=(
            Output("efficiency", "Share of the liquid caught by settling in a horizontal vessel.", "1", "E"),
            Output("share_above", "Share of the liquid in droplets above the cut.", "1", "R_c"),
            Output("carried_share", "Share that leaves with the gas.", "1", "x_c"),
            Output("carryover", "Liquid that leaves with the gas.", "kg/h", "W_c"),
            Output("carryover_sharp", "The same if only droplets above the cut are caught.", "kg/h", "W_s"),
            Output("median_diameter", "Half of the liquid is in larger droplets.", "um", "d_50"),
            Output("fine_diameter", "5 per cent of the liquid is in smaller droplets.", "um", "d_05"),
            Output("coarse_diameter", "5 per cent of the liquid is in larger droplets.", "um", "d_95"),
        ),
        formulas=(
            "R(d) = exp[−(d/d_r)^n], R_c = R(d_c)",
            "E = R_c + ∫ (d/d_c)² dF from 0 to d_c, F = 1 − R",
            "x_c = 1 − E, W_c = x_c·W_d, W_s = (1 − R_c)·W_d",
            "d_50 = d_r·(ln 2)^(1/n), d_05 = d_r·(−ln 0.95)^(1/n), d_95 = d_r·(ln 20)^(1/n)",
        ),
        assumptions=(
            (
                "Droplets below the cut start evenly over the height and fall by Stokes' law, so the share caught "
                "grows with the diameter squared."
            ),
            ("Droplets neither merge nor break up on their way."),
        ),
        limitations=(
            (
                "The size and the spread of the droplets are inputs. They depend on the inlet device and are "
                "known only from tests or from the supplier."
            ),
            ("In an upright vessel droplets below the cut are carried up; use the share above the cut there."),
            ("A mist eliminator has its own efficiency curve, see mechanical/S-2202."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/S-1005",
            "mechanical/S-2101",
            "mechanical/S-2202",
        ),
        formula=_formula,
    )
)
