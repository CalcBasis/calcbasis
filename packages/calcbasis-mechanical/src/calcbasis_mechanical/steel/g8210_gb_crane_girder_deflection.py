"""mechanical/G-8210 — GB 50017 deflection limits of crane girders and rail beams."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8210"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="Annex B.1.1, Table B.1.1 items 1 to 3 and notes 1 and 3; B.1.2",
    note="Crane girders and crane trusses, deflection from self-weight and the one crane of largest "
    "capacity: l/500 for hand-operated and single-girder cranes (underslung included), l/750 for "
    "light-duty, l/900 for medium-duty and l/1000 for heavy-duty overhead cranes; times 0.9 when the span "
    "exceeds 12 m. Rail beams of hand or electric hoists l/400. Platform beams with heavy rail (38 kg/m or "
    "more) l/600, with light rail (24 kg/m or less) l/400. For a cantilever l is twice its length. "
    "Braking structures in workshops with A7 or A8 cranes: deflection under the transverse load of one "
    "largest crane not above 1/2200 of their span. Method cited; text not reproduced. Checked against a "
    "public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

# member -> (denominator, is a crane girder or crane truss)
MEMBERS = {
    "crane_girder_manual_or_single_girder": (500.0, True),
    "crane_girder_light_duty": (750.0, True),
    "crane_girder_medium_duty": (900.0, True),
    "crane_girder_heavy_duty": (1000.0, True),
    "hoist_rail_beam": (400.0, False),
    "platform_beam_heavy_rail": (600.0, False),
    "platform_beam_light_rail": (400.0, False),
    "braking_structure_horizontal": (2200.0, False),
}


def allowable(member: str, span: float, cantilever: bool = False) -> float:
    """Allowable deflection for a span in mm; a cantilever counts with twice its length."""
    denominator, girder = MEMBERS[member]
    value = (2.0 * span if cantilever else span) / denominator
    return value * 0.9 if girder and span > 12000.0 else value


def _formula(v, ctx):
    member = v["member"]
    cantilever = v["cantilever"] == "yes"
    if cantilever and member == "braking_structure_horizontal":
        raise CalcError(
            "invalid_value",
            "The braking structure limit is given for its span.",
            hint="Set cantilever to no.",
        )
    allowed = allowable(member, v["span"], cantilever)
    out = {"allowable_deflection": allowed, "limit_denominator": v["span"] / allowed}
    if MEMBERS[member][1] and v["span"] > 12000.0:
        ctx.warn("long_span_reduction", "Span above 12 m: the allowable deflection is multiplied by 0.9.")
    if v["deflection"] is not None:
        out["utilisation"] = v["deflection"] / allowed
        out["deflection_ratio"] = v["span"] / v["deflection"]
        if out["utilisation"] > 1.0 + 1e-12:
            ctx.warn("limit_exceeded", "The deflection exceeds the allowable value of Annex B.1.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Deflection limits of crane girders and rail beams (GB 50017)",
        version="1.0.0",
        summary=(
            "Allowable vertical deflection of crane girders and crane trusses by crane duty, of hoist rail "
            "beams and of platform beams carrying rails, and the horizontal limit of braking structures, per "
            "GB 50017 Annex B.1, with a check of a given deflection."
        ),
        keywords=(
            "GB 50017 crane girder deflection limit",
            "crane runway beam allowable deflection l/1000",
            "braking structure horizontal deflection 1/2200",
            "hoist monorail beam deflection limit",
            "吊车梁挠度容许值",
            "吊车桁架 挠度限值",
            "制动结构 水平挠度",
            "葫芦轨道梁 挠度",
        ),
        inputs=(
            Param("member", "Member and crane duty of Table B.1.1.", kind="choice", choices=tuple(MEMBERS)),
            Param("span", "Span of the member, or length of a cantilever.", unit="mm", symbol="l", **_POS),
            Param(
                "deflection",
                "Calculated deflection under characteristic loads.",
                unit="mm",
                symbol="v",
                required=False,
                **_POS,
            ),
            Param(
                "cantilever",
                "The member is a cantilever or overhang.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Crane girders are normally simply supported or continuous spans.",
            ),
        ),
        outputs=(
            Output("allowable_deflection", "Allowable deflection.", "mm", "[v]"),
            Output("limit_denominator", "Span divided by the allowable deflection.", "1", "l/[v]"),
            Output("utilisation", "Deflection divided by its allowable value.", "1", "v/[v]"),
            Output("deflection_ratio", "Span divided by the calculated deflection.", "1", "l/v"),
        ),
        formulas=(
            "[v] = l/k, with k from Table B.1.1 for the member",
            "crane girders and crane trusses with l > 12 m: [v] = 0.9·l/k",
            "cantilever: l taken as twice its length",
        ),
        assumptions=(
            "The crane girder deflection is from self-weight and the one crane of largest capacity, with "
            "characteristic loads.",
            "The braking structure deflection is from the transverse horizontal load of one largest crane.",
        ),
        limitations=(
            "Floor and roof beams, purlins and wall members (items 4 and 5 of the table) are not covered.",
            "The braking structure limit applies to workshops with cranes of classes A7 and A8.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-8006", "mechanical/G-8205"),
        formula=_formula,
    )
)
