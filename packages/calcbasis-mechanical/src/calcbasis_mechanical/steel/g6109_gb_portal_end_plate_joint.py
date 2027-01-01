"""mechanical/G-6109 — bolted end-plate joint of a portal frame, GB 51022 clause 10.2.7."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6109"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    nt, b, f = v["bolt_tension_capacity"] * 1e3, v["plate_width"], v["plate_strength"]
    ew, ef = v["web_distance"], v["flange_distance"]
    joint = v["end_plate"]
    zones = {}
    if joint == "extended":
        zones["cantilever_thickness"] = sqrt(6.0 * ef * nt / (b * f))
        zones["two_edge_thickness"] = sqrt(6.0 * ef * ew * nt / ((ew * b + 2.0 * ef * (ef + ew)) * f))
    else:
        zones["two_edge_thickness"] = sqrt(12.0 * ef * ew * nt / ((ew * b + 4.0 * ef * (ef + ew)) * f))
    if v["bolt_pitch"] is not None:
        zones["unstiffened_thickness"] = sqrt(3.0 * ew * nt / ((0.5 * v["bolt_pitch"] + ew) * f))
    if v["rib_width"] is not None:
        zones["three_edge_thickness"] = sqrt(6.0 * ef * ew * nt / ((ew * (b + 2.0 * v["rib_width"]) + 4.0 * ef**2) * f))
    needed = max(16.0, 0.8 * v["bolt_diameter"], *zones.values())
    out = zones | {"needed_thickness": needed}
    if v["plate_thickness"] is not None:
        out["plate_use"] = (needed / v["plate_thickness"]) ** 2
        if v["plate_thickness"] < needed:
            ctx.warn("plate_too_thin", f"The end plate needs {needed:.1f} mm.")
    if v["web_thickness"] is not None:
        pull = max(0.4 * v["bolt_preload"], v["second_row_tension"]) * 1e3
        out["web_stress"] = pull / (ew * v["web_thickness"])
        out["web_use"] = out["web_stress"] / v["web_strength"]
        if out["web_use"] > 1.0:
            ctx.warn("web_overstressed", "The web beside the bolts is overstressed. Add a rib or thicken the web.")
    sizes = [v["panel_width"], v["panel_depth"], v["panel_thickness"]]
    if any(x is not None for x in sizes):
        if None in sizes:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the panel zone needs its width, depth and thickness. No result is returned.",
                hint="Enter all three sizes of the panel zone, or none.",
            )
        out["panel_shear_stress"] = v["moment"] * 1e6 / (sizes[0] * sizes[1] * sizes[2])
        out["panel_use"] = out["panel_shear_stress"] / v["panel_shear_strength"]
        if out["panel_use"] > 1.0:
            ctx.warn("panel_overstressed", "The panel zone is overstressed. Thicken it or add diagonal stiffeners.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="End-plate joint of a portal frame (GB 51022)",
        version="1.0.0",
        summary="Thickness of the end plate of a gabled portal frame from the support of each bolt zone, with the web beside the bolts and the shear in the panel zone, GB 51022-2015 clause 10.2.7.",
        keywords=(
            "GB 51022 10.2.7",
            "portal frame end plate thickness",
            "gabled frame bolted joint",
            "end plate zone cantilever two edge three edge",
            "knee joint panel zone shear",
            "门式刚架端板厚度",
            "端板连接 支承条件",
            "伸臂类区格",
            "两邻边支承",
            "三边支承",
            "节点域剪应力",
            "刚架梁柱端板节点",
        ),
        inputs=(
            Param(
                "end_plate",
                "extended: a bolt row outside the flange. flush: the plate ends at the flange.",
                kind="choice",
                choices=("extended", "flush"),
            ),
            Param(
                "bolt_tension_capacity",
                "Design tension capacity of one high-strength bolt.",
                unit="kN",
                symbol="N_t",
                **_POS,
            ),
            Param("bolt_diameter", "Diameter of the bolts.", unit="mm", symbol="d", **_POS, metric_thread=True),
            Param("bolt_preload", "Design preload of one bolt.", unit="kN", symbol="P", **_POS),
            Param(
                "web_distance", "Distance from the bolt centre to the face of the web.", unit="mm", symbol="e_w", **_POS
            ),
            Param(
                "flange_distance",
                "Distance from the bolt centre to the face of the flange or rib.",
                unit="mm",
                symbol="e_f",
                **_POS,
            ),
            Param("plate_width", "Width of the end plate.", unit="mm", symbol="b", **_POS),
            Param("plate_strength", "Design strength of the end plate steel.", unit="MPa", symbol="f_p", **_POS),
            Param(
                "bolt_pitch",
                "Spacing of the inner bolt rows beside a web without ribs. Leave out when there are none.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "rib_width",
                "Width of the ribs, for bolts between a flange and a rib. Leave out when there are none.",
                unit="mm",
                symbol="b_s",
                required=False,
                **_POS,
            ),
            Param(
                "plate_thickness", "Chosen thickness of the end plate.", unit="mm", symbol="t", required=False, **_POS
            ),
            Param(
                "web_thickness",
                "Thickness of the web of the beam or column beside the bolts.",
                unit="mm",
                symbol="t_w",
                required=False,
                **_POS,
            ),
            Param(
                "web_strength",
                "Design strength of the web steel.",
                unit="MPa",
                symbol="f_w",
                default=215.0,
                default_reason="Q235 up to 16 mm; enter the value of the steel used.",
                **_POS,
            ),
            Param(
                "second_row_tension",
                "Tension in one bolt of the second row inside the flange.",
                unit="kN",
                symbol="N_t2",
                default=0.0,
                default_reason="Below 0.4 times the preload, which then governs.",
                hard_min=0.0,
            ),
            Param(
                "moment",
                "Moment on the joint. At a middle column, the sum of the two beam moments with their signs.",
                unit="kN*m",
                symbol="M",
                default=0.0,
                default_reason="Only used with the sizes of the panel zone.",
                hard_min=0.0,
            ),
            Param("panel_width", "Width of the panel zone.", unit="mm", symbol="d_c", required=False, **_POS),
            Param(
                "panel_depth", "Depth of the beam end or panel zone.", unit="mm", symbol="d_b", required=False, **_POS
            ),
            Param("panel_thickness", "Thickness of the panel zone.", unit="mm", symbol="t_c", required=False, **_POS),
            Param(
                "panel_shear_strength",
                "Shear design strength of the panel zone steel.",
                unit="MPa",
                symbol="f_v",
                default=125.0,
                default_reason="Q235 up to 16 mm; enter the value of the steel used.",
                **_POS,
            ),
        ),
        outputs=(
            Output("needed_thickness", "Least thickness of the end plate.", "mm", "t_n"),
            Output("plate_use", "Needed over chosen strength of the plate.", "1", "(t_n/t)²"),
            Output("cantilever_thickness", "Thickness for the bolts outside the flange.", "mm", "t_1"),
            Output("two_edge_thickness", "Thickness for the bolts between flange and web.", "mm", "t_2"),
            Output("unstiffened_thickness", "Thickness for the inner bolts beside the web.", "mm", "t_3"),
            Output("three_edge_thickness", "Thickness for bolts between flange, web and rib.", "mm", "t_4"),
            Output("web_stress", "Stress in the web beside the bolts.", "MPa", "σ_w"),
            Output("web_use", "Use of the web beside the bolts.", "1", "σ_w/f_w"),
            Output("panel_shear_stress", "Shear stress in the panel zone.", "MPa", "τ"),
            Output("panel_use", "Use of the panel zone.", "1", "τ/f_v"),
        ),
        formulas=(
            "t_1 = √(6·e_f·N_t/(b·f_p))",
            "t_3 = √(3·e_w·N_t/((0.5·a + e_w)·f_p))",
            "extended: t_2 = √(6·e_f·e_w·N_t/((e_w·b + 2·e_f·(e_f + e_w))·f_p))",
            "flush: t_2 = √(12·e_f·e_w·N_t/((e_w·b + 4·e_f·(e_f + e_w))·f_p))",
            "t_4 = √(6·e_f·e_w·N_t/((e_w·(b + 2·b_s) + 4·e_f²)·f_p))",
            "t_n = max(t_1, t_2, t_3, t_4, 16 mm, 0.8·d)",
            "σ_w = max(0.4·P, N_t2)/(e_w·t_w)",
            "τ = M/(d_b·d_c·t_c)",
        ),
        assumptions=(
            "The bolts work up to their tension capacity, so the plate does not depend on the moment.",
            "The shear of the panel zone is the couple of the flange forces over its area, from statics.",
        ),
        limitations=(
            "Bolts under tension and shear are checked apart, see G-6106 and the bolt pages.",
            "Rotational stiffness of the joint is not part of this page.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="GB 51022-2015, Technical code for steel structure of light-weight building with gabled frames (门式刚架轻型房屋钢结构技术规范)",
                publisher="Ministry of Housing and Urban-Rural Development of the PRC",
                url="https://www.yuanlin8.com/guifan/jiegou/45346c56.html",
                license_status="method_cited",
                section="10.2.7, formulas (10.2.7-1) to (10.2.7-5), (10.2.7-7) and (10.2.7-8)",
                note="Thickness of an end plate by bolt zone and strength of the web beside the bolts. The panel shear is derived here from statics. Method cited; text not reproduced. Text read from yuanlin8.com and the formulas from the images of a public online copy on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-6106",
            "mechanical/G-7208",
            "mechanical/G-8001",
        ),
        formula=_formula,
    )
)
