"""mechanical/N-6111 — air flow of a thermal plume."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import FLOW_ELEMENTS, missing, scope_error
from ._smoke import AIR

CALC_ID = "mechanical/N-6111"


RATE = {"free": 0.006, "wall": 0.0032, "corner": 0.002}


def _formula(v, ctx):
    width, origin = v["source_width"], v["virtual_origin"]
    if (width is None) == (origin is None):
        if width is None:
            raise missing(CALC_ID, "the virtual origin is missing.", "Give source_width or virtual_origin.")
        raise scope_error(CALC_ID, "the width and the virtual origin are both given.", "Give one of them.")
    if origin is None:
        origin = 2.0 * width
        if v["height"] < 2.0 * width:
            ctx.warn("near_the_source", "Less than 2 widths above the source the equation is not reliable.")
    path, heat = v["height"] + origin, v["convective_heat"]
    if path <= 0.0:
        raise scope_error(CALC_ID, "the height is at the virtual origin.", "Take a point higher up.")
    flow = 3600.0 * RATE[v["place"]] * (v["sources"] * heat) ** (1 / 3) * path ** (5 / 3)
    excess = 3.6 * v["sources"] * heat / (v["air_density"] * 1.01 * flow)
    if excess > 200.0:
        raise scope_error(
            CALC_ID,
            f"the plume would be {excess:.0f} K warmer than the room.",
            "The equation holds for warm objects, not for fires or points close to the source.",
        )
    out = {"flow": flow, "excess_temperature": excess, "origin": origin}
    if v["gradient"] is not None:
        if v["place"] != "free" or v["sources"] > 1.0:
            raise scope_error(CALC_ID, "the height is known for one free source only.", "Leave out the gradient.")
        scale = heat**0.25 * v["gradient"] ** (-3 / 8)
        if 0.74 * scale <= origin:
            raise scope_error(CALC_ID, "the plume would not rise above its source.", "Check the gradient.")
        out["neutral_height"], out["greatest_height"] = 0.74 * scale - origin, 0.98 * scale - origin
        if v["height"] > out["neutral_height"]:
            ctx.warn("above_the_plume", "The plume has spread below this height, so the flow does not hold here.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal plume above a warm object: air flow and height",
        version="1.0.0",
        summary=(
            "Air that rises above a person, a machine or another warm object at a height, standing free, at a "
            "wall, in a corner or among others, how much warmer it is than the room, and the height at which it "
            "stops when the air above is warmer."
        ),
        keywords=(
            "thermal plume",
            "convective flow above a heat source",
            "plume in a corner",
            "plume at a wall",
            "merged plumes",
            "temperature gradient",
            "plume height",
            "热羽流",
            "热源上升气流",
            "靠墙热源",
            "羽流流量",
            "温度梯度",
        ),
        inputs=(
            Param(
                "place",
                "Place of the source: free, at a wall or in a corner.",
                kind="choice",
                choices=("free", "wall", "corner"),
                default="free",
                default_reason="away from walls",
            ),
            Param(
                "convective_heat",
                "Heat that one source gives to the air.",
                unit="W",
                symbol="Φ_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("height", "Height above the top of the source.", unit="m", symbol="y", hard_min=0.0),
            Param(
                "source_width",
                "Width or hydraulic diameter of the source; its virtual origin is taken 2 widths below the top.",
                unit="m",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "virtual_origin",
                "Virtual origin below the top of the source, instead of the width.",
                unit="m",
                symbol="y_0",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "sources",
                "Number of equal sources so close together that their plumes merge.",
                symbol="N",
                hard_min=1.0,
                hard_max=1000.0,
                whole=True,
                default=1.0,
                default_reason="one source",
            ),
            Param(
                "gradient",
                "Rise of the room temperature with height.",
                unit="K/m",
                symbol="g_t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
                required=False,
            ),
            AIR,
        ),
        outputs=(
            Output("flow", "Air in the plume at the height.", "m**3/h", "V_y"),
            Output("excess_temperature", "Mean temperature of the plume above the room.", "delta_degC", "Δt_m"),
            Output("origin", "Virtual origin below the top.", "m", "y_v"),
            Output("neutral_height", "Height at which the plume is no warmer than the room and spreads.", "m", "y_t"),
            Output("greatest_height", "Greatest height that the plume reaches.", "m", "y_m"),
        ),
        formulas=(
            "y_v = y_0, or 2·d",
            "V_y = 3600·C·N^(1/3)·Φ_k^(1/3)·(y + y_v)^(5/3), C = 0.006 free, 0.0032 at a wall, 0.002 in a corner",
            "Δt_m = 3.6·N·Φ_k/(ρ·c_p·V_y), c_p = 1.01 kJ/(kg·K)",
            "y_t = 0.74·Φ_k^(1/4)·g_t^(−3/8) − y_v",
            "y_m = 0.98·Φ_k^(1/4)·g_t^(−3/8) − y_v",
        ),
        assumptions=(
            "Φ_k is in W, lengths are in m and g_t in K/m.",
            "The source is compact, such as a person or a machine. The room is otherwise still.",
            (
                "The flow does not count the effect of the temperature gradient, which is small below the neutral "
                "height."
            ),
        ),
        limitations=(
            (
                "The factors come from tests by different authors; the one for a free plume is about 20 % higher than "
                "those at walls would suggest."
            ),
            "The plume equation is valid from a height of 2 to 3 widths above the source.",
            "The two heights hold for one free source.",
            "The virtual origin is uncertain, and with it the flow close to the source.",
        ),
        sources=(FLOW_ELEMENTS,),
        related=(
            "mechanical/N-6107",
            "mechanical/N-4007",
        ),
        formula=_formula,
    )
)
