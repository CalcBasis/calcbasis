"""mechanical/Y-2406 — band sawing: chip, power and gullet."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ISCAR, KC1, MC, POWER, specific_force

CALC_ID = "mechanical/Y-2406"


def _formula(v, ctx):
    feed = 100.0 * v["cutting_rate"] / v["width"]
    thickness = feed * v["tooth_pitch"] / (1000.0 * v["band_speed"])
    teeth = v["width"] / v["tooth_pitch"]
    pressure = specific_force(v["unit_cutting_force"], v["thickness_exponent"], thickness, 0.0, v["force_factor"])
    force = pressure * v["kerf"] * thickness * teeth
    if teeth < 2.0:
        ctx.warn("few_teeth", "Less than two teeth are in the cut: they may catch and break. Take a finer blade.")
    out = {
        "feed_rate": feed,
        "chip_thickness": thickness,
        "teeth_in_cut": teeth,
        "force": force,
        "power": force * v["band_speed"] / 60000.0,
    }
    if v["gullet_area"] is not None:
        out["gullet_ratio"] = v["gullet_area"] / (thickness * v["width"])
        if out["gullet_ratio"] < 1.0:
            ctx.warn("gullet_full", "The chip does not fit into the gullet: feed slower or take a coarser blade.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Band sawing: chip, power and gullet",
        version="1.0.0",
        summary="Chip thickness per tooth, teeth in the cut, cutting force and power of a band saw from the cutting rate, the kerf and the specific cutting force, with the filling of the gullets.",
        keywords=(
            "band saw",
            "sawing power",
            "chip load",
            "gullet",
            "teeth in cut",
            "带锯",
            "锯切功率",
            "容屑槽",
            "每齿切削量",
        ),
        inputs=(
            Param(
                "cutting_rate",
                "Area sawn per minute.",
                unit="cm**2/min",
                symbol="A_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the stock along the blade.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "band_speed", "Speed of the band.", unit="m/min", symbol="v_c", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("tooth_pitch", "Pitch of the teeth.", unit="mm", symbol="p", hard_min=0.0, hard_min_exclusive=True),
            Param("kerf", "Width of the kerf.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            KC1,
            MC,
            Param(
                "force_factor",
                "Factor on the force for a worn blade.",
                symbol="K",
                required=False,
                default=1.0,
                default_reason="sharp blade",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gullet_area",
                "Section of the space between two teeth.",
                unit="mm**2",
                symbol="A_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("feed_rate", "Feed rate of the band into the stock.", "mm/min", "v_f"),
            Output("chip_thickness", "Chip thickness per tooth.", "mm", "h"),
            Output("teeth_in_cut", "Teeth in the cut.", "1", "z_e"),
            Output("force", "Force along the band.", "N", "F_c"),
            Output("power", "Cutting power.", "kW", "P_c"),
            Output("gullet_ratio", "Space over the solid chip in the gullet.", "1", "q_g"),
        ),
        formulas=(
            "v_f = A_r/b",
            "h = v_f·p/v_c",
            "z_e = b/p",
            "F_c = K·k_c1·h^(−m_c)·s·h·z_e, P_c = F_c·v_c",
            "q_g = A_g/(h·b)",
        ),
        assumptions=("Every tooth cuts the full kerf and the same thickness.",),
        limitations=(
            "Sets of teeth that share the kerf cut thicker and narrower chips.",
            "A curled chip needs several times its solid section in the gullet.",
        ),
        sources=(
            ISCAR,
            POWER,
        ),
        related=(
            "mechanical/Y-2405",
            "mechanical/Y-1201",
            "mechanical/Y-1205",
        ),
        formula=_formula,
    )
)
