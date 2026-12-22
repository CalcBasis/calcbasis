"""mechanical/M-8204 — filling of an O-ring groove after swelling and heating."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import bisect

CALC_ID = "mechanical/M-8204"
VOLUME = Source(
    title="Volume balance of an O-ring in its groove",
    license_status="own_derivation",
    note="Rubber keeps its volume when it is stretched or pressed. The volume grows only by swelling and by heat. The cord of a stretched ring "
    "gets thinner so that cross-section times length stays the same, and the groove grows with the metal.",
)


def _formula(v, ctx):
    cord, inside = v["cord_diameter"], v["ring_inside_diameter"]
    depth, width, wall = v["gland_depth"], v["groove_width"], v["groove_diameter"]
    piston = v["seal_type"] == "piston"
    side = 1.0 if piston else -1.0
    middle = wall + side * depth
    if middle <= depth:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the groove does not fit on this diameter.",
            hint="groove_diameter is the diameter of the groove bottom.",
        )
    volume = math.pi**2 / 4.0 * cord**2 * (inside + cord)

    def misfit(c: float) -> float:
        return math.pi**2 / 4.0 * c**2 * (wall + side * c) - volume

    top = 0.6 * wall if not piston else 10.0 * cord + wall
    if misfit(top) < 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the ring is far too large for the groove.",
            hint="Check ring_inside_diameter and groove_diameter.",
        )
    fitted = bisect(misfit, 1e-6 * cord, top)
    room = math.pi * width * depth * middle
    grow = (1.0 + v["volume_swell"] / 100.0) * (1.0 + v["rubber_expansion"] / 1e6 * v["temperature_change"]) ** 3
    metal = (1.0 + v["metal_expansion"] / 1e6 * v["temperature_change"]) ** 3
    if grow <= 0.0 or metal <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the ring would vanish.", hint="Check volume_swell and temperature_change."
        )
    cold, hot = volume / room, volume * grow / (room * metal)
    later, deep = fitted * grow ** (1.0 / 3.0), depth * metal ** (1.0 / 3.0)
    out = {
        "fill_working": 100.0 * hot,
        "fill_assembled": 100.0 * cold,
        "squeeze_assembled": 100.0 * (1.0 - depth / fitted),
        "squeeze_working": 100.0 * (1.0 - deep / later),
        "stretch": 100.0 * ((wall + side * fitted) / (inside + cord) - 1.0),
        "fitted_cord": fitted,
        "ring_volume": volume,
        "groove_volume": room,
        "swell_to_full": 100.0 * (metal / cold / (grow / (1.0 + v["volume_swell"] / 100.0)) - 1.0),
        "width_for_fill": width * 100.0 * hot / v["highest_fill"],
    }
    if hot >= 1.0:
        ctx.warn(
            "groove_overfilled",
            "The ring needs more room than the groove has. It is squeezed out or lifts the parts apart.",
        )
    elif hot > v["highest_fill"] / 100.0 * (1.0 + 1e-9):
        ctx.warn("fill_too_high", "The groove is fuller than wanted after swelling and heating. Make it wider.")
    if min(out["squeeze_assembled"], out["squeeze_working"]) <= 0.0:
        ctx.warn("no_squeeze", "The cord is thinner than the gland is deep. The ring does not seal.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="O-ring groove fill with swelling and heat",
        version="1.0.0",
        summary="How full an O-ring groove is after assembly and after swelling and heating, with the squeeze and the stretch of the ring "
        "and the groove width for a wanted fill.",
        keywords=(
            "O-ring groove fill",
            "gland fill",
            "O-ring swell",
            "O-ring thermal expansion",
            "O-ring squeeze",
            "O-ring stretch",
            "O 形圈填充率",
            "密封圈溶胀",
            "沟槽填充率",
            "O 形圈压缩率",
            "橡胶热膨胀",
        ),
        inputs=(
            positive("ring_inside_diameter", "Inside diameter of the free ring.", "mm", "d_1"),
            positive("cord_diameter", "Cord diameter of the free ring.", "mm", "d_2"),
            Param(
                "seal_type",
                "piston: groove in the inner part, ring stretched over it; rod: groove in the outer part.",
                kind="choice",
                choices=("piston", "rod"),
                default="piston",
                default_reason="groove turned into a shaft or piston",
            ),
            positive("groove_diameter", "Diameter of the groove bottom.", "mm", "d_3"),
            positive("gland_depth", "Depth from the groove bottom to the sealed surface, with the gap.", "mm", "t"),
            positive("groove_width", "Width of the groove.", "mm", "b"),
            Param(
                "volume_swell",
                "Growth of the rubber volume in the fluid, from the data of the ring maker; negative for shrinking.",
                unit="percent",
                symbol="q",
                default=0.0,
                default_reason="fluid does not attack the rubber",
                hard_min=-50.0,
                hard_max=300.0,
            ),
            Param(
                "temperature_change",
                "Working temperature less temperature at assembly.",
                unit="delta_degC",
                symbol="Δt",
                default=0.0,
                default_reason="assembly temperature",
            ),
            Param(
                "rubber_expansion",
                "Linear thermal expansion of the rubber, from the data of the ring maker. Needed with temperature_change.",
                unit="1/MK",
                symbol="α_R",
                default=0.0,
                default_reason="only used with a temperature change",
                hard_min=0.0,
            ),
            Param(
                "metal_expansion",
                "Linear thermal expansion of the metal; 12 for steel.",
                unit="1/MK",
                symbol="α_M",
                default=0.0,
                default_reason="small against the rubber",
                hard_min=0.0,
            ),
            Param(
                "highest_fill",
                "Highest fill in service that you want.",
                unit="percent",
                symbol="f_max",
                default=100.0,
                default_reason="the groove is just full",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("fill_working", "Ring volume over groove volume after swelling and heating.", "percent", "f_1"),
            Output("fill_assembled", "Ring volume over groove volume after assembly.", "percent", "f_0"),
            Output("squeeze_working", "Squeeze of the cord after swelling and heating.", "percent", "C_1"),
            Output("squeeze_assembled", "Squeeze of the cord after assembly.", "percent", "C_0"),
            Output(
                "stretch",
                "Growth of the ring length on the groove; negative if the ring is pressed together.",
                "percent",
                "ε",
            ),
            Output("fitted_cord", "Cord diameter of the ring laid in the groove, before it is squeezed.", "mm", "d_20"),
            Output(
                "swell_to_full", "Swelling at which the groove is full at the working temperature.", "percent", "q_max"
            ),
            Output("width_for_fill", "Groove width for the wanted fill.", "mm", "b_req"),
            Output("ring_volume", "Volume of the free ring.", "mm**3", "V_R"),
            Output("groove_volume", "Volume of the groove up to the sealed surface.", "mm**3", "V_N"),
        ),
        formulas=(
            "V_R = π²·d_2²·(d_1 + d_2)/4, V_N = π·b·t·(d_3 ± t)",
            "d_20²·(d_3 ± d_20) = d_2²·(d_1 + d_2), ε = (d_3 ± d_20)/(d_1 + d_2) − 1",
            "g = (1 + q)·(1 + α_R·Δt)³, m = (1 + α_M·Δt)³",
            "f_0 = V_R/V_N, f_1 = f_0·g/m, b_req = b·f_1/f_max",
            "C_0 = 1 − t/d_20, C_1 = 1 − t·m^(1/3)/(d_20·g^(1/3))",
            "q_max = m/(f_0·(1 + α_R·Δt)³) − 1",
        ),
        assumptions=(
            "The upper sign is for a piston seal, the lower one for a rod seal.",
            "The rubber keeps its volume under pressure and swells evenly in all directions.",
            "The groove has straight walls; its corner radii are left out.",
        ),
        limitations=(
            "Allowable squeeze and stretch depend on ring size and use; take them from ISO 3601-2 or the ring maker.",
            "Rubber swells slowly, and less when it is squeezed; the test value is an upper limit.",
            "Tolerances are not counted. Repeat the calculation with the largest cord and the smallest groove.",
        ),
        sources=(VOLUME,),
        related=("mechanical/M-1014", "mechanical/M-8208"),
        formula=_formula,
    )
)
