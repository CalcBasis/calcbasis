"""mechanical/G-7615 — V-load method for curved I-girder bridges, statics after section 4.6 of the FHWA analysis volume."""

from __future__ import annotations

from math import degrees

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7615"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    rows = v["girder_moments"]
    count = len(rows)
    radius, spacing, panels = v["radius"], v["girder_spacing"], int(v["panels"])
    moments = [row["moment"] for row in rows]
    total = sum(moments)
    panel = v["span"] / panels
    outer = 0.5 * (count - 1) * spacing
    if outer >= radius:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the radius is smaller than half the bridge width. No result is returned.",
            hint="Enter the radius of the bridge centreline in metres.",
        )
    squares = sum((outer - i * spacing) ** 2 for i in range(count))
    force = total * panel / radius * outer / squares
    # one V-load at each interior cross-frame, following the parabola of the moment diagram
    places = [i / panels for i in range(1, panels)]
    added = sum(2.0 * z * (1.0 - z) * min(z, 1.0 - z) for z in places) * force * v["span"]
    height = v["flange_distance"] / 1000.0
    # rows run from the inner to the outer girder
    final = [m + added * (2.0 * i / (count - 1) - 1.0) for i, m in enumerate(moments)]
    lateral = final[-1] * panel**2 / (v["lateral_constant"] * (radius + outer) * height)
    angle = v["span"] / radius
    if panel / radius > 0.1:
        ctx.warn("cross_frame_spacing", "L_b/R is above 0.1, the limit for curved I-girder bridges.")
    out = {
        "v_load": force,
        "added_moment": added,
        "outer_moment": final[-1],
        "inner_moment": final[0],
        "outer_ratio": final[-1] / moments[-1],
        "inner_ratio": final[0] / moments[0],
        "flange_lateral_moment": lateral,
        "bracing_coefficient": squares / outer / ((count - 1) * spacing),
        "cross_frame_distance": panel,
        "central_angle": degrees(angle),
    }
    if v["flange_width"] is not None and v["flange_thickness"] is not None:
        out["flange_lateral_stress"] = lateral * 1e6 * 6.0 / (v["flange_thickness"] * v["flange_width"] ** 2)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Curved I-girder bridge by the V-load method (simple span)",
        version="1.0.0",
        summary="Moments of the outer and inner girder of a curved bridge from the moments of straight girders: V-loads at the cross-frames, added moment, and the lateral bending of the flanges.",
        keywords=(
            "V-load method curved girder bridge",
            "curved steel I-girder approximate analysis",
            "load shifting outer girder curvature",
            "flange lateral bending moment curvature M d²/(10 R h)",
            "曲线钢梁桥 V-load 法",
            "弯桥 外侧主梁 弯矩增大",
            "曲线工字钢梁 横联 剪力 翼缘侧弯",
        ),
        inputs=(
            Param(
                "girder_moments",
                "Mid-span moment of each girder as a straight beam, from the inner to the outer girder. Use the arc length of each girder.",
                kind="table",
                symbol="M_i",
                fields=(Param("moment", "Moment as a straight beam.", unit="kN*m", symbol="M_p", **_POS),),
                min_rows=2,
                max_rows=20,
            ),
            Param("radius", "Radius of the bridge centreline.", unit="m", symbol="R", **_POS),
            Param("span", "Arc length of the span at the centreline.", unit="m", symbol="L", **_POS),
            Param(
                "panels",
                "Number of panels between cross-frames along the span.",
                unit="1",
                symbol="n_p",
                whole=True,
                hard_min=2.0,
                hard_max=100.0,
            ),
            Param("girder_spacing", "Spacing of the girders.", unit="m", symbol="S", **_POS),
            Param("flange_distance", "Distance between the flange centroids.", unit="mm", symbol="h", **_POS),
            Param(
                "lateral_constant",
                "Constant of the flange lateral moment.",
                unit="1",
                symbol="N",
                default=10.0,
                default_reason="Value of the analysis volume. Practice uses 10 or 12.",
                hard_min=8.0,
                hard_max=12.0,
            ),
            Param(
                "flange_width",
                "Width of the flange for the lateral stress.",
                unit="mm",
                symbol="b_f",
                required=False,
                **_POS,
            ),
            Param(
                "flange_thickness",
                "Thickness of the flange for the lateral stress.",
                unit="mm",
                symbol="t_f",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("outer_moment", "Moment of the outer girder.", "kN*m", "M_out"),
            Output("inner_moment", "Moment of the inner girder.", "kN*m", "M_in"),
            Output("outer_ratio", "Moment of the outer girder over its straight value.", "1", "η_out"),
            Output("inner_ratio", "Moment of the inner girder over its straight value.", "1", "η_in"),
            Output("v_load", "V-load on the outer girder at a mid-span cross-frame.", "kN", "V"),
            Output(
                "flange_lateral_moment",
                "Lateral moment of a flange of the outer girder at a cross-frame.",
                "kN*m",
                "M_lat",
            ),
            Output("flange_lateral_stress", "Lateral bending stress of the flange.", "MPa", "f_l"),
            Output(
                "added_moment", "Moment that the V-loads add to the outer girder.", "kN*m", "M_V", intermediate=True
            ),
            Output("bracing_coefficient", "Coefficient of the girder layout.", "1", "C", intermediate=True),
            Output("cross_frame_distance", "Distance between the cross-frames.", "m", "d", intermediate=True),
            Output("central_angle", "Angle of the span.", "deg", "θ", intermediate=True),
        ),
        formulas=(
            "d = L/n_p, x_o = (N_g − 1)·S/2",
            "V = ΣM_p·d/R·x_o/Σx² = ΣM_p·d/(R·C·D), D = (N_g − 1)·S",
            "V-load at the cross-frame at z·L: V·4·z·(1 − z)",
            "M_V = V·L·Σ 2·z·(1 − z)·min(z, 1 − z), z = i/n_p",
            "M_out = M_p,out + M_V, M_in = M_p,in − M_V",
            "M_lat = M_out·d²/[N·(R + x_o)·h]",
            "f_l = 6·M_lat/(t_f·b_f²)",
            "L_b/R ≤ 0.1",
        ),
        assumptions=(
            "The supports are radial and the ends are simple supports.",
            "The moment diagram of the straight girders is a parabola.",
            "The cross-frames are rigid. V-loads grow in a straight line from the centre of the bridge.",
            "The torsion of each open girder is carried by lateral bending of its flanges.",
        ),
        limitations=(
            "For a first design or as a check of a computer model. Skewed supports and flared layouts are not covered.",
            "Continuous spans need the V-loads on a continuous beam.",
            "V-loads from the added moments of a second round cancel, because their sum is zero.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "analysis",
                "4.5 and 4.6 (pages 33 to 35)",
                "The volume describes the free bodies. The formulas for V and M_V are worked out here by statics.",
            ),
            fhwa("behavior", "2.2.2 (Figure 8 and limit L_b/R = 0.1)"),
            fhwa("curved_i", "7.4.1.2 (lateral moment with N = 12)"),
        ),
        related=(
            "mechanical/G-7183",
            "mechanical/G-7184",
            "mechanical/G-7178",
        ),
        formula=_formula,
    )
)
