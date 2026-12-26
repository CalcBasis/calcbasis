"""mechanical/J-4011 — shear of a reinforced block wall in an earthquake (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GROUTED_STRENGTH, SCOPE, SEISMIC_REDUCTION, gb50003, shear_wall, wrong

CALC_ID = "mechanical/J-4011"


def _formula(v, ctx):
    thick, deep, ratio = shear_wall(CALC_ID, v)
    strength, ratio, factor = v["strength"], min(max(ratio, 1.5), 2.2), v["seismic_factor"]
    shear, counted = 0.2 * strength**0.55, v["axial_force"]
    if v["axial"] == "compression":
        counted = min(counted, 0.2 * strength * thick * v["wall_length"] / 1000.0)
        help_ = 0.10 * counted * v["web_share"]
    else:
        help_ = -0.17 * counted * v["web_share"]
    masonry = max(0.48 * shear * thick * deep / 1000.0 + help_, 0.0) / (ratio - 0.5) / factor
    each = 0.72 * v["bar_strength"] / v["bar_spacing"] * deep / 1000.0 / factor
    bars = each * v["horizontal_bars"]
    if masonry + bars <= 0.0:
        raise wrong(
            CALC_ID,
            "the tension takes away all shear strength and there are no horizontal bars.",
            "Give horizontal_bars.",
        )
    if v["shear_force"] > (masonry + bars) * (1.0 + 1e-9):
        ctx.warn("overloaded", "The shear force is above what the wall carries.")
    return {
        "capacity": masonry + bars,
        "utilization": v["shear_force"] / (masonry + bars),
        "masonry_part": masonry,
        "bar_part": bars,
        "shear_span_ratio": ratio,
        "counted_force": counted,
        "shear_strength": shear,
        "required_bars": max(v["shear_force"] - masonry, 0.0) / each,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear of a reinforced block wall in an earthquake (GB 50003)",
        version="1.0.0",
        summary="Shear force that a wall of reinforced grouted blocks carries in an earthquake with its axial compression or tension and its horizontal bars.",
        keywords=(
            "reinforced block masonry",
            "配筋砌块砌体",
            "配筋砌块剪力墙",
            "seismic wall",
            "shear capacity",
            "horizontal bars",
            "axial tension",
            "抗震墙",
            "斜截面受剪",
            "偏心受拉",
            "水平分布钢筋",
            "剪跨比",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param(
                "shear_force",
                "Design shear force after the increase of 10.5.2 (mechanical/J-4010).",
                unit="kN",
                symbol="V_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment",
                "Design moment at the same section, with the same increase so that the ratio M/V stays true.",
                unit="kN*m",
                symbol="M",
                hard_min=0.0,
            ),
            Param(
                "axial_force",
                "Axial force of the combination with the earthquake, without a sign.",
                unit="kN",
                symbol="N",
                hard_min=0.0,
            ),
            Param(
                "axial",
                "compression or tension.",
                kind="choice",
                choices=("compression", "tension"),
                required=False,
                default="compression",
                default_reason="usual for walls",
            ),
            Param(
                "wall_length",
                "Length h of the wall section, along the force of wind or earthquake.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Thickness b of the wall.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_distance",
                "Distance from the middle of the tension bars to the edge.",
                unit="mm",
                symbol="a_s",
                required=False,
                default=300.0,
                default_reason="bars in three cavities at the end",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GROUTED_STRENGTH,
            Param(
                "horizontal_bars",
                "Area of the horizontal bars in one layer.",
                unit="mm**2",
                symbol="A_sh",
                hard_min=0.0,
            ),
            Param(
                "bar_spacing",
                "Vertical distance of the layers.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_strength",
                "Design strength of the horizontal bars.",
                unit="MPa",
                symbol="f_yh",
                required=False,
                default=360.0,
                default_reason="HRB400 bars",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "web_share",
                "Area of the web over the area of the section with its flanges.",
                symbol="r_w",
                required=False,
                default=1.0,
                default_reason="a rectangular wall",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            SEISMIC_REDUCTION,
        ),
        outputs=(
            Output("capacity", "Shear force that the wall carries.", "kN", "V_u"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("masonry_part", "Part of the masonry with the axial force.", "kN", "V_g"),
            Output("bar_part", "Part of the horizontal bars.", "kN", "V_s"),
            Output("shear_span_ratio", "Shear span ratio that counts.", "1", "λ"),
            Output("counted_force", "Axial force that counts.", "kN", "N_c"),
            Output("shear_strength", "Design shear strength of the grouted masonry.", "MPa", "f_vg"),
            Output(
                "required_bars",
                "Area of one layer of bars at which the wall just carries the shear force.",
                "mm**2",
                "A_req",
            ),
        ),
        formulas=(
            "compression: V_w ≤ V_u = [(0.48·f_vg·b·h_0 + 0.10·N_c·r_w)/(λ - 0.5) + 0.72·f_yh·A_sh/s·h_0]/γ_RE",
            "tension: -0.17·N·r_w instead of 0.10·N_c·r_w, the bracket not below 0",
            "λ = M/(V_w·h_0), 1.5 ≤ λ ≤ 2.2; N_c ≤ 0.2·f_g·b·h",
            "f_vg = 0.2·f_g^0.55",
        ),
        assumptions=("The strength is that of the grouted masonry; its shear strength follows from it.",),
        limitations=(
            SCOPE,
            "The section limit is a separate check (mechanical/J-4010), and so are the least bars (mechanical/J-4013).",
            "For frame-supported buildings JGJ 248, B.0.3, also asks the bars alone to carry half of the shear force.",
        ),
        sources=(gb50003("3.2.2, 10.1.5, 10.5.4, 10.5.5", "Equations 10.5.4-1, 10.5.4-2 and 10.5.5 with its note."),),
        related=(
            "mechanical/J-3304",
            "mechanical/J-4010",
            "mechanical/J-4013",
        ),
        formula=_formula,
    )
)
