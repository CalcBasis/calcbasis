"""mechanical/Y-7402 — build time of a powder bed machine."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import LAYERS, many, need

CALC_ID = "mechanical/Y-7402"


def _formula(v, ctx):
    layer = v["layer_thickness"] / 1000.0
    layers = many(CALC_ID, v["build_height"] / layer, "layers")
    solid = 1000.0 * v["parts"] * (v["part_volume"] + v["support_volume"])  # mm³
    rate = v["lasers"] * v["scan_speed"] * v["hatch_distance"] / 1000.0 * layer
    scan = solid / rate * (1.0 + v["jump_share"] / 100.0)
    contour = 0.0
    if v["contour_surface"] > 0.0:
        need(CALC_ID, v, ("contour_speed",), "a contour")
        path = 100.0 * v["parts"] * v["contour_surface"] / layer * v["contour_passes"]
        contour = path / (v["lasers"] * v["contour_speed"])
    change = layers * v["layer_change"]
    total = (scan + contour + change) / 3600.0 + v["fixed_time"]
    if change > 0.5 * 3600.0 * total:
        ctx.warn(
            "mostly_layer_change", "More than half of the time goes into layer changes: fill the plate with more parts."
        )
    return {
        "build_time": total,
        "layer_count": layers,
        "scan_time": scan / 3600.0,
        "contour_time": contour / 3600.0,
        "change_time": change / 3600.0,
        "time_per_part": total / v["parts"],
        "mean_rate": v["parts"] * v["part_volume"] / total,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Build time of a powder bed machine",
        version="1.0.0",
        summary="Time of a build from layers, scanned volume, contours, layer changes and fixed times, with the share of each and the time per part.",
        keywords=(
            "build time",
            "additive manufacturing",
            "recoating time",
            "layers",
            "printing time",
            "打印时间",
            "铺粉时间",
            "层数",
            "增材制造",
        ),
        inputs=(
            Param(
                "build_height",
                "Height of the highest part with its supports.",
                unit="mm",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "layer_thickness", "Thickness of a layer.", unit="um", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "part_volume", "Volume of one part.", unit="cm**3", symbol="V_p", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("parts", "Parts in the build.", symbol="n_p", hard_min=1.0, whole=True),
            Param(
                "support_volume",
                "Solid volume of all supports of one part.",
                unit="cm**3",
                symbol="V_s",
                required=False,
                default=0.0,
                default_reason="no supports",
                hard_min=0.0,
            ),
            Param(
                "scan_speed",
                "Speed of the hatch lines.",
                unit="mm/s",
                symbol="v_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hatch_distance",
                "Distance of the hatch lines.",
                unit="um",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lasers",
                "Lasers that work at the same time.",
                symbol="n_l",
                required=False,
                default=1,
                default_reason="one laser",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "jump_share",
                "Extra time for jumps and turns, over scan time.",
                unit="percent",
                symbol="j",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "contour_surface",
                "Surface of one part that gets a contour.",
                unit="cm**2",
                symbol="A_c",
                required=False,
                default=0.0,
                default_reason="no contour",
                hard_min=0.0,
            ),
            Param(
                "contour_speed",
                "Speed on the contour.",
                unit="mm/s",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "contour_passes",
                "Contour lines per layer.",
                symbol="n_c",
                required=False,
                default=1,
                default_reason="one contour",
                hard_min=1.0,
                whole=True,
            ),
            Param("layer_change", "Time to lower the bed and spread powder.", unit="s", symbol="t_r", hard_min=0.0),
            Param(
                "fixed_time",
                "Time to heat up, flush with gas and cool down.",
                unit="hour",
                symbol="t_0",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("build_time", "Time of the build.", "hour", "T"),
            Output("layer_count", "Number of layers.", "1", "N"),
            Output("scan_time", "Time of hatching with jumps.", "hour", "T_h"),
            Output("contour_time", "Time of the contours.", "hour", "T_c"),
            Output("change_time", "Time of all layer changes.", "hour", "T_r"),
            Output("time_per_part", "Build time per part.", "hour", "T_1"),
            Output("mean_rate", "Volume of the parts per hour of the build.", "cm**3/hour", "B_m"),
        ),
        formulas=(
            "N = ⌈H/t⌉, T_r = N·t_r",
            "T_h = n_p·(V_p + V_s)·(1 + j)/(n_l·v_h·h·t)",
            "T_c = n_p·n_c·A_c/(n_l·v_c·t)",
            "T = T_h + T_c + T_r + t_0",
        ),
        assumptions=(
            "All lasers are busy all the time and share the work evenly.",
            "The contour surface stands nearly upright, so its length in a layer is surface over height.",
        ),
        limitations=(
            "Many machines wait for a shortest time per layer, which is not counted.",
            "Skin and core settings with different layers need separate runs.",
            "The software of the machine gives a better value once the build is prepared.",
        ),
        sources=(LAYERS,),
        related=(
            "mechanical/Y-7401",
            "mechanical/Y-7403",
            "mechanical/Y-7405",
        ),
        formula=_formula,
    )
)
