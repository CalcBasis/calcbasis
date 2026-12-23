"""mechanical/G-7624 — gusset plates of a steel truss bridge, AASHTO LRFD 6.14.2.8 after the FHWA superstructure manual."""

from __future__ import annotations

from math import cos, radians, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aashto_girder import column_strength
from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7624"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    t, plates, fy, fu = v["plate_thickness"], v["plates"], v["yield_strength"], v["tensile_strength"]
    width = v["whitmore_width"] or v["pattern_width"] + 2.0 * v["pattern_length"] / sqrt(3.0)
    gross, holes = width * t * plates, 1.0
    if v["holes"] == "punched":
        holes = 0.9
    out = {"whitmore_width_used": width}
    limits = {}
    if v["member"] == "compression":
        if v["middle_length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a compression member needs middle_length. No result is returned.",
                hint="Enter the distance from the middle of the Whitmore section to the nearest member fastener line.",
            )
        squash = fy * gross / 1000.0
        elastic = 3.29 * v["elastic_modulus"] * gross / (v["middle_length"] / t) ** 2 / 1000.0
        limits["buckling_resistance"] = v["compression_factor"] * column_strength(squash, elastic)
        out["elastic_buckling_load"] = elastic
        if v["partial_plane_length"] is not None:
            shear = v["shear_yield_factor"] * 0.58 * fy * v["partial_plane_length"] * t * plates * 0.88 / 1000.0
            limits["partial_shear_resistance"] = shear / cos(radians(v["partial_plane_angle"]))
        else:
            ctx.warn(
                "partial_shear_plane",
                "Diagonals in compression also need the partial shear plane: enter partial_plane_length.",
            )
    else:
        net = gross - v["holes_in_row"] * (v["hole_diameter"] or 0.0) * t * plates
        if net <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the holes take up the whole Whitmore width. No result is returned.",
                hint="Check holes_in_row and hole_diameter.",
            )
        limits["yield_resistance"] = v["tension_yield_factor"] * fy * gross / 1000.0
        limits["fracture_resistance"] = v["fracture_factor"] * fu * min(net, 0.85 * gross) * holes / 1000.0
        areas = [v["block_shear_gross"], v["block_shear_net"], v["block_tension_net"]]
        if all(a is not None for a in areas):
            pull = fu * areas[2]
            block = min(holes * (0.58 * fu * areas[1] + pull), 0.58 * fy * areas[0] + pull)
            limits["block_shear_resistance"] = v["block_factor"] * block * plates / 1000.0
        else:
            ctx.warn("block_shear", "Block shear is not checked: enter the three areas of the failure path.")
    resistance = min(limits.values())
    out |= limits | {"resistance": resistance}
    if v["member_force"] is not None:
        out["utilization"] = v["member_force"] / resistance
    if v["shear_plane_length"] is not None:
        area = v["shear_plane_length"] * t * plates
        taken = v["shear_plane_holes"] * (v["hole_diameter"] or 0.0) * t * plates
        shear = min(
            v["shear_yield_factor"] * 0.58 * fy * area * 0.88,
            v["shear_rupture_factor"] * 0.58 * holes * fu * (area - taken),
        )
        if shear <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the holes take up the whole shear plane. No result is returned.",
                hint="Check shear_plane_holes and hole_diameter.",
            )
        out["full_shear_resistance"] = shear / 1000.0
    out["edge_limit"] = 2.06 * t * sqrt(v["elastic_modulus"] / fy)
    if v["free_edge_length"] is not None and v["free_edge_length"] > out["edge_limit"]:
        ctx.warn("edge_stiffener", "The free edge is longer than the limit: stiffen it.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gusset plates of a steel truss bridge: Whitmore section, buckling and shear planes (AASHTO LRFD)",
        version="1.0.0",
        summary="Design resistance of the gusset plates at one member of a truss bridge joint: buckling and partial shear plane for compression, yielding, fracture and block shear for tension, and shear along a full plane.",
        keywords=(
            "AASHTO 6.14.2.8 truss gusset plate",
            "Whitmore section gusset plate bridge",
            "gusset plate partial shear plane",
            "gusset plate buckling Lmid truss bridge",
            "steel truss bridge joint design",
            "桁架桥 节点板 AASHTO Whitmore",
            "钢桁梁桥 节点板 压屈 剪切面",
            "惠特莫尔 有效宽度 桥梁节点板",
        ),
        inputs=(
            Param("member", "Force in the member.", kind="choice", choices=("compression", "tension")),
            Param("plate_thickness", "Thickness of one gusset plate.", unit="mm", symbol="t_g", **_POS),
            Param("yield_strength", "Yield strength of the gusset plate.", unit="MPa", symbol="F_y", **_POS),
            Param("tensile_strength", "Tensile strength of the gusset plate.", unit="MPa", symbol="F_u", **_POS),
            Param(
                "pattern_width",
                "Distance between the outer fastener lines of the member.",
                unit="mm",
                symbol="g",
                **_POS,
            ),
            Param(
                "pattern_length",
                "Length of the fastener pattern along the member, first to last row.",
                unit="mm",
                symbol="L_c",
                **_POS,
            ),
            Param(
                "whitmore_width",
                "Whitmore width when a plate edge cuts it off. Left out: g + 2·L_c·tan 30°.",
                unit="mm",
                symbol="w",
                required=False,
                **_POS,
            ),
            Param(
                "plates",
                "Number of gusset plates that share the force.",
                unit="1",
                symbol="n_p",
                default=2.0,
                default_reason="One plate on each side.",
                whole=True,
                hard_max=2.0,
                **_POS,
            ),
            Param(
                "member_force", "Factored axial force of the member.", unit="kN", symbol="P_u", required=False, **_POS
            ),
            Param(
                "middle_length",
                "Compression: distance from the middle of the Whitmore section to the nearest fastener line of another member, along the member.",
                unit="mm",
                symbol="L_mid",
                required=False,
                **_POS,
            ),
            Param(
                "partial_plane_length",
                "Compression: length of the partial shear plane along the adjoining fastener line.",
                unit="mm",
                symbol="L_v1",
                required=False,
                **_POS,
            ),
            Param(
                "partial_plane_angle",
                "Angle between the member and that plane.",
                unit="deg",
                symbol="θ",
                default=0.0,
                default_reason="Plane parallel to the member, the safe side.",
                hard_min=0.0,
                hard_max=80.0,
            ),
            Param(
                "holes_in_row",
                "Holes across the Whitmore width at the last row.",
                unit="1",
                symbol="n_h",
                default=0.0,
                default_reason="No holes entered: compression member.",
                whole=True,
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param("hole_diameter", "Hole diameter to take off.", unit="mm", symbol="d_h", required=False, **_POS),
            Param(
                "holes",
                "How the holes are made.",
                kind="choice",
                choices=("drilled", "punched"),
                default="drilled",
                default_reason="Drilled or subpunched and reamed.",
            ),
            Param(
                "block_shear_gross",
                "Tension: gross shear area of the block, one plate.",
                unit="mm^2",
                symbol="A_vg",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "block_shear_net",
                "Tension: net shear area of the block, one plate.",
                unit="mm^2",
                symbol="A_vn",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "block_tension_net",
                "Tension: net tension area of the block, one plate.",
                unit="mm^2",
                symbol="A_tn",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "shear_plane_length",
                "Length of a full shear plane through the gusset.",
                unit="mm",
                symbol="L_v2",
                required=False,
                **_POS,
            ),
            Param(
                "shear_plane_holes",
                "Holes on that plane.",
                unit="1",
                symbol="n_v",
                default=0.0,
                default_reason="No holes on the plane.",
                whole=True,
                hard_min=0.0,
                hard_max=200.0,
            ),
            Param(
                "free_edge_length", "Longest free edge of the plate.", unit="mm", symbol="L_e", required=False, **_POS
            ),
            Param(
                "compression_factor",
                "Resistance factor for gusset plate compression.",
                unit="1",
                symbol="φ_cg",
                default=0.75,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "shear_yield_factor",
                "Resistance factor for gusset plate shear yielding.",
                unit="1",
                symbol="φ_vy",
                default=0.8,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "shear_rupture_factor",
                "Resistance factor for shear rupture.",
                unit="1",
                symbol="φ_vu",
                default=0.8,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "tension_yield_factor",
                "Resistance factor for yielding in tension.",
                unit="1",
                symbol="φ_y",
                default=0.95,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "fracture_factor",
                "Resistance factor for fracture in tension.",
                unit="1",
                symbol="φ_u",
                default=0.8,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "block_factor",
                "Resistance factor for block shear.",
                unit="1",
                symbol="φ_bs",
                default=0.8,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
        ),
        outputs=(
            Output("resistance", "Design resistance at the member, all plates.", "kN", "P_r"),
            Output("utilization", "Member force over the resistance.", "1", "η"),
            Output("full_shear_resistance", "Shear resistance along the full plane, all plates.", "kN", "V_r"),
            Output("whitmore_width_used", "Width of the Whitmore section.", "mm", "w", intermediate=True),
            Output("buckling_resistance", "Buckling of the Whitmore section.", "kN", "P_cg", intermediate=True),
            Output("elastic_buckling_load", "Elastic buckling load.", "kN", "P_e", intermediate=True),
            Output(
                "partial_shear_resistance",
                "Member force at which the partial plane yields in shear.",
                "kN",
                "P_v",
                intermediate=True,
            ),
            Output("yield_resistance", "Yielding of the Whitmore section.", "kN", "P_y", intermediate=True),
            Output("fracture_resistance", "Fracture of the net Whitmore section.", "kN", "P_u,r", intermediate=True),
            Output("block_shear_resistance", "Block shear.", "kN", "P_bs", intermediate=True),
            Output("edge_limit", "Longest free edge without a stiffener.", "mm", "L_e,max", intermediate=True),
        ),
        formulas=(
            "w = g + 2·L_c·tan 30°, A_g = n_p·w·t_g",
            "P_e = 3.29·E·A_g/(L_mid/t_g)², P_o = F_y·A_g",
            "P_cg = φ_cg·0.658^(P_o/P_e)·P_o for P_e ≥ 0.44·P_o, otherwise φ_cg·0.877·P_e",
            "P_v = φ_vy·0.58·F_y·n_p·L_v1·t_g·0.88/cos θ",
            "P_y = φ_y·F_y·A_g",
            "P_u,r = φ_u·F_u·R_p·min(A_n, 0.85·A_g), R_p = 0.9 punched, 1.0 drilled",
            "P_bs = φ_bs·n_p·min[R_p·(0.58·F_u·A_vn + F_u·A_tn), 0.58·F_y·A_vg + F_u·A_tn]",
            "V_r = min(φ_vy·0.58·F_y·A_v·0.88, φ_vu·0.58·R_p·F_u·A_vn2)",
            "L_e,max = 2.06·t_g·√(E/F_y)",
        ),
        assumptions=(
            "Two gusset plates in parallel planes share the force equally. For one plate alone the rules have not been verified.",
            "The Whitmore section is not cut where it crosses the fastener lines of other members, only at plate edges.",
            "The part of the member force along the partial plane is P·cos θ, from statics.",
        ),
        limitations=(
            "Check each member of the joint and each possible shear plane. Fasteners, chord splices (mechanical/G-7625) and filler plates are checked apart.",
            "The manual says that the buckling and partial shear checks are often 25 % on the safe side, and up to 40 %.",
            "Verticals and continuous chords have no partial shear plane.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("superstructures", "6.6.7 (pages 6.980 to 6.991), 6.6.4.2.5.6 and 6.6.3.3.2.5"),),
        related=(
            "mechanical/G-7625",
            "mechanical/G-7626",
            "mechanical/G-6203",
        ),
        formula=_formula,
    )
)
