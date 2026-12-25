"""mechanical/R-7111 — Secondary moment and shear of prestress in continuous beams (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._prestress import (
    SCOPE,
    gb50010,
    need_together,
    signed,
)

CALC_ID = "mechanical/R-7111"


def _formula(v, ctx):
    force = v["tendon_force"]
    first = {side: -force * v[f"{side}_eccentricity"] / 1e3 for side in ("left", "right")}
    second = {side: v[f"{side}_total_moment"] - first[side] for side in ("left", "right")}
    result = {
        "left_primary_moment": first["left"],
        "right_primary_moment": first["right"],
        "left_secondary_moment": second["left"],
        "right_secondary_moment": second["right"],
        "secondary_shear": (second["right"] - second["left"]) / v["span"],
    }
    place = v["distance"]
    if place is not None:
        if place > v["span"] * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the section lies outside the span.", hint="distance is at most span."
            )
        result["secondary_moment_here"] = second["left"] + result["secondary_shear"] * place
    if need_together(
        CALC_ID,
        "Both belong to the support at the right end.",
        load_moment=v["load_moment"],
        neutral_axis_ratio=v["neutral_axis_ratio"],
    ):
        ratio = v["neutral_axis_ratio"]
        load = v["load_moment"]
        if load >= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the load moment over a support has its tension at the top.",
                hint="Enter it as a negative number.",
            )
        if not 0.1 * (1.0 - 1e-9) <= ratio <= 0.3 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: 10.1.8 needs a pressed depth between 0.1 and 0.3 of the effective depth.",
                hint="Use the elastic moment without a cut, or change the section.",
            )
        cut = 0.2 * (1.0 - 2.5 * ratio)
        result.update(
            {
                "elastic_support_moment": load + second["right"],
                "cut": 100.0 * cut,
                "support_moment": (1.0 - cut) * (load + second["right"]),
            }
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Secondary moment and shear of prestress in continuous beams (GB/T 50010)",
        version="1.0.0",
        summary="Secondary moments at both ends of a span from the moments of the equivalent loads to GB/T 50010, 10.1.5, with the shear force and the redistributed support moment of 10.1.8.",
        keywords=(
            "secondary moment",
            "hyperstatic moment",
            "parasitic moment",
            "continuous prestressed beam",
            "moment redistribution",
            "GB/T 50010",
            "次弯矩",
            "次剪力",
            "超静定结构",
            "主弯矩",
            "弯矩重分布",
        ),
        inputs=(
            positive(
                "tendon_force",
                "Force of the tendon N_p. For secondary moments the part from creep in the bars may be left out.",
                "kN",
                "N_p",
            ),
            positive("span", "Span between the two supports.", "m", "l"),
            signed(
                "left_eccentricity",
                "Distance of the tendon below the centroid at the left support. Above the centroid is negative.",
                "mm",
                "e_1",
            ),
            signed("right_eccentricity", "The same at the right support.", "mm", "e_2"),
            signed(
                "left_total_moment",
                "Moment at the left support from the equivalent loads of the tendon on the whole beam, positive for tension at the bottom. From a frame program or by hand with the loads of mechanical/R-7013.",
                "kN*m",
                "M_r1",
            ),
            signed("right_total_moment", "The same at the right support.", "kN*m", "M_r2"),
            not_negative("distance", "Distance of a section from the left support.", "m", "x", False),
            Param(
                "load_moment",
                "Design moment of the gravity loads at the right support, negative, to redistribute it.",
                unit="kN*m",
                symbol="M_GQ",
                required=False,
            ),
            positive(
                "neutral_axis_ratio", "Pressed depth over effective depth at the right support, x/h_0.", "1", "ξ", False
            ),
        ),
        outputs=(
            Output(
                "left_secondary_moment",
                "Secondary moment at the left support, positive for tension at the bottom.",
                "kN*m",
                "M_21",
            ),
            Output("right_secondary_moment", "Secondary moment at the right support.", "kN*m", "M_22"),
            Output(
                "left_primary_moment", "Primary moment at the left support: force times eccentricity.", "kN*m", "M_11"
            ),
            Output("right_primary_moment", "Primary moment at the right support.", "kN*m", "M_12"),
            Output(
                "secondary_shear",
                "Secondary shear force in the span, positive if the moment grows to the right.",
                "kN",
                "V_2",
            ),
            Output("secondary_moment_here", "Secondary moment at x.", "kN*m", "M_2x"),
            Output("elastic_support_moment", "Load moment and secondary moment at the right support.", "kN*m", "M_el"),
            Output("cut", "Allowed cut.", "percent", "β"),
            Output("support_moment", "Design moment at the right support after the cut.", "kN*m", "M_B"),
        ),
        formulas=(
            "M_11 = −N_p·e_1, M_12 = −N_p·e_2",
            "M_21 = M_r1 − M_11, M_22 = M_r2 − M_12",
            "V_2 = (M_22 − M_21)/l",
            "M_2x = M_21 + V_2·x",
            "M_el = M_GQ + M_22",
            "β = 0.2·(1 − 2.5·ξ), 0.1 ≤ ξ ≤ 0.3",
            "M_B = (1 − β)·M_el",
        ),
        assumptions=(
            "Secondary moments come from the reactions at the supports, so they run in a straight line between supports.",
        ),
        limitations=(
            SCOPE,
            "Add the secondary moment and shear to those of the loads before you check the strength. The factor for prestress is 1.0 if it helps and larger if it harms (GB 55001).",
            "The cut is for bonded post-tensioned beams that may crack, under gravity loads. The moments in the span grow in return.",
            "If columns or walls hold the beam back, there is also a secondary axial force. It is not covered.",
        ),
        sources=(
            gb50010("10.1.5", "Secondary moment."),
            gb50010("10.1.2", "Secondary moments go into the design."),
            gb50010("10.1.8", "Redistribution with the secondary moment."),
        ),
        related=(
            "mechanical/R-7013",
            "mechanical/R-7201",
            "mechanical/R-1403",
        ),
        formula=_formula,
    )
)
