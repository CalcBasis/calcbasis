"""mechanical/J-7005 — embedment strength for bolts and nails (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, missing, scope_error

CALC_ID = "mechanical/J-7005"


def _formula(v, ctx):
    if v["member"] == "steel":
        if v["steel_bearing_strength"] is None:
            raise missing(CALC_ID, "steel needs steel_bearing_strength.", "Take it from GB 50017.")
        return {"embedment_strength": 1.1 * v["steel_bearing_strength"]}
    if v["member"] == "concrete":
        if v["cube_strength"] is None:
            raise missing(CALC_ID, "concrete needs cube_strength.", "Give the number of the grade, 30 MPa for C30.")
        return {"embedment_strength": 1.57 * v["cube_strength"]}
    diameter, density = v["diameter"], v["relative_density"]
    if diameter is None or density is None:
        raise missing(CALC_ID, "timber needs diameter and relative_density.", "The density is in Table L.0.1.")
    if diameter > 25.0:
        raise scope_error(CALC_ID, "the formulas end at a diameter of 25 mm.", "Use more and thinner fasteners.")
    if diameter < 6.0:
        return {"embedment_strength": 115.0 * density**1.84}
    along, across = 77.0 * density, 212.0 * density**1.45 / math.sqrt(diameter)
    if v["end_grain"] == "yes":
        return {"embedment_strength": across}
    turn = math.radians(v["angle"])
    return {"embedment_strength": along * across / (along * math.sin(turn) ** 2 + across * math.cos(turn) ** 2)}


register(
    Calculation(
        id=CALC_ID,
        name="Embedment strength for bolts and nails (GB 50005)",
        version="1.0.0",
        summary="Characteristic embedment strength of timber at any angle to the grain, and of steel and concrete members, for dowel-type fasteners.",
        keywords=(
            "embedment strength",
            "dowel bearing strength",
            "bolt",
            "nail",
            "steel plate",
            "concrete",
            "销槽承压强度",
            "全干相对密度",
            "GB 50005",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "member",
                "Material of the member: timber, steel or concrete.",
                kind="choice",
                choices=("timber", "steel", "concrete"),
                required=False,
                default="timber",
                default_reason="a timber member",
            ),
            Param(
                "diameter",
                "Diameter of the fastener. Needed for timber.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "relative_density",
                "Relative density of the oven-dry timber from Table L.0.1. Needed for timber. For example 0.55 for larch from the north-east of China, 0.42 for Korean pine, 0.34 for Chinese fir, 0.40 for the grade C24.",
                symbol="G",
                hard_min=0.2,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "angle",
                "Angle between the force and the grain. It does not count below 6 mm of diameter.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_max=90.0,
                required=False,
                default=0.0,
                default_reason="force along the grain",
            ),
            Param(
                "end_grain",
                "yes: the fastener goes into the end of the member, along its grain.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="a fastener across the grain",
            ),
            Param(
                "steel_bearing_strength",
                "Design bearing strength of the steel plate for bolts from GB 50017. Needed for steel.",
                unit="MPa",
                symbol="f_cb",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cube_strength",
                "Characteristic cube strength of the concrete. Needed for concrete.",
                unit="MPa",
                symbol="f_cu",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(Output("embedment_strength", "Embedment strength.", "MPa", "f_e"),),
        formulas=(
            "d ≥ 6 mm: f_e,0 = 77·G, f_e,90 = 212·G^1.45/√d",
            "f_e = f_e,0·f_e,90/(f_e,0·sin²α + f_e,90·cos²α)",
            "d < 6 mm: f_e = 115·G^1.84",
            "steel: f_e = 1.1·f_cb; concrete: f_e = 1.57·f_cu",
        ),
        assumptions=("The density is that of the member in question.",),
        limitations=(
            GB_SCOPE,
            "The value has no partial factor: it goes into mechanical/J-7004 as it is.",
            "The value for steel comes from a design strength times 1.1, as the standard says.",
        ),
        sources=(gb50005("6.2.8, Annex L", "Equations 6.2.8-1 to 6.2.8-4 and the rules for steel and concrete."),),
        related=(
            "mechanical/J-7004",
            "mechanical/J-7008",
            "mechanical/J-5003",
        ),
        formula=_formula,
    )
)
