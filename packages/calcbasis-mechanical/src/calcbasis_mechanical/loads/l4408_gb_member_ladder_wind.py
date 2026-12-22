"""mechanical/L-4408 — wind load on members, handrails, ladders and stairs, GB 51006-2014 7.4.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb51006 import CONDITIONS, design_pressure, gb51006

CALC_ID = "mechanical/L-4408"

# area per length (m²/m)
PER_LENGTH = {"handrail": 0.26, "ladder": 0.13, "caged_ladder": 0.20, "stair_side": 1.0}


def _formula(v, ctx):
    pressure = design_pressure(v, ctx) * v["height_factor"] * v["gust_factor"]
    item, width = v["item"], v["width"]
    if item in PER_LENGTH:
        if width is not None:
            raise CalcError("conflicting_inputs", f"{CALC_ID}: width is not used for {item}.", hint="The code gives the wind area per length for it.")  # fmt: skip
        area = PER_LENGTH[item] * v["length"]
    else:
        if width is None:
            raise CalcError("missing_input", f"{CALC_ID}: {item} needs width.", hint="Diameter, face height of the section or outline width of the stair.")  # fmt: skip
        area = width / 1000.0 * v["length"] * (0.5 if item == "stair_front" else 1.0)
    round_bars = v["round_tubes"] == "yes"
    shape = 0.7 if item == "tube" else 1.0 if item == "handrail" and round_bars else 1.3
    force = shape * pressure * area
    return {
        "wind_force": force,
        "wind_area": area,
        "shape_coefficient": shape,
        "force_per_length": force / v["length"],
        "design_pressure": pressure / (v["height_factor"] * v["gust_factor"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wind load on members, handrails, ladders and stairs (GB 51006)",
        version="1.0.0",
        summary="Wind force on steel members, handrails, ladders and inclined stairs of petrochemical structures to GB 51006-2014, with the wind areas per length that the code gives.",
        keywords=(
            "GB 51006",
            "member wind load",
            "handrail wind area",
            "ladder wind area",
            "caged ladder",
            "stair wind load",
            "section force coefficient",
            "构件风荷载",
            "栏杆挡风面积",
            "直梯挡风面积",
            "钢斜梯",
            "型钢体型系数",
        ),
        inputs=(
            Param(
                "basic_wind_pressure",
                "Basic wind pressure of the site (mechanical/L-4001).",
                unit="kN/m^2",
                symbol="w_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "height_factor",
                "Height factor of the wind pressure at the level (mechanical/L-4003).",
                symbol="μ_z",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "condition",
                "Load condition; the water test uses 0.15 and work with an outdoor crane 0.30 kN/m² instead of the site pressure.",
                kind="choice",
                choices=CONDITIONS,
                default="operation",
                default_reason="Normal operation.",
            ),
            Param(
                "gust_factor",
                "Along-wind vibration factor at the level (mechanical/L-4201).",
                symbol="β_z",
                default=1.0,
                default_reason="Stiff structure, no vibration factor.",
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param(
                "item",
                "Member or attachment.",
                kind="choice",
                choices=("tube", "section", "handrail", "ladder", "caged_ladder", "stair_side", "stair_front"),
            ),
            Param(
                "length",
                "Length of the member, handrail or ladder; for a stair seen from the side its plan length, from the front its height.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Face width of the tube or section with fire protection, or outline width of the stair.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "round_tubes",
                "Whether the posts and rails of the handrail are all round tubes.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Angles or flat bars.",
            ),
        ),
        outputs=(
            Output("wind_force", "Wind force.", "kN", "F"),
            Output("wind_area", "Wind area.", "m^2", "A"),
            Output("shape_coefficient", "Shape coefficient.", "1", "μ_s"),
            Output("force_per_length", "Wind force per length.", "kN/m", "f"),
            Output("design_pressure", "Basic wind pressure used.", "kN/m^2", "w_d"),
        ),
        formulas=(
            "F = μ_s β_z μ_z w_d A",
            "Tube: μ_s = 0.7; other sections, ladders and stairs 1.3; handrail 1.3, or 1.0 for round tubes",
            "Handrail A = 0.26 l; ladder 0.13 l, with cage 0.20 l; stair from the side 1.0 l (m²)",
            "Tube and section A = b l; stair from the front A = 0.5 b l",
            "w_d = max(w_0, 0.35) in operation and maintenance, 0.15 in the water test, 0.30 with an outdoor crane (kN/m²)",
        ),
        assumptions=("The handrail area includes a 100 mm toe plate; the stair area includes its handrails.",),
        limitations=("Members behind each other are not reduced here (mechanical/L-4401).",),
        sources=(
            gb51006("7.4.3", "Shape coefficients and wind areas of members, handrails, ladders and stairs."),
            gb51006(
                "7.4.1",
                "Basic wind pressure at least 0.35 kN/m² in operation and maintenance, 0.15 in the water test, 0.30 with an outdoor crane.",
            ),
        ),
        related=(
            "mechanical/L-4001",
            "mechanical/L-4003",
            "mechanical/L-4401",
            "mechanical/L-4402",
        ),
        formula=_formula,
    )
)
