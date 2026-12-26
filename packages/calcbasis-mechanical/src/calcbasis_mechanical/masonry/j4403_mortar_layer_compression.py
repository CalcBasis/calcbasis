"""mechanical/J-4403 — masonry strengthened with a reinforced mortar layer in compression (GB 50702)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    LAYER_MORTAR,
    LAYER_WORK,
    OLD_MASONRY,
    OLD_STRENGTH,
    STRENGTHENING_SCOPE,
    gb50003,
    gb50702,
    layered_compression,
)

CALC_ID = "mechanical/J-4403"


_USE = {"brick": (0.75, 0.8, 0.85, 0.9), "block": (0.65, 0.7, 0.75, 0.8)}
_LIMITS = {"HPB300": 0.475, "HRB335": 0.437, "HRB400": 0.36}  # HRB400: GB 50003, 8.2.5


def _formula(v, ctx):
    strength = LAYER_MORTAR[v["mortar"]][v["work"] == "hand"]
    if not 35.0 * (1.0 - 1e-9) <= v["layer_thickness"] <= 50.0 * (1.0 + 1e-9):
        ctx.warn("layer_thickness", "The layer should be 35 to 50 mm thick; use concrete for a thicker one.")
    return layered_compression(CALC_ID, v, ctx, strength, _USE[v["masonry"]], _LIMITS)


register(
    Calculation(
        id=CALC_ID,
        name="Masonry strengthened with a reinforced mortar layer in compression (GB 50702)",
        version="1.0.0",
        summary="Axial and eccentric resistance of a masonry column or wall with a new layer of mortar and steel mesh on two faces or all around.",
        keywords=(
            "mortar overlay",
            "mesh reinforced mortar",
            "ferrocement",
            "cement mortar layer",
            "钢筋网水泥砂浆面层",
            "钢筋网砂浆",
            "夹板墙",
            "聚合物砂浆",
            "composite section",
            "axial compression",
            "eccentric compression",
            "轴心受压",
            "偏心受压",
            "masonry strengthening",
            "retrofit",
            "GB 50702",
            "砌体加固",
            "加固",
        ),
        inputs=(
            Param(
                "force",
                "Design axial force after strengthening.",
                unit="kN",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity",
                "Eccentricity M/N of the force from the axis of the section. 0: central load.",
                unit="mm",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="central load",
                hard_min=0.0,
            ),
            Param(
                "width",
                "Width of the old masonry, along the axis of bending. For a wall: the length that is looked at, for example 1000 mm.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the old masonry in the direction of the eccentricity, for a wall its thickness.",
                unit="mm",
                symbol="h_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_height",
                "Effective height of the member (mechanical/J-1403).",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            OLD_STRENGTH,
            OLD_MASONRY,
            Param(
                "arrangement",
                "two_faces: layers on the two faces across the depth. jacket: a layer around all four sides of a column.",
                kind="choice",
                choices=("two_faces", "jacket"),
            ),
            Param(
                "layer_thickness",
                "Thickness of the layer on each side.",
                unit="mm",
                symbol="t_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "layer_width",
                "Width of the layer for two_faces when it covers only a part of the width, as strips do. Omit it for a layer over the full width.",
                unit="mm",
                symbol="b_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mortar",
                "Grade of the mortar of the layer. M15: plain cement mortar. From M30: polymer mortar or composite mortar.",
                kind="choice",
                choices=("M15", "M30", "M35", "M40", "M45"),
                required=False,
                default="M15",
                default_reason="lowest grade for compression",
            ),
            LAYER_WORK,
            Param(
                "near_bars",
                "Area of the new vertical bars at the face near the force. For central load the split does not matter.",
                unit="mm**2",
                symbol="A_s'",
                hard_min=0.0,
            ),
            Param(
                "far_bars", "Area of the new vertical bars at the far face.", unit="mm**2", symbol="A_s", hard_min=0.0
            ),
            Param(
                "bar_grade",
                "Grade of the bars. HRB400 stands in no equation of GB 50702; its limit depth of 0.36 comes from GB 50003, 8.2.5.",
                kind="choice",
                choices=("HPB300", "HRB335", "HRB400"),
                required=False,
                default="HRB335",
                default_reason="grade that the code names",
            ),
            Param(
                "bar_distance",
                "Distance from the centre of these bars to the near edge of the section.",
                unit="mm",
                symbol="a",
                required=False,
                default=25.0,
                default_reason="usual cover",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("resistance", "Axial resistance at this eccentricity.", "kN", "N_R"),
            Output("axial_resistance", "Resistance under central load.", "kN", "N_0"),
            Output("stability_factor", "Stability factor, Table 5.2.1.", "1", "φ_com"),
            Output(
                "slenderness",
                "Effective height over the smaller depth of the new section, or over the thickness of a wall.",
                "1",
                "β",
            ),
            Output("layer_area", "Area of the new layers.", "mm**2", "A_c"),
            Output("bar_ratio", "Bars over the whole section.", "1", "ρ"),
            Output("eccentric_resistance", "Resistance from the equations for eccentric load.", "kN", "N_e"),
            Output("compressed_depth", "Depth of the compressed part.", "mm", "x"),
            Output("far_stress", "Stress of the far bars, tension positive.", "MPa", "σ_s"),
            Output("extra_eccentricity", "Extra eccentricity from the slenderness.", "mm", "e_a"),
        ),
        formulas=(
            "N_0 = φ_com·(f_m0·A_m0 + α_c·f_c·A_c + α_s·f_y'·A_s')",
            "central load: α_c = 0.75, α_s = 0.8 for brick; 0.65 and 0.7 for blocks",
            "N_e = f_m0·A_m' + α_c·f_c·A_c' + α_s·f_y'·A_s' - σ_s·A_s",
            "eccentric load: α_c = 0.85, α_s = 0.9 for brick; 0.75 and 0.8 for blocks",
            "x from f_m0·S_mN + α_c·f_c·S_cN + α_s·f_y'·A_s'·e_N' - σ_s·A_s·e_N = 0",
            "σ_s = f_y for x/h_0 ≤ ξ_b, else 650 - 800·x/h_0 within ±f_y",
            "e_N = e + e_a + h/2 - a, e_N' = e + e_a - (h/2 - a)",
            "e_a = β²·h/2200·(1 - 0.022·β), e ≥ 0.05·h",
        ),
        assumptions=(
            "The new layer bonds to the cleaned masonry, so that the section stays plane and works as one.",
            "The strength of the new layer and bars is reduced by the factors α because they start to carry only after the old masonry.",
            "For eccentric load the bars along the sides of a jacket are not counted.",
            "Where the stress of the far bars steps at the limit depth, the lower resistance is taken.",
        ),
        limitations=(
            STRENGTHENING_SCOPE,
            "The slenderness goes up to 20. Below 8 the value for 8 is used.",
            "The bars need enough ties, and must be anchored at both ends, to count in compression.",
            "The mortar of the old masonry must reach at least M2.5. Weathered units must not be strengthened this way.",
        ),
        sources=(
            gb50702("5.1.3, 6.1.2 to 6.2.3, 6.5.1", "Equations 6.2.1 and 6.2.2-1 to 6.2.2-10, Tables 5.2.1 and 6.2.1."),
            gb50003("8.2.3, 8.2.5", "Stability factor for less than 0.2 % of bars, and the limit depth for HRB400."),
        ),
        related=(
            "mechanical/J-1403",
            "mechanical/J-2001",
            "mechanical/J-4401",
            "mechanical/J-4404",
        ),
        formula=_formula,
    )
)
