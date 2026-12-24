"""mechanical/M-4713 — first dimensions of a gearbox housing by rules of thumb."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-4713"
IITM = Source(
    title="K. Gopinath and M. M. Mayuram, Machine Design II, module 2, lecture 16, item 9: gear box housing design",
    publisher="Indian Institute of Technology Madras (NPTEL)",
    license_status="method_cited",
    section="Equations 16.6 to 16.11 and table 16.5",
    url="https://archive.nptel.ac.in/content/storage2/courses/112106137/pdf/2_16.pdf",
    note="Read on 2026-12-23.",
)
NNGASU = Source(
    title="Yu. A. Serov and B. P. Semenov, Design of a gear reducer (in Russian)",
    publisher="Nizhny Novgorod State University of Architecture and Civil Engineering, 2010",
    license_status="method_cited",
    section="17.2, housing of a reducer with one pair of cylindrical gears",
    url="https://bibl.nngasu.ru/electronicresources/uch-metod/handling_equipment/4803.pdf",
    note="Read on 2026-12-23: only the wall thickness 0.025·a + 1 mm, at least 7 mm, is used.",
)
# share of the largest dimension for soft and for case hardened gears, constant in mm, flange and bolt over the wall
KINDS = {
    "cast_iron": (0.007, 0.010, 6.0, 1.5, 1.2),
    "cast_steel": (0.005, 0.007, 4.0, 1.5, 1.2),
    "welded": (0.004, 0.005, 4.0, 2.0, 1.5),
}
BOLTS = (10, 12, 16, 20, 24, 30, 36, 42, 48, 56, 64, 72, 80, 90, 100)


def _bolt(need: float) -> float:
    size = next((b for b in BOLTS if b >= need * (1 - 1e-9)), None)
    if size is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the rule asks for a bolt of {need:.0f} mm, above M100.",
            hint="These rules are for gearboxes of ordinary size. Design the bolts of such a box from their loads.",
        )
    return float(size)


def _formula(v, ctx):
    torque, kind = v["output_torque"], v["construction"]
    soft, hard, constant, flange, screw = KINDS[kind]
    walls = {}
    if kind == "cast_iron":
        walls["wall_by_torque"] = max(2.0 * (0.1 * torque) ** 0.25, 6.0)
        if v["center_distance"] is not None:
            walls["wall_by_center_distance"] = max(0.025 * v["center_distance"] + 1.0, 7.0)
    elif v["center_distance"] is not None:
        ctx.warn("center_distance_unused", "The rule with the center distance is for cast iron only and is not used.")
    if v["largest_dimension"] is not None:
        share = hard if v["gears"] == "case_hardened" else soft
        walls["wall_by_size"] = share * v["largest_dimension"] + constant
    if not walls:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: largest_dimension is needed for a {kind} housing.",
            hint="The rule with the torque is for cast iron only. Give the largest dimension of the housing.",
        )
    wall = max(walls.values())
    if wall > 1.5 * min(walls.values()) * (1 + 1e-9):
        ctx.warn(
            "rules_differ",
            "The rules for the wall differ by more than half. The thickest wall is used; compare it with built boxes.",
        )
    cover, base = max(torque ** (1 / 3), 10.0), max((2.0 * torque) ** (1 / 3), 12.0)
    m_cover, m_base = _bolt(cover), _bolt(base)
    out = {
        "wall_thickness": wall,
        **walls,
        "cover_thickness": 0.9 * wall,
        "flange_thickness": flange * wall,
        "cover_bolt": m_cover,
        "foundation_bolt": m_base,
        "cover_bolt_calculated": cover,
        "foundation_bolt_calculated": base,
        "flange_screw_by_wall": screw * wall,
        "foundation_flange_thickness": 1.5 * m_base,
        "cover_flange_width_least": 2.1 * m_cover,
        "cover_flange_width_largest": 2.5 * m_cover,
        "base_flange_width_least": 2.1 * m_base,
        "base_flange_width_largest": 2.5 * m_base,
        "bolt_spacing_least": 6.0 * m_cover,
        "bolt_spacing_largest": 10.0 * m_cover,
        "gear_gap": 15.0,
    }
    if v["bearing_outside_diameter"] is not None:
        out["bearing_boss_diameter"] = 1.2 * v["bearing_outside_diameter"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gearbox housing dimensions by rules of thumb",
        version="1.0.0",
        summary="First sizes of a cast or welded gearbox housing: wall and cover, flanges, cover and foundation bolts, bearing boss "
        "and the gap beside the gears.",
        keywords=(
            "gearbox housing design",
            "gearbox wall thickness",
            "reducer housing dimensions",
            "gearbox foundation bolt size",
            "gearbox flange thickness",
            "gear case design rules",
            "减速器箱体 结构尺寸",
            "减速器箱体 壁厚",
            "箱座壁厚",
            "地脚螺栓直径 减速器",
            "箱盖壁厚",
            "齿轮箱 箱体设计",
        ),
        inputs=(
            positive("output_torque", "Torque of the slow shaft.", "N*m", "T"),
            Param(
                "construction",
                "Way the housing is made.",
                kind="choice",
                choices=tuple(KINDS),
                default="cast_iron",
                default_reason="the usual housing of a standard gearbox",
            ),
            optional(
                "center_distance", "Center distance of the slow gear pair, for a second rule with cast iron.", "mm", "a"
            ),
            optional("largest_dimension", "Largest outside dimension of the housing, for the rule by size.", "mm", "L"),
            Param(
                "gears",
                "Hardness of the gears; it only counts for the rule by size.",
                kind="choice",
                choices=("not_case_hardened", "case_hardened"),
                default="case_hardened",
                default_reason="gives the thicker wall",
            ),
            optional("bearing_outside_diameter", "Outside diameter of the largest bearing.", "mm", "D_b"),
        ),
        outputs=(
            Output("wall_thickness", "Wall of the lower half: the largest value of the rules.", "mm", "s"),
            Output("cover_thickness", "Wall of the cover.", "mm", "s_c"),
            Output("flange_thickness", "Flange between the two halves.", "mm", "s_f"),
            Output("cover_bolt", "Standard bolt that holds the cover.", "mm", "d"),
            Output("foundation_bolt", "Standard foundation bolt.", "mm", "d_f"),
            Output("foundation_flange_thickness", "Least thickness of the foundation flange.", "mm", "s_ff"),
            Output("cover_flange_width_least", "Least width of the flange between the halves.", "mm", "w_1"),
            Output("cover_flange_width_largest", "Usual largest width of this flange.", "mm", "w_2"),
            Output("base_flange_width_least", "Least width of the foundation flange.", "mm", "w_f1"),
            Output("base_flange_width_largest", "Usual largest width of the foundation flange.", "mm", "w_f2"),
            Output("bolt_spacing_least", "Closest usual spacing of the cover bolts.", "mm", "t_1"),
            Output("bolt_spacing_largest", "Widest usual spacing of the cover bolts.", "mm", "t_2"),
            Output("bearing_boss_diameter", "Outside diameter of the bearing boss.", "mm", "D_h"),
            Output("gear_gap", "Least gap between a gear and the side wall.", "mm", "e"),
            Output("wall_by_torque", "Wall from the torque.", "mm", "s_T", True),
            Output("wall_by_center_distance", "Wall from the center distance.", "mm", "s_a", True),
            Output("wall_by_size", "Wall from the largest dimension.", "mm", "s_L", True),
            Output("cover_bolt_calculated", "Cover bolt before rounding up.", "mm", "d_calc", True),
            Output("foundation_bolt_calculated", "Foundation bolt before rounding up.", "mm", "d_f,calc", True),
            Output("flange_screw_by_wall", "Flange screw by the other rule, from the wall.", "mm", "d_s", True),
        ),
        formulas=(
            "s_T = 2·(0.1·T)^0.25 ≥ 6 mm (cast iron, T in N·m)",
            "s_a = 0.025·a + 1 mm ≥ 7 mm (cast iron)",
            "s_L = k·L + c: k = 0.007 or 0.010, c = 6 mm for cast iron; 0.005 or 0.007, 4 mm for cast steel; 0.004 or 0.005, 4 mm welded",
            "s = max(s_T, s_a, s_L), s_c = 0.9·s, s_f = 1.5·s (welded: 2·s)",
            "d = T^(1/3) ≥ 10 mm, d_f = (2·T)^(1/3) ≥ 12 mm, rounded up to a standard size",
            "s_ff = 1.5·d_f, w = 2.1·d to 2.5·d, t = 6·d to 10·d, D_h = 1.2·D_b",
        ),
        assumptions=("Gearbox of ordinary size with a split housing on feet.",),
        limitations=(
            "These are rules of thumb for the first drawing. They do not replace a check of stiffness, strength, noise and heat.",
            "Other textbooks give other factors. Room for the wrench may ask for wider flanges.",
            "The number of foundation bolts is not given; their load has to be checked.",
        ),
        sources=(IITM, NNGASU),
        related=("mechanical/M-4712", "mechanical/M-4704", "mechanical/M-4201"),
        formula=_formula,
    )
)
