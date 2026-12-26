"""mechanical/J-3304 — shear of a reinforced block shear wall (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GROUTED_STRENGTH, SCOPE, gb50003, wrong

CALC_ID = "mechanical/J-3304"


def _formula(v, ctx):
    thick, strength = v["wall_thickness"], v["strength"]
    deep = v["wall_length"] - v["bar_distance"]
    if deep <= 0.0:
        raise wrong(CALC_ID, "bar_distance is longer than the wall.", "Check wall_length and bar_distance.")
    ratio = min(max(1000.0 * v["moment"] / (v["shear_force"] * deep), 1.5), 2.2)
    shear = 0.2 * strength**0.55
    bond = 0.6 * shear * thick * deep / 1000.0
    if v["axial"] == "compression":
        counted = min(v["axial_force"], 0.25 * strength * thick * v["wall_length"] / 1000.0)
        masonry = (bond + 0.12 * counted * v["web_share"]) / (ratio - 0.5)
    else:
        counted = v["axial_force"]
        masonry = max(bond - 0.22 * counted * v["web_share"], 0.0) / (ratio - 0.5)
    bars = 0.9 * v["bar_strength"] * v["horizontal_bars"] / v["bar_spacing"] * deep / 1000.0
    most = 0.25 * strength * thick * deep / 1000.0
    if masonry + bars <= 0.0:
        raise wrong(
            CALC_ID,
            "the tension takes away all shear strength and there are no horizontal bars.",
            "Give horizontal_bars.",
        )
    out = {
        "capacity": masonry + bars,
        "utilization": v["shear_force"] / min(masonry + bars, most),
        "section_limit": most,
        "masonry_part": masonry,
        "bar_part": bars,
        "shear_span_ratio": ratio,
        "counted_force": counted,
        "shear_strength": shear,
    }
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The shear force is above what the wall carries.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear of a reinforced block shear wall (GB 50003)",
        version="1.0.0",
        summary="Shear force that a wall of reinforced grouted blocks carries, with its axial force, the shear span ratio and the horizontal bars.",
        keywords=(
            "reinforced block masonry",
            "shear wall",
            "shear capacity",
            "horizontal bars",
            "shear span ratio",
            "配筋砌块剪力墙",
            "斜截面受剪",
            "剪跨比",
            "水平钢筋",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param("shear_force", "Design shear force.", unit="kN", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param("moment", "Design moment at the same section.", unit="kN*m", symbol="M", hard_min=0.0),
            Param("axial_force", "Design axial force, without a sign.", unit="kN", symbol="N", hard_min=0.0),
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
            GROUTED_STRENGTH,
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
        ),
        outputs=(
            Output("capacity", "Shear force that the wall carries.", "kN", "V_u"),
            Output("utilization", "Shear force over the smaller of both limits.", "1", "u"),
            Output("section_limit", "Largest shear force for this section, however many bars it has.", "kN", "V_m"),
            Output("masonry_part", "Part of the masonry and the axial force.", "kN", "V_g"),
            Output("bar_part", "Part of the horizontal bars.", "kN", "V_s"),
            Output("shear_span_ratio", "Shear span ratio that counts.", "1", "λ"),
            Output("counted_force", "Axial force that counts.", "kN", "N_c"),
            Output("shear_strength", "Design shear strength of the grouted masonry.", "MPa", "f_vg"),
        ),
        formulas=(
            "V ≤ V_m = 0.25·f_g·b·h_0",
            "compression: V ≤ V_u = (0.6·f_vg·b·h_0 + 0.12·N_c·r_w)/(λ − 0.5) + 0.9·f_yh·A_sh/s·h_0",
            "tension: V ≤ V_u = (0.6·f_vg·b·h_0 − 0.22·N·r_w)/(λ − 0.5) + 0.9·f_yh·A_sh/s·h_0",
            "λ = M/(V·h_0), 1.5 ≤ λ ≤ 2.2",
            "f_vg = 0.2·f_g^0.55, N_c ≤ 0.25·f_g·b·h",
        ),
        assumptions=(
            "The strength is that of the grouted masonry; its shear strength follows from it.",
            "A part of the masonry below zero under high tension counts as zero.",
        ),
        limitations=(
            SCOPE,
            "Least horizontal bars and their anchorage (GB 50003, 9.4) are not checked.",
            "Not a check for earthquakes, which need reduced capacities and larger shear forces.",
            "Coupling beams follow rules of their own (9.3.2).",
        ),
        sources=(gb50003("3.2.2, 9.3.1", "Eq. 3.2.2, 9.3.1-1 to 9.3.1-4."),),
        related=(
            "mechanical/J-1003",
            "mechanical/J-3302",
            "mechanical/J-2203",
        ),
        formula=_formula,
    )
)
