"""mechanical/Y-3306 — abrasive water jet: cutting depth and traverse speed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_JET, one_of

CALC_ID = "mechanical/Y-3306"


def _formula(v, ctx):
    jet = math.sqrt(2.0e6 * v["pressure"] / v["water_density"])
    bore = math.pi * (v["orifice_diameter"] / 1000.0) ** 2 / 4.0
    water = v["water_density"] * v["discharge_coefficient"] * bore * jet
    abrasive = v["abrasive_flow"] / 60.0
    loading = abrasive / water
    speed = v["mixing_factor"] * jet / (1.0 + loading)
    power = abrasive * speed**2 / 2.0
    # W / (J/mm³) = mm³/s
    rate = 60.0 * v["use_factor"] * power / v["specific_energy"]
    if loading > 1.0:
        ctx.warn("too_much_abrasive", "More abrasive than water by mass slows the jet so far that it cuts less.")
    if one_of(CALC_ID, v, ("traverse_speed", "thickness")) == "traverse_speed":
        result = {"depth": rate / (v["kerf_width"] * v["traverse_speed"])}
    else:
        result = {"traverse_speed": rate / (v["kerf_width"] * v["thickness"])}
    return {
        "loading": loading,
        "jet_speed": jet,
        "abrasive_speed": speed,
        "abrasive_power": power / 1000.0,
        "removal_rate": rate / 1000.0,
        **result,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Abrasive water jet: cutting depth and traverse speed",
        version="1.0.0",
        summary="Depth that an abrasive water jet cuts at a traverse speed, or the speed for a thickness, from the power of the abrasive and the energy to remove a volume of the material.",
        keywords=(
            "abrasive water jet",
            "AWJ",
            "depth of cut",
            "traverse speed",
            "磨料水射流",
            "水刀切割",
            "切割深度",
            "切割速度",
        ),
        inputs=(
            Param("pressure", "Water pressure.", unit="MPa", symbol="p", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "orifice_diameter",
                "Diameter of the orifice.",
                unit="mm",
                symbol="d_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_coefficient",
                "Real over ideal flow of water.",
                symbol="c_d",
                required=False,
                default=1.0,
                default_reason="no contraction",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "water_density",
                "Density of the water.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1000.0,
                default_reason="cold water",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "abrasive_flow",
                "Mass of abrasive per minute.",
                unit="kg/min",
                symbol="m_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mixing_factor",
                "Real over ideal speed of the abrasive after mixing.",
                symbol="η",
                required=False,
                default=1.0,
                default_reason="no loss",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "use_factor",
                "Share of the abrasive power that removes metal.",
                symbol="ξ",
                required=False,
                default=1.0,
                default_reason="included in the specific energy",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "specific_energy",
                "Energy of the abrasive per volume removed, from a test cut.",
                unit="J/mm**3",
                symbol="u",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "kerf_width",
                "Mean width of the kerf, about the bore of the focusing tube.",
                unit="mm",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "traverse_speed",
                "Speed of the head. Give this or thickness.",
                unit="mm/min",
                symbol="v_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Thickness to cut through. Give this or traverse_speed.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("loading", "Mass of abrasive over mass of water.", "1", "R"),
            Output("jet_speed", "Speed of the water jet before mixing.", "m/s", "v_j"),
            Output("abrasive_speed", "Speed of the mixed jet.", "m/s", "v_a"),
            Output("abrasive_power", "Power of the abrasive.", "kW", "P_a"),
            Output("removal_rate", "Volume removed per minute.", "cm**3/min", "Q"),
            Output("depth", "Depth cut at the traverse speed.", "mm", "h_t"),
            Output("traverse_speed", "Speed of the head for the thickness.", "mm/min", "v_f"),
        ),
        formulas=(
            "v_j = √(2·p/ρ), m_w = ρ·c_d·π·d_o²/4·v_j",
            "R = m_a/m_w, v_a = η·v_j/(1 + R)",
            "P_a = m_a·v_a²/2",
            "Q = ξ·P_a/u",
            "h_t = Q/(w·v_f)",
        ),
        assumptions=(
            "Water and abrasive leave the focusing tube at the same speed; the momentum of the water is shared.",
            "The kerf has the same mean width over its depth.",
        ),
        limitations=(
            "The specific energy decides the result. Find it from a test cut in the same material with similar settings.",
            "At the depth given the jet just gets through; a clean edge needs a much lower speed.",
            "The model overstates the gain from more abrasive near equal masses; in practice the best loading is lower.",
        ),
        sources=(NPTEL_JET,),
        related=(
            "mechanical/Y-3303",
            "mechanical/Y-3406",
        ),
        formula=_formula,
    )
)
