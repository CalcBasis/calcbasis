"""mechanical/R-2305 — Hanger bars for loads at the bottom of a deep beam (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    SCOPE,
    gb50010,
    stirrup_strength,
)

CALC_ID = "mechanical/R-2305"


def _formula(v, ctx):
    strength = 0.8 * stirrup_strength(v["steel"])
    one = v["legs"] * math.pi * v["bar_diameter"] ** 2 / 4.0
    if v["load_type"] == "line":
        if v["line_load"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: load_type line needs line_load.",
                hint="Design load per metre that acts at the bottom of the beam.",
            )
        steel = v["line_load"] / strength
        return {"steel_per_metre": 1000.0 * steel, "spacing": min(one / steel, 200.0), "design_stress": strength}
    if v["load"] is None or v["carried_width"] is None or v["carried_height"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: load_type point needs load, carried_width and carried_height.",
            hint="These are the force and the section of the beam that is carried.",
        )
    wide, deep, below = v["carried_width"], v["carried_height"], v["depth_below"]
    slope = math.sin(math.radians(60.0)) if v["hanger"] == "inclined" else 1.0
    need = v["load"] * 1000.0 / (strength * slope)
    count = math.ceil(need / one * (1.0 - 1e-9))
    result = {"needed_steel": need, "hanger_count": float(count), "design_stress": strength}
    if v["hanger"] == "upright":
        zone = wide + (deep if below <= deep / 2.0 else 2.0 * below)
        result["zone_length"] = zone
        # as many on one side of the carried beam as on the other
        side = math.ceil(count / 2.0)
        result["hanger_distance"] = (zone - wide) / 2.0 / side
        if result["hanger_distance"] < 50.0:
            ctx.warn("hangers_too_close", "The hangers stand closer than 50 mm. Use thicker bars or more legs.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Hanger bars for loads at the bottom of a deep beam (GB/T 50010)",
        version="1.0.0",
        summary="Hanger bars of a deep concrete beam that carries a floor or another beam at its lower part, and the length over which they stand, to GB/T 50010, G.0.11.",
        keywords=(
            "deep beam",
            "hanger bars",
            "suspended load",
            "load at the bottom",
            "secondary beam",
            "GB 50010",
            "深梁",
            "附加吊筋",
            "下部荷载",
            "吊筋分布长度",
            "悬吊荷载",
        ),
        inputs=(
            Param(
                "load_type",
                "point: another beam that is carried. line: a floor along the whole bottom edge.",
                kind="choice",
                choices=("point", "line"),
            ),
            positive("load", "Design force of the carried beam.", "kN", "F", False),
            positive("line_load", "Design load along the bottom edge.", "kN/m", "q", False),
            positive("carried_width", "Width of the carried beam.", "mm", "b_b", False),
            positive("carried_height", "Height of the carried beam.", "mm", "h_b", False),
            zero(
                "depth_below",
                "Height from the bottom of the deep beam to the bottom of the carried beam.",
                "mm",
                "h_1",
                "both beams end at the same level",
            ),
            Param(
                "hanger",
                "upright: closed vertical bars. inclined: bars bent up at 60°, for point loads.",
                kind="choice",
                choices=("upright", "inclined"),
                default="upright",
                default_reason="the usual form",
            ),
            Param(
                "steel",
                "Grade of the hanger bars. At most 360 MPa count.",
                kind="choice",
                choices=("HPB300", "HRB400", "HRB500"),
                default="HRB400",
                default_reason="the usual grade",
            ),
            positive("bar_diameter", "Diameter of the hanger bars.", "mm", "d"),
            Param(
                "legs",
                "Legs of one hanger. An inclined bar has two.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
                default=2,
                default_reason="one closed hanger",
            ),
        ),
        outputs=(
            Output("needed_steel", "Area of all hanger legs for a point load.", "mm**2", "A_sv"),
            Output("hanger_count", "Number of hangers.", "1", "n_h"),
            Output("zone_length", "Length over which the upright hangers stand.", "mm", "s"),
            Output("hanger_distance", "Distance between hangers beside the carried beam.", "mm", "s_1"),
            Output("steel_per_metre", "Area of the hanger legs per metre for a line load.", "mm**2/m", "a_s"),
            Output("spacing", "Largest spacing for a line load.", "mm", "s_q"),
            Output("design_stress", "Stress that counts for the hangers.", "MPa", "σ_h"),
        ),
        formulas=(
            "σ_h = 0.8·f_yv, f_yv ≤ 360 MPa",
            "point: A_sv = F/(σ_h·sin(α)), α = 90° upright, 60° inclined",
            "h_1 ≤ h_b/2: s = b_b + h_b",
            "h_1 > h_b/2: s = b_b + 2·h_1",
            "n_h = A_sv/(n·π·d²/4), rounded up",
            "s_1 = (s − b_b)/2/(n_h/2), n_h/2 rounded up",
            "line: a_s = q/σ_h, s_q = (n·π·d²/4)/a_s ≤ 200 mm",
        ),
        assumptions=(
            "The hangers carry the whole load. The factor 0.8 keeps their stress low, so that cracks stay narrow.",
        ),
        limitations=(
            SCOPE,
            "Needed for loads in the lower three quarters of the height. A load in the top quarter needs no hangers.",
            "Upright hangers stand at both faces, reach from the bottom to the top and are closed at both ends.",
            "Check the pressure on the concrete at the supports and under point loads with C-1408 (G.0.6).",
        ),
        sources=(
            gb50010("G.0.11", "Hangers of deep beams."),
            gb50010("9.2.11", "Area of hangers."),
            gb50010("G.0.6", "Local pressure at supports."),
        ),
        related=(
            "mechanical/R-2107",
            "mechanical/R-2304",
            "mechanical/C-1408",
        ),
        formula=_formula,
    )
)
