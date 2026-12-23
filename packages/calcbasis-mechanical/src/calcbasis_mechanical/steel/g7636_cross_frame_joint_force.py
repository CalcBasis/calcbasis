"""mechanical/G-7636 — joint force of a bridge cross-frame from equilibrium, FHWA superstructure manual 6.6.4.4."""

from __future__ import annotations

from math import cos, hypot, radians, sin

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7636"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    slope = radians(v["diagonal_angle"])
    if (
        v["diagonal_dead"] == 0.0
        and v["chord_dead"] == 0.0
        and not any(v[k] for k in ("chord_live_1", "diagonal_live_1", "chord_live_2", "diagonal_live_2"))
    ):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: all member forces are zero. No result is returned.",
            hint="Enter the forces of the chord and of the diagonal at this joint.",
        )
    dead = (v["chord_dead"] + v["diagonal_dead"] * cos(slope), v["diagonal_dead"] * sin(slope))
    out = {"horizontal_dead": dead[0], "vertical_dead": dead[1]}
    best = -1.0
    for k in ("1", "2"):
        chord, diagonal = v[f"chord_live_{k}"], v[f"diagonal_live_{k}"]
        live = (chord + diagonal * cos(slope), diagonal * sin(slope))
        pairs = [
            (g * dead[0] + v["live_factor"] * live[0], g * dead[1] + v["live_factor"] * live[1])
            for g in (v["dead_factor_max"], v["dead_factor_min"])
        ]
        horizontal, vertical = max(pairs, key=lambda p: hypot(*p))
        out |= {f"horizontal_{k}": horizontal, f"vertical_{k}": vertical}
        if hypot(horizontal, vertical) > best:
            best = hypot(horizontal, vertical)
            out |= {"joint_force": best, "horizontal": horizontal, "vertical": vertical}
    spacing = v["frame_spacing"]
    if v["lateral_moment"] is not None or v["girder_moment"] is not None:
        if spacing is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the lateral reaction needs frame_spacing. No result is returned.",
                hint="Enter the distance between the cross-frames.",
            )
        if v["lateral_moment"] is not None:
            out["reaction_stagger"] = 1.14 * 3.33 * v["lateral_moment"] / spacing
        if v["girder_moment"] is not None:
            if v["radius"] is None or v["web_depth"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the reaction from curvature needs radius and web_depth. No result is returned.",
                    hint="Enter both, or leave out girder_moment.",
                )
            out["reaction_curvature"] = 1.1 * v["girder_moment"] * spacing / (v["radius"] * v["web_depth"] / 1000.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Joint force of a bridge cross-frame at the girder flange, with lateral flange reactions (AASHTO LRFD)",
        version="1.0.0",
        summary="Horizontal and vertical force that the gusset and connection plate of a bridge cross-frame pass on at one flange, from the chord and diagonal forces of dead load and of two live load cases.",
        keywords=(
            "cross-frame connection design force bridge",
            "cross frame equilibrium chord diagonal",
            "connection plate gusset plate force I-girder bridge",
            "staggered cross-frame lateral reaction",
            "minimum dead load factor 0.90 cross-frame",
            "钢桥 横联 节点力 平衡",
            "横撑 斜杆 弦杆 节点板 连接 合力",
            "错开布置 横联 翼缘 侧向反力",
        ),
        inputs=(
            Param(
                "diagonal_angle",
                "Angle of the diagonal to the horizontal.",
                unit="deg",
                symbol="α",
                hard_max=89.0,
                **_POS,
            ),
            Param("chord_dead", "Force of the chord from dead load. Tension is positive.", unit="kN", symbol="C_D"),
            Param("diagonal_dead", "Force of the diagonal from dead load.", unit="kN", symbol="D_D"),
            Param("chord_live_1", "Chord force from live load with impact, first case.", unit="kN", symbol="C_1"),
            Param("diagonal_live_1", "Diagonal force of the same live load position.", unit="kN", symbol="D_1"),
            Param(
                "chord_live_2",
                "Chord force from live load, second case.",
                unit="kN",
                symbol="C_2",
                default=0.0,
                default_reason="Only one case.",
            ),
            Param(
                "diagonal_live_2",
                "Diagonal force of the second case.",
                unit="kN",
                symbol="D_2",
                default=0.0,
                default_reason="Only one case.",
            ),
            Param(
                "dead_factor_max",
                "Largest load factor for dead load.",
                unit="1",
                symbol="γ_p,max",
                default=1.25,
                default_reason="AASHTO LRFD Strength I.",
                **_POS,
            ),
            Param(
                "dead_factor_min",
                "Smallest load factor for dead load.",
                unit="1",
                symbol="γ_p,min",
                default=0.9,
                default_reason="AASHTO LRFD Strength I.",
                **_POS,
            ),
            Param(
                "live_factor",
                "Load factor for live load.",
                unit="1",
                symbol="γ_L",
                default=1.75,
                default_reason="AASHTO LRFD Strength I.",
                **_POS,
            ),
            Param("frame_spacing", "Distance between the cross-frames.", unit="m", symbol="l", required=False, **_POS),
            Param(
                "lateral_moment",
                "Lateral moment of the flange at the cross-frame, for staggered cross-frames.",
                unit="kN*m",
                symbol="M_lat",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "girder_moment",
                "Vertical moment of a curved girder at the cross-frame.",
                unit="kN*m",
                symbol="M",
                required=False,
                hard_min=0.0,
            ),
            Param("radius", "Radius of the girder.", unit="m", symbol="R", required=False, **_POS),
            Param("web_depth", "Depth of the web.", unit="mm", symbol="D_w", required=False, **_POS),
        ),
        outputs=(
            Output("joint_force", "Largest resultant force at the joint.", "kN", "F"),
            Output("horizontal", "Its horizontal part.", "kN", "F_H"),
            Output("vertical", "Its vertical part.", "kN", "F_V"),
            Output("horizontal_1", "Governing horizontal force, first live load case.", "kN", "F_H1"),
            Output("vertical_1", "Vertical force with it.", "kN", "F_V1"),
            Output("horizontal_2", "Governing horizontal force, second live load case.", "kN", "F_H2"),
            Output("vertical_2", "Vertical force with it.", "kN", "F_V2"),
            Output("reaction_stagger", "Lateral reaction of the flange from staggered cross-frames.", "kN", "R_s"),
            Output("reaction_curvature", "Lateral reaction of the flange from curvature.", "kN", "R_c"),
            Output("horizontal_dead", "Horizontal dead load force, without factor.", "kN", "H_D", intermediate=True),
            Output("vertical_dead", "Vertical dead load force, without factor.", "kN", "V_D", intermediate=True),
        ),
        formulas=(
            "H_i = C_i + D_i·cos α, V_i = D_i·sin α",
            "F_H = γ_p·H_D + γ_L·H_i, F_V = γ_p·V_D + γ_L·V_i",
            "F = √(F_H² + F_V²), largest for γ_p,max and γ_p,min",
            "R_s = 1.14·(3.33·M_lat/l)",
            "R_c = 1.1·M·l/(R·D_w)",
        ),
        assumptions=(
            "The chord is horizontal and both members meet at the joint.",
            "Each live load case holds chord and diagonal forces of the same load position.",
        ),
        limitations=(
            "Do not add the largest force of the chord to the largest force of the diagonal: at an exterior girder one is at its largest when the other is at its smallest.",
            "The lateral reactions are estimates from a beam over three spans. They count for the welds of the connection plate to the flanges.",
            "Wearing surface, wind and fatigue need their own combinations.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "6.6.4.4 (pages 6.855 to 6.862)",
                "The example gives −37.7 and −126.3 kip horizontal, −12.8 and −46.4 kip vertical.",
            ),
        ),
        related=(
            "mechanical/G-7178",
            "mechanical/G-7615",
        ),
        formula=_formula,
    )
)
