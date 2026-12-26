"""mechanical/J-7207 — dowelled joint in timber (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    BOLT_WOOD,
    EC5_SCOPE,
    GAMMA_JOINT,
    GRAIN_ANGLE,
    K_MOD,
    RHO_K,
    TENSILE_K,
    bolts_in_row,
    ec5_embedment,
    en1995,
    missing,
    yield_part,
    yield_plus_rope,
)

CALC_ID = "mechanical/J-7207"


def _formula(v, ctx):
    diameter, thick = v["diameter"], v["side_thickness"]
    _, _, strength = ec5_embedment(v["density"], diameter, v["angle"], v["wood"])
    moment = 0.3 * v["tensile_strength"] * diameter**2.6
    crush = strength * thick * diameter
    if v["layout"] == "plate":
        turn = crush * (math.sqrt(2.0 + 4.0 * moment / (strength * diameter * thick**2)) - 1.0)
        modes = [(6, crush, False), (7, turn, False), (8, 2.3 * math.sqrt(moment * strength * diameter), False)]
    else:
        if v["middle_thickness"] is None:
            raise missing(CALC_ID, "three timber members need middle_thickness.", "Give the middle thickness.")
        modes = [
            (7, crush, False),
            (8, 0.5 * strength * v["middle_thickness"] * diameter, False),
            (9, yield_part(strength, thick, diameter, moment, 1.0), False),
            (10, 1.15 * math.sqrt(2.0 * moment * strength * diameter), False),
        ]
    mode, plane, _ = yield_plus_rope(modes, "dowel", 0.0)
    count = bolts_in_row(v["dowels_in_row"], v["spacing"], diameter, v["angle"])
    least = (3.0 + 2.0 * math.cos(math.radians(v["angle"]))) * diameter
    if v["dowels_in_row"] > 1 and v["spacing"] < least * (1.0 - 1e-9):
        ctx.warn("too_close", "The dowels stand closer along the grain than Table 8.5 allows.")
    design = 2.0 * v["rows"] * count * v["modification_factor"] * plane / v["material_factor"] / 1000.0
    if v["force"] > design * (1.0 + 1e-9):
        ctx.warn("overloaded", "The joint is not strong enough.")
    return {
        "design_capacity": design,
        "utilization": v["force"] / design,
        "plane_capacity": plane / 1000.0,
        "mode": mode,
        "effective_number": count,
        "embedment_strength": strength,
        "yield_moment": moment,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Dowelled joint in timber (Eurocode 5)",
        version="1.0.0",
        summary="Design capacity of a group of steel dowels in timber with a slotted-in steel plate or three timber members.",
        keywords=(
            "dowel",
            "slotted-in plate",
            "dowel group",
            "圆钢销",
            "销连接",
            "内插钢板",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "layout",
                "plate: a steel plate in a slot in the middle. timber: three timber members of the same wood and direction.",
                kind="choice",
                choices=("plate", "timber"),
            ),
            Param(
                "diameter",
                "Diameter of the dowel.",
                unit="mm",
                symbol="d",
                hard_min=6.0,
                hard_min_exclusive=True,
                hard_max=30.0,
            ),
            TENSILE_K,
            RHO_K,
            Param(
                "side_thickness",
                "Thickness of the timber on each side of the plate, or of an outer member.",
                unit="mm",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "middle_thickness",
                "Thickness of the middle timber member. Needed without a plate.",
                unit="mm",
                symbol="t_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("rows", "Rows of dowels side by side.", symbol="r", hard_min=1.0, whole=True),
            Param("dowels_in_row", "Dowels in a row along the grain.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "spacing",
                "Distance of the dowels along the grain.",
                unit="mm",
                symbol="a_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GRAIN_ANGLE,
            BOLT_WOOD,
            K_MOD,
            GAMMA_JOINT,
            Param(
                "force",
                "Design force on the joint. Brings the utilization.",
                unit="kN",
                symbol="F_J",
                required=False,
                default=0.0,
                default_reason="only the capacity is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("design_capacity", "Design capacity of the group.", "kN", "F_v,d"),
            Output("utilization", "Utilization of the joint, 0 without a force.", "1", "U"),
            Output("plane_capacity", "Characteristic capacity of one dowel per shear plane.", "kN", "F_v,k"),
            Output(
                "mode",
                "Mode that governs: 6 to 8 for (f), (g), (h) with a plate, 7 to 10 for (g), (h), (j), (k) of timber.",
                "1",
                "m",
            ),
            Output("effective_number", "Effective number of dowels in a row.", "1", "n_ef"),
            Output("embedment_strength", "Characteristic embedment strength.", "MPa", "f_h"),
            Output("yield_moment", "Characteristic yield moment.", "N*mm", "M_y"),
        ),
        formulas=(
            "F_v,d = 2·r·n_ef·k_mod·F_v,k/γ_M",
            "plate: F_v,k = min(f_h·t_1·d, f_h·t_1·d·(√(2 + 4·M_y/(f_h·d·t_1²)) - 1), 2.3·√(M_y·f_h·d))",
            "timber: F_v,k = min(f_h·t_1·d, 0.5·f_h·t_2·d, 0.35·f_h·t_1·d·(√(4 + 12·M_y/(f_h·d·t_1²)) - 1), 1.15·√(2·M_y·f_h·d))",
            "M_y = 0.3·f_u·d^2.6, n_ef = min(n, n^0.9·(a_1/(13·d))^0.25) along the grain",
        ),
        assumptions=(
            "Every dowel has two shear planes and goes through the whole joint.",
            "Dowels have no rope effect.",
        ),
        limitations=(
            EC5_SCOPE,
            "The dowels fit tightly; holes in the timber are not larger than the dowel.",
            "Check the plate to EN 1993, tear-out with mechanical/J-7211 and splitting with J-7210.",
            "Other distances are in mechanical/J-7212.",
        ),
        sources=(
            en1995(
                "8.6, 8.5.1, 8.2.2, 8.2.3", "Dowels follow the rules for bolts; equations 8.7, 8.11 and 8.30 to 8.35."
            ),
        ),
        related=(
            "mechanical/J-7202",
            "mechanical/J-7206",
            "mechanical/J-7211",
            "mechanical/J-7212",
        ),
        formula=_formula,
    )
)
