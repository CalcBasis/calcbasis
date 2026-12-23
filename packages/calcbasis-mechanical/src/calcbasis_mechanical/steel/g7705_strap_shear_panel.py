"""mechanical/G-7705 — cold-formed shear panel with diagonal straps: strength, drift and stability, after TI 809-07."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._strap_panel import E_STEEL, strap_manual, strap_panel, strap_stress

CALC_ID = "mechanical/G-7705"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    area, cosine, sine = strap_panel(v)
    fy, _, fy_max, fu_max = strap_stress(v["strap_grade"])
    strength = area * fy * cosine / 1e3
    shear = v["storey_shear"] + v["torsion_shear"]
    onset = fy / E_STEEL * v["panel_height"] / (sine * cosine)
    elastic = onset * shear / strength
    drift = v["deflection_factor"] * elastic / v["importance_factor"]
    limit = v["drift_limit_ratio"] * v["panel_height"]
    out = {
        "strength_use": shear / (v["resistance_factor"] * strength),
        "drift_use": drift / limit,
        "design_strength": v["resistance_factor"] * strength,
        "yield_strength": strength,
        "stiffness": strength / onset,
        "yield_deflection": onset,
        "elastic_deflection": elastic,
        "storey_drift": drift,
        "drift_limit": limit,
        "greatest_yield_shear": area * fy_max * cosine / 1e3,
        "greatest_shear": area * fu_max * cosine / 1e3,
    }
    if v["gravity_load"] is not None:
        theta = v["gravity_load"] * drift / (shear * v["panel_height"] * v["deflection_factor"])
        top = min(0.25, 0.5 / v["deflection_factor"])
        out["stability_coefficient"] = theta
        out["stability_limit"] = top
        if theta > top:
            ctx.warn(
                "unstable",
                "The stability coefficient is above its limit. The storey may be unstable, so make it stiffer.",
            )
        elif theta > 0.10:
            out["storey_drift"] = drift / (1.0 - theta)
            out["drift_use"] = out["storey_drift"] / limit
            ctx.warn(
                "second_order",
                "The stability coefficient is above 0.10. The drift includes the factor 1/(1 − θ), and the forces of the storey need second-order effects too.",
            )
    if out["strength_use"] > 1.0:
        ctx.warn(
            "straps_too_weak",
            "The straps are too weak for the storey shear. Use wider or thicker straps, or more panels.",
        )
    if out["drift_use"] > 1.0:
        ctx.warn("too_much_drift", "The storey drift is above the limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel shear panel with diagonal straps: strength and drift, TI 809-07",
        version="1.0.0",
        summary="Lateral design strength, stiffness and seismic storey drift of a stud wall panel braced by flat diagonal straps, with the stability coefficient and the greatest shear that the straps can bring into the rest of the panel.",
        keywords=(
            "diagonal strap shear panel cold-formed steel",
            "TI 809-07 shear panel",
            "UFC 3-310-07A strap bracing",
            "flat strap X bracing stud wall drift",
            "strap braced panel storey drift",
            "冷弯薄壁 斜拉带 剪力墙 侧移",
            "轻钢墙 扁钢带 支撑 抗震",
            "TI 809-07 斜拉带墙板",
        ),
        inputs=(
            Param("panel_width", "Overall width of the panel.", unit="mm", symbol="W", **_POS),
            Param("panel_height", "Overall height of the panel.", unit="mm", symbol="H", **_POS),
            Param(
                "strap_grade",
                "Strap steel, ASTM A653: yield and tensile strength 228 and 310 MPa, or 345 and 448 MPa.",
                kind="choice",
                choices=("grade_33", "grade_50"),
            ),
            Param("strap_width", "Width of one strap.", unit="mm", symbol="b_s", **_POS),
            Param("strap_thickness", "Thickness of one strap without coating.", unit="mm", symbol="t_s", **_POS),
            Param(
                "strap_faces",
                "Panel faces with a diagonal strap.",
                kind="choice",
                choices=("1", "2"),
                default="2",
                default_reason="Straps on both faces give no eccentricity.",
            ),
            Param(
                "storey_shear",
                "Factored seismic shear of the storey that falls on this panel.",
                unit="kN",
                symbol="V_x",
                **_POS,
            ),
            Param(
                "torsion_shear",
                "Extra shear of this panel from the torsion of the building.",
                unit="kN",
                symbol="Q_t",
                default=0.0,
                default_reason="No torsion entered.",
                hard_min=0.0,
            ),
            Param(
                "resistance_factor",
                "Resistance factor for tension.",
                unit="1",
                symbol="φ",
                default=0.95,
                default_reason="Manual, strap in tension.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "deflection_factor",
                "Deflection amplification factor.",
                unit="1",
                symbol="C_d",
                default=3.5,
                default_reason="Manual, diagonal strap panels.",
                **_POS,
            ),
            Param(
                "importance_factor",
                "Importance factor of the building.",
                unit="1",
                symbol="I",
                default=1.0,
                default_reason="Common building.",
                **_POS,
            ),
            Param(
                "drift_limit_ratio",
                "Greatest storey drift over the storey height.",
                unit="1",
                symbol="r",
                default=0.02,
                default_reason="Value of the example in the manual.",
                hard_max=0.1,
                **_POS,
            ),
            Param(
                "gravity_load",
                "Vertical design load at and above this storey that belongs to the panel, with load factors of at most 1. Entered: the stability coefficient is found.",
                unit="kN",
                symbol="P_x",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("strength_use", "Shear over the design strength. At most 1.", "1", "η_V"),
            Output("drift_use", "Storey drift over its limit. At most 1.", "1", "η_D"),
            Output("design_strength", "Lateral design strength of the panel.", "kN", "V_d"),
            Output("yield_strength", "Shear at which the straps yield.", "kN", "Q_sy"),
            Output("stiffness", "Lateral stiffness of the panel.", "kN/mm", "k_s"),
            Output("yield_deflection", "Deflection when the straps yield.", "mm", "δ_sy", intermediate=True),
            Output(
                "elastic_deflection", "Deflection under the design shear, elastic.", "mm", "δ_xe", intermediate=True
            ),
            Output("storey_drift", "Design storey drift.", "mm", "Δ"),
            Output("drift_limit", "Greatest storey drift allowed.", "mm", "Δ_a"),
            Output(
                "greatest_yield_shear", "Shear with the greatest expected yield stress of the straps.", "kN", "V_ym"
            ),
            Output(
                "greatest_shear",
                "Shear with the greatest expected tensile strength of the straps, for the columns and anchors.",
                "kN",
                "V_um",
            ),
            Output("stability_coefficient", "Stability coefficient.", "1", "θ"),
            Output("stability_limit", "Greatest stability coefficient allowed.", "1", "θ_m"),
        ),
        formulas=(
            "A_s = n_s·b_s·t_s; cos α = W/√(H² + W²); sin α = H/√(H² + W²)",
            "Q_sy = A_s·F_sy·cos α; V_d = φ·Q_sy; V = V_x + Q_t",
            "δ_sy = F_sy/E·(H² + W²)/W; k_s = Q_sy/δ_sy",
            "δ_xe = δ_sy·V/Q_sy; Δ = C_d·δ_xe/I",
            "θ = P_x·Δ/(V·H·C_d); θ_m = min(0.25; 0.5/C_d); θ > 0.1: Δ/(1 − θ)",
            "η_V = V/V_d; η_D = Δ/(r·H)",
            "V_ym = A_s·F_ym·cos α; V_um = A_s·F_um·cos α",
        ),
        assumptions=(
            "Only the strap in tension works. Columns, tracks and boards add nothing.",
            "The straps are pulled tight on site.",
            "The panel stands on a stiff floor and does not lift.",
        ),
        limitations=(
            "Equation 3-2 of the manual gives a stiffness without the factor cos α, and the example prints 41 kip/in for the first panel. This does not agree with its own yield shear and deflection, 7.8 kip and 0.239 in. Here the stiffness is their ratio.",
            "The deflection leaves out the slip of the screws, the shortening of the columns and the give of the anchors.",
            "The expected strap stress is an upper limit from the manual: 2 and 1.5 times the yield strength, 1.5 and 1.25 times the tensile strength, for the two grades.",
            "The straps must not be of re-rolled steel.",
            "The columns, connections and anchors have to resist the greatest shear. See G-7706 to G-7708.",
            "The document dates from 1998 and is marked as cancelled. It suits the check of an existing building or a comparison. For a new building use the current code, for example AISI S400 in G-7135.",
        ),
        sources=(
            strap_manual(
                "Chapter 3, paragraphs 5 to 7, pages 3-4 to 3-6; Appendix C, paragraphs C11 and C12; Table D-5, page D-8"
            ),
        ),
        related=(
            "mechanical/G-7706",
            "mechanical/G-7707",
            "mechanical/G-7708",
            "mechanical/G-7135",
        ),
        formula=_formula,
    )
)
