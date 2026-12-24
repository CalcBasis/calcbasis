"""mechanical/C-5409 — Spacing of movement joints in buildings, walls and tanks (GB/T 50010, GB 50069)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import gb50010
from ._gb import gb50069, positive, zero

CALC_ID = "mechanical/C-5409"
SCOPE = "Follows GB/T 50010-2010 (2024), table 8.1.1, and GB 50069-2002, 6.2.1 to 6.2.3."
BUILDING = {
    ("bent_frame", "precast"): (100.0, 70.0),
    ("frame", "precast"): (75.0, 50.0),
    ("frame", "cast"): (55.0, 35.0),
    ("shear_wall", "precast"): (65.0, 40.0),
    ("shear_wall", "cast"): (45.0, 30.0),
    ("retaining_wall", "precast"): (40.0, 30.0),
    ("retaining_wall", "cast"): (30.0, 20.0),
}
TANK = {
    ("brick", "rock"): (30.0, None),
    ("brick", "soil"): (40.0, None),
    ("stone", "rock"): (10.0, None),
    ("stone", "soil"): (15.0, None),
    ("plain_concrete", "rock"): (5.0, 8.0),
    ("plain_concrete", "soil"): (8.0, 15.0),
    ("precast", "rock"): (20.0, 30.0),
    ("precast", "soil"): (30.0, 40.0),
    ("cast", "rock"): (15.0, 20.0),
    ("cast", "soil"): (20.0, 30.0),
}


def _formula(v, ctx):
    tank = v["structure"] == "tank"
    if tank:
        spaces = TANK[v["material"], v["ground"]]
        covered = v["exposure"] == "covered"
        limit = spaces[1] if covered else spaces[0]
        if limit is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: GB 50069 gives no spacing for covered masonry tanks.",
                hint="Use the value for open air.",
            )
        gap = 20.0
    else:
        key = (v["structure"], v["material"])
        if key not in BUILDING:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the table has no value for {v['structure']} with {v['material']}.",
                hint="Buildings use precast or cast. A bent frame is precast.",
            )
        limit = BUILDING[key][0 if v["exposure"] == "covered" else 1]
        gap = 0.0
    result = {"allowed_spacing": limit}
    if v["length"] is not None:
        parts = max(math.ceil(v["length"] / limit - 1e-9), 1)
        result |= {
            "section_count": float(parts),
            "joint_count": float(parts - 1),
            "section_length": v["length"] / parts,
        }
    spacing = v["joint_spacing"]
    if spacing is not None:
        result["spacing_utilization"] = 100.0 * spacing / limit
        if spacing > limit * (1.0 + 1e-9):
            ctx.warn("joints_too_far", f"The joints are {spacing:.4g} m apart. The table gives {limit:.4g} m.")
    else:
        spacing = result.get("section_length", limit)
    if v["temperature_rise"] is not None:
        close = 1000.0 * v["expansion"] * v["temperature_rise"] * spacing
        result["joint_closing"] = close
        gap = max(gap, close / (v["filler_compression"] / 100.0))
        result["needed_joint_width"] = gap
    if v["joint_width"] is not None:
        if v["joint_kind"] == "settlement":
            gap = max(gap, 30.0) if tank else gap
        if v["joint_width"] < gap * (1.0 - 1e-9):
            ctx.warn("joint_too_narrow", f"The joint needs {gap:.4g} mm.")
    if v["temperature_fall"] is not None:
        result["joint_opening"] = 1000.0 * (v["expansion"] * v["temperature_fall"] + v["shrinkage"] * 1e-6) * spacing
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Spacing of movement joints in buildings, walls and tanks (GB/T 50010, GB 50069)",
        version="1.0.0",
        summary="Largest distance between expansion joints of concrete buildings, basement and retaining walls and of water tanks and channels, with the movement of the joint by temperature and shrinkage.",
        keywords=(
            "混凝土房子多长设伸缩缝",
            "how long can a building be without a joint",
            "expansion joint",
            "movement joint",
            "settlement joint",
            "joint spacing",
            "basement wall",
            "water tank",
            "channel",
            "retaining wall",
            "thermal movement",
            "伸缩缝间距",
            "伸缩缝",
            "沉降缝",
            "变形缝",
            "后浇带",
            "水池",
            "管沟",
            "地下室外墙",
            "GB 50010",
            "GB 50069",
        ),
        inputs=(
            Param(
                "structure",
                "bent_frame, frame and shear_wall for buildings, retaining_wall for retaining and basement walls, tank for water tanks, channels and other water works.",
                kind="choice",
                choices=("bent_frame", "frame", "shear_wall", "retaining_wall", "tank"),
            ),
            Param(
                "material",
                "precast or cast concrete. For a tank also plain_concrete, brick or stone.",
                kind="choice",
                choices=("precast", "cast", "plain_concrete", "brick", "stone"),
                default="cast",
                default_reason="most foundations are cast in place",
            ),
            Param(
                "exposure",
                "covered for indoors, in the soil or insulated. open for open air.",
                kind="choice",
                choices=("covered", "open"),
                default="open",
                default_reason="gives the closer joints, on the safe side",
            ),
            Param(
                "ground",
                "rock or soil below a tank.",
                kind="choice",
                choices=("rock", "soil"),
                default="rock",
                default_reason="gives the closer joints, on the safe side",
            ),
            positive("length", "Length of the structure, to split it into sections.", "m", "L", False),
            positive("joint_spacing", "Planned distance between the joints.", "m", "l_j", False),
            positive("joint_width", "Planned width of the joint.", "mm", "w_j", False),
            Param(
                "joint_kind",
                "expansion or settlement joint.",
                kind="choice",
                choices=("expansion", "settlement"),
                default="expansion",
                default_reason="usual joint",
            ),
            positive("temperature_rise", "Rise of the temperature after casting.", "delta_degC", "ΔT_u", False),
            positive("temperature_fall", "Fall of the temperature after casting.", "delta_degC", "ΔT_d", False),
            zero(
                "shrinkage",
                "Shrinkage of the concrete in millionths.",
                "1",
                "ε_s",
                "not counted, enter it for the opening of the joint",
            ),
            positive(
                "expansion",
                "Thermal expansion of the concrete.",
                "1/K",
                "α_c",
                default=1e-05,
                default_reason="value of GB/T 50010, 4.1.8",
            ),
            Param(
                "filler_compression",
                "Share of its width that the filler can be pressed together.",
                unit="percent",
                symbol="c_f",
                hard_min=1.0,
                hard_max=100.0,
                default=50.0,
                default_reason="half of the joint, ask the maker of the filler",
            ),
        ),
        outputs=(
            Output("allowed_spacing", "Largest distance between expansion joints by the table.", "m", "l_max"),
            Output("section_count", "Number of sections.", "1", "n_s"),
            Output("joint_count", "Number of joints.", "1", "n_j"),
            Output("section_length", "Length of each section.", "m", "l_s"),
            Output("spacing_utilization", "Planned distance over the distance of the table.", "percent", "η"),
            Output("joint_closing", "Closing of a joint by the rise of the temperature.", "mm", "Δ_c"),
            Output("joint_opening", "Opening of a joint by the fall of the temperature and shrinkage.", "mm", "Δ_o"),
            Output("needed_joint_width", "Width that the joint needs.", "mm", "w_min"),
        ),
        formulas=(
            "n_s = ⌈L/l_max⌉",
            "Δ_c = α_c·ΔT_u·l_j",
            "Δ_o = (α_c·ΔT_d + ε_s·10⁻⁶)·l_j",
            "w_min = max(20 mm, Δ_c/c_f) (tank)",
        ),
        assumptions=(
            "The sections move freely, so the whole movement goes into the joints. Friction of the ground makes it smaller.",
            "An expansion joint of a tank is at least 20 mm wide and a settlement joint 30 mm, through the base slab.",
        ),
        limitations=(
            SCOPE,
            "The tables are advice. A dry climate, a hot surface, high shrinkage or a tall core ask for closer joints, and late strips or other measures allow more (GB/T 50010, 8.1.2 and 8.1.3).",
            "The width from the closing is our own rule with the filler share as input.",
            "Between a tower and its podium a settlement joint needs the tower footing at least 2 m deeper (GB 50007, 8.4.20).",
        ),
        sources=(
            gb50010("Table 8.1.1", "Distance between expansion joints of concrete structures."),
            gb50069("6.2.1 to 6.2.3", "Distance and width of joints in water works."),
        ),
        related=(
            "mechanical/C-5305",
            "mechanical/C-5406",
            "mechanical/C-5301",
        ),
        formula=_formula,
    )
)
