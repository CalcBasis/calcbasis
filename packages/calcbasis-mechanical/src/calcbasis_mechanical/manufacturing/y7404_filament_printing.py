"""mechanical/Y-7404 — filament printing: flow, feed and print time."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BEAD, round_area, scope_error

CALC_ID = "mechanical/Y-7404"


def _formula(v, ctx):
    width, height = v["bead_width"], v["layer_height"]
    if height > width:
        raise scope_error(CALC_ID, "the bead is higher than wide.", "Use a thinner layer or a wider bead.")
    area = (width - height) * height + round_area(height)
    speed, limit = v["print_speed"], 0.0
    if v["largest_flow"] is not None:
        limit = v["largest_flow"] / area
        if speed > limit * (1.0 + 1e-12):
            ctx.warn(
                "hot_end_too_slow", "The hot end cannot melt this flow; time and feed are for the speed it reaches."
            )
            speed = limit
    flow = area * speed
    volume = v["shell_volume"] + v["infill"] / 100.0 * v["inner_volume"]
    filament = round_area(v["filament_diameter"])
    return {
        "flow": flow,
        "filament_feed": flow / filament,
        "bead_area": area,
        "speed_limit": limit,
        "print_time": 1000.0 * volume / flow * (1.0 + v["travel_share"] / 100.0) / 3600.0,
        "filament_length": volume / filament,
        "mass": volume * v["density"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Filament printing: flow, feed and print time",
        version="1.0.0",
        summary="Melt flow and filament feed for a bead of given width and layer height, the largest speed for the hot end, and time, filament length and mass of a part with walls and infill.",
        keywords=(
            "FDM",
            "fused filament",
            "volumetric flow",
            "print time",
            "infill",
            "extrusion width",
            "熔丝沉积",
            "挤出流量",
            "线宽",
            "填充率",
            "打印时间",
        ),
        inputs=(
            Param(
                "bead_width", "Width of the printed bead.", unit="mm", symbol="w", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("layer_height", "Height of a layer.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "print_speed",
                "Speed of the nozzle while printing.",
                unit="mm/s",
                symbol="v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "filament_diameter",
                "Diameter of the filament.",
                unit="mm",
                symbol="d_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "largest_flow",
                "Largest flow the hot end can melt.",
                unit="mm**3/s",
                symbol="Q_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shell_volume", "Volume printed solid: walls, top and bottom.", unit="cm**3", symbol="V_w", hard_min=0.0
            ),
            Param(
                "inner_volume",
                "Volume of the inside that gets infill.",
                unit="cm**3",
                symbol="V_i",
                required=False,
                default=0.0,
                default_reason="solid part",
                hard_min=0.0,
            ),
            Param(
                "infill",
                "Share of the inside that is filled.",
                unit="percent",
                symbol="x",
                required=False,
                default=0.0,
                default_reason="empty inside",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "travel_share",
                "Extra time for travel and corners, over print time.",
                unit="percent",
                symbol="j",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "density", "Density of the filament.", unit="g/cm**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
        ),
        outputs=(
            Output("flow", "Flow of melt.", "mm**3/s", "Q"),
            Output("filament_feed", "Speed of the filament.", "mm/s", "v_f"),
            Output("bead_area", "Section of a bead with round sides.", "mm**2", "A_b"),
            Output("speed_limit", "Largest speed for the hot end; zero without a largest flow.", "mm/s", "v_max"),
            Output("print_time", "Time to print.", "hour", "T"),
            Output("filament_length", "Length of filament.", "m", "l_f"),
            Output("mass", "Mass of the part.", "g", "m"),
        ),
        formulas=(
            "A_b = (w − h)·h + π·h²/4, Q = A_b·v",
            "v_f = 4·Q/(π·d_f²)",
            "V = V_w + x·V_i, T = V/Q·(1 + j)",
        ),
        assumptions=(
            "The bead has flat top and bottom and half-round sides.",
            "The plastic has the same density in the filament and in the part.",
        ),
        limitations=(
            "Slicers differ in the shape they assume for the bead; a rectangle needs a little more flow.",
            "On small parts the acceleration of the machine governs the time.",
            "Supports, brim and purge are not included; add them to the solid volume.",
        ),
        sources=(BEAD,),
        related=(
            "mechanical/Y-7403",
            "mechanical/Y-7204",
        ),
        formula=_formula,
    )
)
