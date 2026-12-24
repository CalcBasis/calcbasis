"""mechanical/K-7005 — rated load of a mobile crane from its tipping load."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-7005"


def _formula(v, ctx):
    edge, radius = v["edge_distance"], v["radius"]
    if radius <= edge:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load hangs inside the tipping edge and cannot tip the crane.",
            hint="The strength of the boom limits the load at such a radius.",
        )
    hold = v["crane_mass"] * (edge + v["crane_center"])
    boom = v["boom_mass"] * (v["boom_center"] - edge)
    if hold <= boom:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the crane tips over without a load.", hint="Check masses and centers."
        )
    tip = (hold - boom) / (radius - edge)
    share = v["percentage"]
    stable = tip * share / 100.0
    result = {
        "holding_moment": hold,
        "boom_moment": boom,
        "tipping_load": tip,
        "stability_load": stable,
    }
    strong = v["strength_load"]
    rated = stable if strong is None else min(stable, strong)
    result["rated_load"] = rated
    result["net_load"] = rated - v["tackle_mass"]
    result["tipping_share"] = 100.0 * rated / tip
    if result["net_load"] <= 0.0:
        ctx.warn("no_load_left", "Hook block and slings use up the whole rated load.")
    if strong is not None and strong < stable:
        ctx.warn(
            "strength_governs",
            "The strength of the crane sets the rated load, not tipping. Nobody feels an overload here.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Mobile crane rated load from tipping load",
        version="1.0.0",
        summary="Tipping load of a mobile crane at one radius, the rated load as a percentage of it, the limit from strength, and the net load below the hook.",
        keywords=(
            "mobile crane rated load",
            "tipping load percentage",
            "percent of tipping load",
            "crane load chart rating",
            "移动式起重机 额定起重量 倾翻载荷",
            "倾翻载荷 百分比 额定",
            "汽车起重机 履带起重机 起重量表",
        ),
        inputs=(
            positive("crane_mass", "Mass of the crane with counterweight, without boom.", "t", "m_G"),
            Param(
                "crane_center",
                "Its center behind the slewing axis, away from the load. Negative: in front of it.",
                unit="m",
                symbol="x_G",
            ),
            positive("boom_mass", "Mass of the boom.", "t", "m_b"),
            positive("boom_center", "Center of the boom in front of the slewing axis, at this radius.", "m", "x_b"),
            positive("edge_distance", "Distance from the slewing axis to the tipping edge.", "m", "a"),
            positive("radius", "Radius of the load from the slewing axis.", "m", "R"),
            Param(
                "percentage",
                "Part of the tipping load that your crane code allows. It depends on how the crane stands: on crawlers, tyres or outriggers.",
                unit="percent",
                symbol="k",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            positive(
                "strength_load",
                "Largest load for the strength of boom, ropes and cylinders.",
                "t",
                "m_S",
                required=False,
            ),
            optional_zero("tackle_mass", "Mass of hook block, slings and hanging ropes.", "t", "m_h", "not taken off"),
        ),
        outputs=(
            Output("holding_moment", "Holding moment of the crane, as mass times distance.", "t*m", "M_G"),
            Output("boom_moment", "Tipping moment of the boom, as mass times distance.", "t*m", "M_b"),
            Output("tipping_load", "Load at which the crane tips.", "t", "m_K"),
            Output("stability_load", "Largest load for stability.", "t", "m_st"),
            Output("rated_load", "Rated load.", "t", "m_R"),
            Output("net_load", "Load that may hang below the tackle.", "t", "m_n"),
            Output("tipping_share", "Rated load over tipping load.", "percent", "p"),
        ),
        formulas=(
            "M_G = m_G·(a + x_G), M_b = m_b·(x_b − a)",
            "m_K = (M_G − M_b)/(R − a)",
            "m_st = k·m_K",
            "m_R = min(m_st, m_S), m_n = m_R − m_h",
        ),
        assumptions=(
            "Firm and level ground, no wind, and a load at rest.",
            "The tipping edge is the one toward the load. Check the side and the rear as well.",
        ),
        limitations=(
            "The page gives no percentage, because codes differ and change. Some codes, such as ISO 4305, use another formula with the weight of the boom.",
            "The boom bends under load, so the true radius is larger than without load.",
            "On site, only the load chart of the maker counts.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-7003",
            "mechanical/K-7001",
            "mechanical/K-5111",
            "mechanical/K-6001",
            "mechanical/K-6012",
        ),
        formula=_formula,
    )
)
