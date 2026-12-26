"""mechanical/J-4007 — seismic shear of a wall with reinforced mortar faces (JGJ 13)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SEISMIC_FACTOR, SEISMIC_SCOPE, SEISMIC_SHEAR, WALL_DUTY, gb55002, jgj13

CALC_ID = "mechanical/J-4007"


def _formula(v, ctx):
    sides, factor = float(v["faces"]), SEISMIC_FACTOR[v["duty"]]
    masonry = v["seismic_strength"] * v["length"] * v["thickness"] / 1000.0
    mortar = 0.029 * v["stress_factor"] * v["mortar_strength"] * sides * v["face_thickness"] * v["length"] / 1000.0
    one = sides * math.pi * v["bar_diameter"] ** 2 / 4.0
    bars = 0.24 * v["bar_strength"] * one * v["length"] / v["bar_spacing"] / 1000.0
    out = {
        "capacity": (0.5 * masonry + mortar + bars) / factor,
        "masonry_part": 0.5 * masonry / factor,
        "mortar_part": mortar / factor,
        "bar_part": bars / factor,
        "plain_capacity": masonry / factor,
        "seismic_factor": factor,
    }
    out["utilization"] = v["shear_force"] / out["capacity"]
    if out["utilization"] > 1.0 + 1e-9:
        ctx.warn("overloaded", "The wall carries less than the design shear force.")
    if out["capacity"] < out["plain_capacity"]:
        ctx.warn(
            "no_gain",
            "The faces give less than the half of the masonry that this equation leaves out. Compare with mechanical/J-4005.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic shear of a wall with reinforced mortar faces (JGJ 13)",
        version="1.0.0",
        summary="Seismic shear resistance of a masonry wall that is built with bar mesh and cement mortar on one or both faces.",
        keywords=(
            "reinforced mortar face",
            "ferrocement",
            "mesh on masonry",
            "seismic shear",
            "composite wall",
            "墙面配筋砌体",
            "钢筋网水泥砂浆面层",
            "抗震受剪承载力",
            "约束砌体",
            "masonry",
            "砌体结构",
            "JGJ 13",
        ),
        inputs=(
            Param(
                "shear_force",
                "Design shear force with earthquake.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("length", "Length of the wall.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "thickness",
                "Thickness of the masonry without its faces.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            SEISMIC_SHEAR,
            Param(
                "stress_factor",
                "Factor ζ_N for the vertical stress, from mechanical/J-4004.",
                symbol="ζ_N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "face_thickness",
                "Thickness of one mortar face.",
                unit="mm",
                symbol="t_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "faces",
                "Faces with mortar and mesh.",
                kind="choice",
                choices=("1", "2"),
                required=False,
                default="2",
                default_reason="both sides",
            ),
            Param(
                "mortar_strength",
                "Compressive strength of the mortar.",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_diameter",
                "Diameter of the level bars.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_spacing",
                "Spacing of the level bars. The upright bars are the same.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_strength",
                "Design strength of the bars.",
                unit="MPa",
                symbol="f_y",
                required=False,
                default=270.0,
                default_reason="HPB300",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            WALL_DUTY,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Shear force that the wall carries.", "kN", "V_u"),
            Output("masonry_part", "Part of the masonry.", "kN", "V_1"),
            Output("mortar_part", "Part of the mortar.", "kN", "V_2"),
            Output("bar_part", "Part of the bars.", "kN", "V_3"),
            Output("plain_capacity", "Capacity of the wall without its faces.", "kN", "V_p"),
            Output("seismic_factor", "Factor of the earthquake for the resistance.", "1", "γ_RE"),
        ),
        formulas=("V ≤ (0.5·f_vE·A + 0.029·ζ_N·f_m·A_m + 0.24·f_y·A_s·L/s)/γ_RE",),
        assumptions=(
            "The mesh is tied through the wall, so masonry and mortar work together. The factor 0.5 on the masonry covers that they do not peak at the same time.",
            "Upright bars are the same as the level ones.",
            "γ_RE follows GB 55002, Table 4.3.1.",
        ),
        limitations=(
            SEISMIC_SCOPE,
            "Follows JGJ 13-2014 for new walls. For strengthening an existing wall use mechanical/J-4404 or mechanical/J-4411.",
            "The code gives this equation for bars in both directions with the same size and spacing.",
        ),
        sources=(
            jgj13("5.3.6", "Equation 5.3.6 with μ_0 = 0.50 and μ_s = 0.24."),
            gb55002("4.3.1, Table 4.3.1", "Factors γ_RE for masonry walls."),
        ),
        related=(
            "mechanical/J-4004",
            "mechanical/J-4005",
            "mechanical/J-4404",
            "mechanical/J-4411",
        ),
        formula=_formula,
    )
)
