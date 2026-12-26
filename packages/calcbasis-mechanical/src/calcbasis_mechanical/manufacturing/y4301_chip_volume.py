"""mechanical/Y-4301 — loose chip volume and chip conveyor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import VOLUME

CALC_ID = "mechanical/Y-4301"


def _formula(v, ctx):
    solid = 60.0 * v["removal_rate"] * v["cutting_share"] / 100.0  # cm³ per hour
    loose = v["bulk_ratio"] * solid / 1e6
    out = {
        "chip_mass": solid * v["density"] / 1000.0,
        "loose_volume": loose,
        "bulk_density": 1000.0 * v["density"] / v["bulk_ratio"],
    }
    if v["bin_volume"] is not None:
        out["bin_time"] = v["bin_volume"] / 1000.0 / loose
    if v["conveyor_width"] is not None and v["layer_height"] is not None:
        section = v["conveyor_width"] * v["layer_height"]  # mm²
        out["needed_speed"] = v["bulk_ratio"] * v["removal_rate"] / section
        if v["conveyor_speed"] is not None:
            out["conveyor_capacity"] = 6e-5 * section * v["conveyor_speed"]
            out["conveyor_use"] = 100.0 * out["needed_speed"] / v["conveyor_speed"]
            if out["conveyor_use"] > 100.0:
                ctx.warn("conveyor_overloaded", "The conveyor cannot carry the chips while the machine cuts.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Loose chip volume and chip conveyor",
        version="1.0.0",
        summary="Mass and loose volume of the chips from the metal removed and the bulk ratio, the time until a bin is full, and the speed or the load of a chip conveyor.",
        keywords=(
            "chip volume",
            "bulk ratio",
            "chip conveyor",
            "chip bin",
            "swarf",
            "切屑体积",
            "容屑系数",
            "排屑机",
            "切屑箱",
        ),
        inputs=(
            Param(
                "removal_rate",
                "Metal removed per minute of cutting.",
                unit="cm**3/min",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cutting_share",
                "Share of the time in the cut.",
                unit="percent",
                symbol="u",
                required=False,
                default=100.0,
                default_reason="cutting all the time",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "density", "Density of the metal.", unit="g/cm**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("bulk_ratio", "Loose volume over solid volume of the chips.", symbol="R", hard_min=1.0),
            Param(
                "bin_volume",
                "Volume of the bin.",
                unit="L",
                symbol="V_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "conveyor_width",
                "Useful width of the conveyor.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "layer_height",
                "Mean height of the chips on it.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "conveyor_speed",
                "Speed of the conveyor.",
                unit="m/min",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("chip_mass", "Mass of chips per hour.", "kg/hour", "m"),
            Output("loose_volume", "Loose volume per hour.", "m**3/hour", "V_h"),
            Output("bulk_density", "Bulk density of the chips.", "kg/m**3", "ρ_b"),
            Output("bin_time", "Time until the bin is full.", "hour", "t_b"),
            Output("needed_speed", "Least speed of the conveyor, while cutting.", "m/min", "v_n"),
            Output("conveyor_capacity", "Loose volume the conveyor can take per hour.", "m**3/hour", "V_c"),
            Output("conveyor_use", "Load of the conveyor while cutting.", "percent", "q"),
        ),
        formulas=(
            "m = Q·u·ρ",
            "V_h = R·Q·u, ρ_b = ρ/R",
            "t_b = V_b/V_h",
            "v_n = R·Q/(b·h), V_c = b·h·v",
        ),
        assumptions=("The bulk ratio is that of the chips as they fall, not pressed.",),
        limitations=(
            "The bulk ratio runs from a few for short chips to far more for long curls; weigh a full bucket to get it.",
            "Coolant carried out with the chips adds mass.",
        ),
        sources=(VOLUME,),
        related=(
            "mechanical/Y-1003",
            "mechanical/Y-2405",
        ),
        formula=_formula,
    )
)
