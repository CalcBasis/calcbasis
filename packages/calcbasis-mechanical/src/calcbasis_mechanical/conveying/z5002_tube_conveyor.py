"""mechanical/Z-5002 — capacity and belt width of a pipe conveyor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TUBE_BELT, bisect

CALC_ID = "mechanical/Z-5002"


def _formula(v, ctx):
    bore, share = v["inner_diameter"] / 1000.0, v["filling"]
    area = share * math.pi * bore**2 / 4.0
    volume = area * v["speed"]
    arc = (
        2.0 * math.pi if share >= 1.0 else bisect(lambda x: x - math.sin(x) - 2.0 * math.pi * share, 0.0, 2.0 * math.pi)
    )
    out = {
        "area": area,
        "volume_flow": 3600.0 * volume,
        "mass_flow": 3.6 * volume * v["bulk_density"],
        "load_per_length": area * v["bulk_density"],
        "belt_width": math.pi * (v["inner_diameter"] + v["belt_thickness"]) + v["lap"],
        "outer_diameter": v["inner_diameter"] + 2.0 * v["belt_thickness"],
        "fill_depth": v["inner_diameter"] * (1.0 - math.cos(arc / 2.0)) / 2.0,
    }
    if v["wanted_flow"] is not None:
        out["needed_diameter"] = v["inner_diameter"] * math.sqrt(v["wanted_flow"] / out["mass_flow"])
        if out["mass_flow"] < v["wanted_flow"] * (1.0 - 1e-9):
            ctx.warn("too_small", "The tube does not carry the wanted flow.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Capacity and belt width of a pipe conveyor",
        version="1.0.0",
        summary="Flow of a belt that is closed to a tube, from inner diameter, filling and speed, with the width of belt that the tube and its lap need, the filling depth, and the diameter for a wanted flow.",
        keywords=(
            "pipe conveyor",
            "tube conveyor",
            "belt lap",
            "filling ratio",
            "pipe diameter",
            "圆管带式输送机",
            "管状带式输送机",
            "管带机",
            "管径",
            "搭接",
        ),
        inputs=(
            Param(
                "inner_diameter",
                "Inner diameter of the closed tube.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "filling",
                "Share of the cross section that is filled.",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("speed", "Belt speed.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bulk_density",
                "Bulk density of the material.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_thickness", "Thickness of the belt.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("lap", "Lap of the belt edges, measured along the belt.", unit="mm", symbol="l_o", hard_min=0.0),
            Param(
                "wanted_flow",
                "Flow that the conveyor must carry.",
                unit="t/h",
                symbol="Q_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("area", "Cross section of the material.", "m**2", "A"),
            Output("volume_flow", "Volume carried.", "m**3/h", "Q_V"),
            Output("mass_flow", "Mass carried.", "t/h", "Q"),
            Output("load_per_length", "Material per length.", "kg/m", "q_G"),
            Output("belt_width", "Width of the flat belt.", "mm", "B"),
            Output("outer_diameter", "Outer diameter beside the lap.", "mm", "d_a"),
            Output("fill_depth", "Depth of the material.", "mm", "h"),
            Output("needed_diameter", "Inner diameter for the wanted flow at the same filling and speed.", "mm", "d_n"),
        ),
        formulas=(
            "A = φ·π·d²/4, Q = 3.6·A·v·ρ",
            "B = π·(d + t) + l_o",
            "φ = (θ − sin θ)/(2·π), h = d·(1 − cos(θ/2))/2",
        ),
        assumptions=(
            "The closed belt is a circle; the lap lies outside of it.",
            "The belt is bent about its middle, so its width is measured there.",
        ),
        limitations=(
            "The filling that is safe depends on lump size and evenness of the feed. Ask the maker, and leave room for lumps.",
            "Real tubes are held by six rollers and are slightly hexagonal.",
        ),
        sources=(TUBE_BELT,),
        related=(
            "mechanical/Z-1101",
            "mechanical/Z-2006",
            "mechanical/Z-2007",
        ),
        formula=_formula,
    )
)
