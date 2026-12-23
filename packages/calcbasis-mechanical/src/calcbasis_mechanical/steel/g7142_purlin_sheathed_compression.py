"""mechanical/G-7142 — C- or Z-purlin in compression with a panel on one flange, AISI S100-16 I6.2.3 and I6.2.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_purlin import check_range, require
from ._aisi_s100 import E_STEEL, available, basis_param, s100

CALC_ID = "mechanical/G-7142"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    basis, area = v["design_basis"], v["area"]
    d, b, t = v["depth"], v["flange_width"], v["thickness"]
    seam = v["panel"] == "standing_seam"
    check_range(CALC_ID, "thickness", t, 1.37 if seam else None, 3.22, " mm")
    check_range(CALC_ID, "depth", d, 152.0, 305.0, " mm")
    check_range(CALC_ID, "depth over thickness", d / t, 70.0, 170.0)
    check_range(CALC_ID, "depth over flange width", d / b, 2.8, 5.0)
    check_range(CALC_ID, "flat width of the flange over thickness", v["flange_flat_width"] / t, 16.0, 50.0)
    out = {}
    if seam:
        if v["section_type"] != "Z" or basis == "LSD":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the standing seam rule covers Z-sections with LRFD or ASD only. No result is returned.",
                hint="Design the member between its braces with mechanical/G-7118.",
            )
        fy = require(CALC_ID, v["yield_strength"], "yield_strength", "Design yield stress of the purlin.")
        check_range(CALC_ID, "yield stress", fy, None, 483.0, " MPa")
        r = require(
            CALC_ID, v["tested_factor"], "tested_factor", "Take R from uplift tests of the roof system (AISI S908)."
        )
        k = 0.36 if d / t <= 90.0 else (0.72 - d / (250.0 * t) if d / t <= 130.0 else 0.20)
        out["slenderness_factor"] = k
        stress = k * r * fy
    else:
        a = require(
            CALC_ID,
            v["fastener_distance"],
            "fastener_distance",
            "Distance from the outer edge of the web to the screw.",
        )
        if a > b:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: fastener_distance is greater than the flange width. No result is returned.",
                hint="Measure it across the flange from the outer edge of the web.",
            )
        check_range(CALC_ID, "span", v["span"], None, 10.1, " m")
        if v["yield_strength"] is not None:
            check_range(CALC_ID, "yield stress", v["yield_strength"], 227.5, None, " MPa")
        x = a / b if v["section_type"] == "Z" else (b - a) / b
        c1 = 0.79 * x + 0.54
        c2 = 1.17 * 0.0394 * t + 0.93
        c3 = 0.0394 * (2.5 * b - 1.63 * d) + 22.8
        out |= {"fastener_ratio": x, "factor_1": c1, "factor_2": c2, "factor_3": c3}
        stress = c1 * c2 * c3 * E_STEEL / 29500.0
    out["nominal_stress"] = stress
    out["weak_axis_nominal"] = stress * area / 1e3
    weak = available(out["weak_axis_nominal"], basis, (0.85, 1.80, 0.80))
    out["weak_axis_strength"] = weak
    strong = v["strong_axis_strength"]
    out["available_strength"] = weak if strong is None else min(weak, strong)
    if strong is None:
        ctx.warn(
            "strong_axis_open", "Only the weak axis is covered. Enter strong_axis_strength to include the strong axis."
        )
    if v["axial_force"] is not None:
        out["utilisation"] = v["axial_force"] / out["available_strength"]
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The axial force is greater than the available strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="C- and Z-purlins in compression with a roof or wall panel on one flange (AISI S100)",
        version="1.0.0",
        summary=(
            "Axial strength of a cold-formed C- or Z-purlin or girt used as a strut, with one flange fastened to the panel: "
            "weak axis strength from the place of the screw and the size of the section, or from a tested factor under a standing seam."
        ),
        keywords=(
            "purlin axial compression one flange attached to panel",
            "strut purlin cold-formed through-fastened",
            "AISI S100 I6.2.3 weak axis strength",
            "girt compression wall sheathing",
            "standing seam Z-purlin axial strength kaf",
            "美标 AISI 檩条 兼作系杆 轴心受压",
            "单侧翼缘 屋面板 约束 檩条 受压承载力",
            "刚性系杆檩条 AISI S100",
        ),
        inputs=(
            basis_param(),
            Param(
                "panel",
                "Panel fastened through to the flange, or a standing seam roof.",
                kind="choice",
                choices=("through_fastened", "standing_seam"),
                default="through_fastened",
                default_reason="The common case for walls and roofs.",
            ),
            Param("section_type", "C-section or Z-section.", kind="choice", choices=("C", "Z")),
            Param("depth", "Depth of the section.", unit="mm", symbol="d", **_POS),
            Param("flange_width", "Width of the flange.", unit="mm", symbol="b", **_POS),
            Param("flange_flat_width", "Flat width of the flange between the bends.", unit="mm", symbol="w", **_POS),
            Param("thickness", "Thickness of the steel without coating.", unit="mm", symbol="t", **_POS),
            Param("area", "Full area of the section.", unit="mm^2", symbol="A", **_POS),
            Param("span", "Span of the member.", unit="m", symbol="L", **_POS),
            Param(
                "fastener_distance",
                "Panel fastened through: distance of the screw from the outer edge of the web.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "yield_strength",
                "Yield stress. Needed for a standing seam roof, else only checked against its limit.",
                unit="MPa",
                symbol="F_y",
                required=False,
                **_POS,
            ),
            Param(
                "tested_factor",
                "Standing seam roof: R from uplift tests.",
                unit="1",
                symbol="R",
                required=False,
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "strong_axis_strength",
                "Available strength for buckling about the strong axis, on the same design basis.",
                unit="kN",
                symbol="P_ax",
                required=False,
                **_POS,
            ),
            Param(
                "axial_force", "Compression, for the utilisation.", unit="kN", symbol="P", required=False, hard_min=0.0
            ),
        ),
        outputs=(
            Output("available_strength", "Available strength, the lower of both axes.", "kN", "P_a"),
            Output("weak_axis_strength", "Available strength about the weak axis.", "kN", "P_ay"),
            Output("weak_axis_nominal", "Nominal strength about the weak axis.", "kN", "P_n"),
            Output("utilisation", "Axial force over available strength.", "1", "P/P_a"),
            Output("nominal_stress", "Nominal stress on the full area.", "MPa", "P_n/A", intermediate=True),
            Output("fastener_ratio", "Place of the screw on the flange.", "1", "x", intermediate=True),
            Output("factor_1", "Factor of the place of the screw.", "1", "C_1", intermediate=True),
            Output("factor_2", "Factor of the thickness.", "1", "C_2", intermediate=True),
            Output("factor_3", "Factor of flange and depth.", "1", "C_3", intermediate=True),
            Output("slenderness_factor", "Standing seam: factor of d/t.", "1", "k_af", intermediate=True),
        ),
        formulas=(
            "Fastened through: P_n = C_1·C_2·C_3·A·E/29500, E = 203000 MPa, P_n in N",
            "C_1 = 0.79·x + 0.54, x = a/b (Z) or (b − a)/b (C)",
            "C_2 = 1.17·0.0394·t + 0.93",
            "C_3 = 0.0394·(2.5·b − 1.63·d) + 22.8 (mm)",
            "Standing seam: P_n = k_af·R·F_y·A",
            "k_af = 0.36 (d/t ≤ 90), 0.72 − d/(250·t) (d/t ≤ 130), 0.20 above",
            "P_ay = 0.85·P_n (LRFD), 0.80·P_n (LSD), P_n/1.80 (ASD)",
            "P_a = min(P_ay, P_ax)",
        ),
        assumptions=(
            "The load acts along the centroid. Flanges have edge stiffeners and are held sideways at the supports.",
            "Fastened through: steel panel, screws not more than 305 mm apart, rotational stiffness at least 10.3 kN/m per metre "
            "(AISI S901).",
            "Buckling about the strong axis is found apart, with the weak axis taken as braced.",
        ),
        limitations=(
            "Distortional buckling is inside the test-based rule and is not checked again.",
            "The standing seam rule applies in the United States and Mexico only.",
            "Bending at the same time needs the interaction check, for example mechanical/G-7128.",
        ),
        sources=(s100("I6.2.3, Appendix A I6.2.4"),),
        related=("mechanical/G-7118", "mechanical/G-7128", "mechanical/G-7141", "mechanical/G-7143"),
        formula=_formula,
    )
)
