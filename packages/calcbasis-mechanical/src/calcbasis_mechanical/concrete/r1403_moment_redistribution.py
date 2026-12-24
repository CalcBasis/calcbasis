"""mechanical/R-1403 — Moment redistribution in continuous beams and slabs (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    SCOPE,
    gb50010,
    need_together,
    one_side_steel,
    statics,
    stress_block,
)

CALC_ID = "mechanical/R-1403"


def _formula(v, ctx):
    length, load = v["span"], v["load"]
    cut, right_cut = (
        v["reduction"] / 100.0,
        v["right_reduction"] / 100.0 if v["right_reduction"] is not None else v["reduction"] / 100.0,
    )
    most = 0.25 if v["member"] == "beam" else 0.20
    left, right = v["left_moment"] * (1.0 - cut), v["right_moment"] * (1.0 - right_cut)

    def inside(one, two):
        shear = load * length / 2.0 + (one - two) / length
        if not 0.0 < shear < load * length:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the support moments are so large that no part of the span has tension at the bottom.",
                hint="Check the load and the moments; both must come from the same load case.",
            )
        return shear, shear**2 / (2.0 * load) - one

    shear, middle = inside(left, right)
    _, before = inside(v["left_moment"], v["right_moment"])
    if max(cut, right_cut) > most * (1.0 + 1e-9):
        ctx.warn(
            "above_limit",
            f"The code advises against cutting more than {100.0 * most:.0f} % from the support moment of a {v['member']}.",
        )
    result = {
        "left_design": left,
        "right_design": right,
        "midspan_moment": middle,
        "elastic_midspan": before,
        "left_shear": shear,
        "right_shear": load * length - shear,
        "peak_position": shear / load,
        "reduction_limit": 100.0 * most,
    }
    names = ("concrete", "width", "effective_depth")
    if need_together(
        CALC_ID, "Give all three for the check of the compressed depth, or none.", **{name: v[name] for name in names}
    ):
        grade, b, h0 = (v[name] for name in names)
        stress = stress_block(grade)[0] * CONCRETE[grade][0]
        found = one_side_steel(max(left, right) * 1e6 * (1.0 - v["compression_share"] / 100.0), b, h0, stress, 1.0)
        if found is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the section is too small for the support moment.",
                hint="Make it deeper, or count compression steel with compression_share.",
            )
        result["depth_ratio"] = found[1] / h0
        if found[1] / h0 > 0.35 * (1.0 + 1e-9):
            ctx.warn(
                "too_deep",
                "The compressed depth is above 0.35 of the effective depth, so the support cannot turn enough. Add compression steel or make the section deeper.",
            )
        elif found[1] / h0 < 0.10:
            ctx.warn(
                "shallow",
                "The compressed depth is below 0.10 of the effective depth. The code advises to keep at least this much.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Moment redistribution in continuous beams and slabs (GB/T 50010)",
        version="1.0.0",
        summary="Support moments of a continuous beam or slab after a cut of the elastic values, the midspan moment and shear forces that belong to them, and the check of the compressed depth, to GB/T 50010, 5.4.1 to 5.4.3.",
        keywords=(
            "moment redistribution",
            "continuous beam",
            "plastic hinge",
            "support moment",
            "reduction of support moment",
            "弯矩调幅",
            "塑性内力重分布",
            "支座负弯矩",
            "连续梁",
            "调幅系数",
            "跨中弯矩",
            "GB 50010",
        ),
        inputs=(
            Param("member", "Beam or slab.", kind="choice", choices=("beam", "slab")),
            not_negative(
                "left_moment",
                "Elastic moment at the left support, top in tension, as a positive number. 0 for a free end.",
                "kN*m",
                "M_1",
            ),
            not_negative(
                "right_moment",
                "Elastic moment at the right support, top in tension, as a positive number. 0 for a free end.",
                "kN*m",
                "M_2",
            ),
            Param(
                "reduction",
                "Part that is taken off the support moments.",
                unit="percent",
                symbol="β",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "right_reduction",
                "The same for the right support, if it differs.",
                unit="percent",
                symbol="β_2",
                required=False,
                hard_min=0.0,
                hard_max=100.0,
            ),
            positive("load", "Even design load on the span, for the load case of the moments.", "kN/m", "q"),
            positive("span", "Span.", "m", "l_0"),
            Param(
                "concrete",
                "Strength grade of the concrete, for the check of the compressed depth.",
                kind="choice",
                choices=tuple(CONCRETE),
                required=False,
            ),
            positive("width", "Width of the compressed side at the support: the web of a T-beam.", "mm", "b", False),
            positive("effective_depth", "Effective depth at the support.", "mm", "h_0", False),
            Param(
                "compression_share",
                "Part of the support moment that compression steel and the tension steel opposite to it carry.",
                unit="percent",
                symbol="k_c",
                default=0.0,
                default_reason="no compression steel is counted",
                hard_min=0.0,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("left_design", "Moment at the left support after the cut.", "kN*m", "M_1d"),
            Output("right_design", "Moment at the right support after the cut.", "kN*m", "M_2d"),
            Output("midspan_moment", "Largest moment in the span that belongs to them.", "kN*m", "M_m"),
            Output("elastic_midspan", "The same before the cut.", "kN*m", "M_me"),
            Output("left_shear", "Shear force at the left support.", "kN", "V_1"),
            Output("right_shear", "Shear force at the right support.", "kN", "V_2"),
            Output("peak_position", "Distance of the largest moment from the left support.", "m", "x_m"),
            Output(
                "depth_ratio", "Compressed depth over effective depth at the support with the larger moment.", "1", "ξ"
            ),
            Output("reduction_limit", "Largest cut that the code advises.", "percent", "β_lim"),
        ),
        formulas=(
            "M_1d = (1 − β)·M_1, M_2d = (1 − β_2)·M_2",
            "V_1 = q·l_0/2 + (M_1d − M_2d)/l_0, V_2 = q·l_0 − V_1",
            "x_m = V_1/q, M_m = V_1²/(2·q) − M_1d",
            "ξ = 1 − √(1 − 2·(1 − k_c)·M/(α_1·f_c·b·h_0²)), M = max(M_1d, M_2d), 0.10 ≤ ξ ≤ 0.35",
            "β_lim = 25 % for beams, 20 % for slabs",
        ),
        assumptions=(
            "The load is even over the span.",
            "Bars yield over the supports and turn there while the span takes over the rest.",
        ),
        limitations=(
            SCOPE,
            "Not allowed for members that carry moving or shaking loads directly, for members that must not crack, or in the environments 3a and 3b.",
            "Bars must stretch enough at their largest force (4.2.4).",
            "Cracks and deflection still need their own checks with the elastic moments.",
            "Prestressed members follow 10.1.8.",
        ),
        sources=(
            gb50010(
                "5.4.1 to 5.4.3", "Where redistribution is allowed, its limits and the limits of the compressed depth."
            ),
            statics,
        ),
        related=(
            "mechanical/R-2002",
            "mechanical/R-2403",
        ),
        formula=_formula,
    )
)
