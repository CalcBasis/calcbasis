"""mechanical/G-8002 — GB 50017 horizontal displacement limits of steel structures."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8002"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="Annex B.2.1 to B.2.3, Tables B.2.1-1, B.2.1-2 and B.2.2",
    note="Single-storey structures under characteristic wind: column top displacement H/150 without and "
    "H/400 with an overhead crane; without a crane H/240 with masonry walls, and H/60 with light steel "
    "cladding up to 18 m height; with a crane H/180 up to 18 m height with a light roof and a "
    "floor-operated crane of at most 20 t and classes A1 to A5. Columns under the horizontal load of one "
    "largest crane, at the top of the crane girder: workshop column transverse H_c/1250 by plane analysis "
    "and H_c/2000 by space analysis, open gantry column transverse H_c/2500, longitudinal H_c/4000; 90 % "
    "of these for workshop columns with A8 cranes. Multi-storey under wind: 1/400 with a crane; without: "
    "frames and braced frames 1/250, side frame-bents 1/250, vertical frame-bents 1/150 for the bent and "
    "1/250 for the frame; 1/250 under frequent earthquake. High-rise: 1/250 under wind and frequent "
    "earthquake. Method cited; text not reproduced. Checked against a public online copy of the text of "
    "GB 50017-2017 on 2026-12-19.",
)

# case -> (denominator of the limit, largest building height in mm or None, A8 reduction allowed)
CASES = {
    "single_storey_no_crane": (150.0, None, False),
    "single_storey_with_crane": (400.0, None, False),
    "single_storey_no_crane_masonry_walls": (240.0, None, False),
    "single_storey_no_crane_light_cladding": (60.0, 18000.0, False),
    "single_storey_light_floor_operated_crane": (180.0, 18000.0, False),
    "crane_load_workshop_transverse_plane": (1250.0, None, True),
    "crane_load_workshop_transverse_space": (2000.0, None, True),
    "crane_load_gantry_transverse": (2500.0, None, False),
    "crane_load_longitudinal": (4000.0, None, True),
    "multi_storey_with_crane": (400.0, None, False),
    "multi_storey_frame": (250.0, None, False),
    "multi_storey_side_frame_bent": (250.0, None, False),
    "multi_storey_vertical_frame_bent_bent_part": (150.0, None, False),
    "multi_storey_vertical_frame_bent_frame_part": (250.0, None, False),
    "multi_storey_frequent_earthquake": (250.0, None, False),
    "high_rise": (250.0, None, False),
}


def limit(case: str, height: float, a8_crane: bool = False) -> float:
    denominator, _, reducible = CASES[case]
    return height / denominator * (0.9 if a8_crane and reducible else 1.0)


def _formula(v, ctx):
    case = v["case"]
    denominator, ceiling, reducible = CASES[case]
    a8 = v["a8_crane"] == "yes"
    if a8 and not reducible:
        raise CalcError(
            "invalid_value",
            "The 90 % reduction for A8 cranes applies to workshop columns under crane load only.",
            hint="Set a8_crane to no for this case.",
        )
    if ceiling is not None and v["height"] > ceiling:
        raise CalcError(
            "out_of_scope",
            "This relaxed limit applies to buildings up to 18 m high.",
            hint="Use the general single-storey case.",
        )
    allowed = limit(case, v["height"], a8)
    out = {"limit_denominator": v["height"] / allowed, "allowable_displacement": allowed}
    if v["displacement"] is not None:
        out["utilisation"] = v["displacement"] / allowed
        out["displacement_ratio"] = v["height"] / v["displacement"]
        if out["utilisation"] > 1.0 + 1e-12:
            ctx.warn("limit_exceeded", "The displacement exceeds the limit of Annex B.2.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Horizontal displacement limits of steel structures (GB 50017)",
        version="1.0.0",
        summary=(
            "Allowable column top displacement of single-storey steel structures under wind, column "
            "displacement under crane horizontal load and storey drift of multi-storey and high-rise steel "
            "structures per GB 50017 Annex B.2, with a check of a given displacement."
        ),
        keywords=(
            "GB 50017 drift limit steel structure",
            "column top displacement wind H/150 H/400",
            "storey drift angle 1/250 steel frame",
            "crane horizontal load column displacement limit",
            "钢结构 侧移限值",
            "柱顶水平位移容许值",
            "层间位移角 1/250",
            "吊车水平荷载 柱水平位移",
        ),
        inputs=(
            Param("case", "Structure and load case of Annex B.2.", kind="choice", choices=tuple(CASES)),
            Param(
                "height",
                "Column height H, height H_c from the foundation top to the top of the crane girder, or the "
                "storey height, as the case requires.",
                unit="mm",
                symbol="H",
                **_POS,
            ),
            Param(
                "displacement",
                "Calculated horizontal displacement or storey drift.",
                unit="mm",
                symbol="u",
                required=False,
                **_POS,
            ),
            Param(
                "a8_crane",
                "Workshop with cranes of class A8 (crane load cases only).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="The tabulated limits apply without the reduction unless A8 cranes are present.",
            ),
        ),
        outputs=(
            Output("allowable_displacement", "Allowable horizontal displacement.", "mm", "[u]"),
            Output("limit_denominator", "Height divided by the allowable displacement.", "1", "H/[u]"),
            Output("utilisation", "Displacement divided by its allowable value.", "1", "u/[u]"),
            Output("displacement_ratio", "Height divided by the calculated displacement.", "1", "H/u"),
        ),
        formulas=(
            "[u] = H/k, with k from Annex B.2 for the case",
            "workshop columns with A8 cranes under crane load: [u] = 0.9·H_c/k",
        ),
        assumptions=(
            "Displacements are elastic values under characteristic loads.",
            "For the crane cases the load is the horizontal load of one largest crane from the loading code.",
        ),
        limitations=(
            "The standard allows some relaxation for light cladding, flexible envelopes and buildings without "
            "walls, and asks for tighter drift with demanding finishes; those judgements are not made here.",
            "Large-span structures (B.2.4) and deflection of beams (B.1) are not covered.",
            "The longitudinal limit also suits workshop columns with A6 cranes.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-9105", "mechanical/G-8006"),
        formula=_formula,
    )
)
