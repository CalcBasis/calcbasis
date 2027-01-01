"""mechanical/J-7504 — group action and geometry factors of a wood joint (NDS)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_FACTOR, NDS_JOINT_SCOPE, QUARTER_INCH, missing, nds2024, scope_error

CALC_ID = "mechanical/J-7504"


_LB_PER_IN = 4.4482216152605 / 25.4


def _group_action(v) -> float:
    """Group action factor, Eq. 11.3-1."""
    stiffness = [v[key] for key in ("main_modulus", "side_modulus", "main_area", "side_area")]
    if None in stiffness:
        raise missing(
            CALC_ID, "a row needs the moduli and areas of the members.", "Give main_ and side_ modulus and area."
        )
    main, side = stiffness[0] * stiffness[2], stiffness[1] * stiffness[3]
    slip = (180000.0 if v["side_material"] == "wood" else 270000.0) * (v["diameter"] / 25.4) ** 1.5 * _LB_PER_IN
    n = int(v["in_row"])
    ratio = min(side / main, main / side)
    excess = slip * v["spacing"] / 2.0 * (1.0 / main + 1.0 / side)
    m = 1.0 / (1.0 + excess + math.sqrt(excess * (excess + 2.0)))
    # (1 - m^2n)/(1 - m) as a sum, which stays exact for very stiff members, where m is close to 1.
    total = math.fsum(m**k for k in range(2 * n))
    return m * total * (1.0 + ratio) / (n * ((1.0 + ratio * m**n) * (1.0 + m) - 1.0 + m ** (2 * n)))


def _formula(v, ctx):
    d, n = v["diameter"], v["in_row"]
    if n > 1 and v["spacing"] is None and d >= QUARTER_INCH:
        raise missing(CALC_ID, "a row needs spacing.", "Give the distance between the fasteners.")
    across = v["loading"] == "perpendicular"
    full_end = 4.0 * d
    if v["loading"] == "tension":
        full_end = (7.0 if v["wood"] == "softwood" else 5.0) * d
    full_spacing = (3.0 if across and v["side_material"] == "metal" else 4.0) * d
    group = geometry = 1.0
    if d >= QUARTER_INCH:
        if v["end_distance"] is None:
            raise missing(CALC_ID, "fasteners of 1/4 in and more need end_distance.", "Give it.")
        geometry = min(1.0, v["end_distance"] / full_end)
        if geometry < 0.5 * (1.0 - 1e-9):
            raise scope_error(
                CALC_ID, "the end distance is below half the full one.", f"Give {full_end / 2.0:.4g} mm or more."
            )
        if n > 1:
            if v["spacing"] < 3.0 * d * (1.0 - 1e-9):
                raise scope_error(CALC_ID, "the spacing is below 3 D.", f"Give {3.0 * d:.4g} mm or more.")
            geometry = min(geometry, v["spacing"] / full_spacing)
            group = _group_action(v)
    value = v["reference_value"] * v["factor"] * group * geometry
    value *= 0.67 if v["end_grain"] == "yes" else 1.0
    value *= 0.83 if v["toe_nail"] == "yes" else 1.0
    allowed = value * n * v["rows"]
    if v["force"] > allowed * (1.0 + 1e-9):
        ctx.warn("overloaded", "The load is larger than the design value of the group.")
    return {
        "utilization": v["force"] / allowed,
        "design_load": allowed,
        "adjusted_value": value,
        "group_factor": group,
        "geometry_factor": geometry,
        "full_end_distance": full_end,
        "full_spacing": full_spacing,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Group action and geometry factors of a wood joint (NDS)",
        version="1.0.0",
        summary="Capacity of a group of bolts, lag screws, wood screws or nails in wood: the group action factor for rows and the geometry factor for short end distances and spacing.",
        keywords=(
            "group action factor",
            "geometry factor",
            "Cg",
            "end distance",
            "spacing",
            "row of bolts",
            "bolted connection",
            "fasteners in a row",
            "群作用系数",
            "几何系数",
            "端距",
            "间距",
            "螺栓群",
            "NDS",
            "NDS 2024",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            Param(
                "reference_value",
                "Reference lateral design value of one fastener, from J-7501.",
                unit="kN",
                symbol="Z",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter",
                "Diameter of the fastener.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=25.4000001,
                metric_thread=True,
            ),
            Param("in_row", "Fasteners in a row along the load.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "rows",
                "Number of rows.",
                symbol="n_r",
                required=False,
                default=1,
                default_reason="one row",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "spacing",
                "Spacing of the fasteners in a row. Needed for two and more of 1/4 in and larger.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_distance",
                "Distance from the end of the member to the nearest fastener.",
                unit="mm",
                symbol="e_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loading",
                "tension: the fasteners bear toward the end of the member. compression: away from it. perpendicular: across the grain.",
                kind="choice",
                choices=("tension", "compression", "perpendicular"),
            ),
            Param(
                "wood",
                "softwood or hardwood.",
                kind="choice",
                choices=("softwood", "hardwood"),
                required=False,
                default="softwood",
                default_reason="softwood",
            ),
            Param(
                "side_material",
                "Side members of wood or of metal.",
                kind="choice",
                choices=("wood", "metal"),
                required=False,
                default="wood",
                default_reason="wood on wood",
            ),
            Param(
                "main_modulus",
                "Modulus of elasticity of the main member.",
                unit="MPa",
                symbol="E_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_modulus",
                "Modulus of elasticity of the side members.",
                unit="MPa",
                symbol="E_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "main_area",
                "Gross area of the main member. Across the grain: its thickness times the width of the group.",
                unit="mm**2",
                symbol="A_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_area",
                "Gross area of all side members together.",
                unit="mm**2",
                symbol="A_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_grain",
                "yes: the fasteners stand in the end grain of the main member.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="side grain",
            ),
            Param(
                "toe_nail",
                "yes: toe-nails.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="straight",
            ),
            NDS_FACTOR,
            Param(
                "force",
                "Load on the joint.",
                unit="kN",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="capacity only",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1. 0 without a force.", "1", "U"),
            Output("design_load", "Adjusted lateral design value of the whole group.", "kN", "P_r"),
            Output("adjusted_value", "Adjusted lateral design value of one fastener.", "kN", "Z'"),
            Output("group_factor", "Group action factor.", "1", "C_g"),
            Output(
                "geometry_factor", "Geometry factor: the smaller of the two for end distance and spacing.", "1", "C_Δ"
            ),
            Output("full_end_distance", "End distance for a geometry factor of 1.", "mm", "e_1"),
            Output("full_spacing", "Spacing for a geometry factor of 1.", "mm", "s_1"),
        ),
        formulas=(
            "Z' = Z·k_a·C_g·C_Δ·C_eg·C_tn, C_eg = 0.67, C_tn = 0.83",
            "C_g = m·(1 - m^(2n))/(n·((1 + R_EA·m^n)·(1 + m) - 1 + m^(2n)))·(1 + R_EA)/(1 - m)",
            "m = u - √(u² - 1), u = 1 + γ·s/2·(1/(E_m·A_m) + 1/(E_s·A_s))",
            "R_EA = min(E_s·A_s/(E_m·A_m), E_m·A_m/(E_s·A_s))",
            "γ = 180000·D^1.5 wood to wood, 270000·D^1.5 wood to metal (lb/in, in)",
            "C_Δ = min(end distance/full end distance, spacing/full spacing) ≤ 1",
        ),
        assumptions=(
            "All fasteners are alike and the rows are not staggered, or lie at least a quarter of the spacing apart.",
            "Across the grain the attached wood members are loaded along their own grain, which asks for a spacing of 4 D.",
        ),
        limitations=(
            NDS_JOINT_SCOPE,
            "The edge distance and the distance between rows of Tables 12.5.1C to 12.5.1F are not checked, nor the shear area for loads at an angle to the fastener.",
            "Both factors are 1 for fasteners below 1/4 in, whose distances must only prevent splitting.",
            "Net section and tear-out of the wood need their own check, J-7506.",
        ),
        sources=(
            nds2024(
                "11.3, 12.5, Tables 11.3.1, 12.5.1A, 12.5.1B",
                "Adjustment factors, group action factor and geometry factor.",
            ),
        ),
        related=(
            "mechanical/J-7501",
            "mechanical/J-7502",
            "mechanical/J-7506",
        ),
        formula=_formula,
    )
)
