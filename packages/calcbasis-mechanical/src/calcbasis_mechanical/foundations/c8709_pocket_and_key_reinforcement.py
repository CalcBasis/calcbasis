"""mechanical/C-8709 — Bars around anchor pockets and shear key pockets."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import positive, statics, zero

CALC_ID = "mechanical/C-8709"
SCOPE = "Statics with struts and ties. The strength of the concrete cone is not counted."


def _formula(v, ctx):
    pull, push, steel = v["bolt_pull"], v["shear"], v["steel_strength"]
    if pull <= 0.0 and push <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give bolt_pull, shear or both.",
            hint="Design loads of one bolt or of one shear key.",
        )
    result = {}
    if pull > 0.0:
        a, h = v["pocket_side"], v["pocket_depth"]
        if a is None or h is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the pull needs pocket_side and pocket_depth.",
                hint="Side of the square pocket and the depth that is filled with grout.",
            )
        around = 4.0 * a if v["pocket_shape"] == "square" else math.pi * a
        bond = 1000.0 * pull / (around * h)
        spread = 1000.0 * pull * math.tan(math.radians(v["strut_angle"]))
        tie = spread / 8.0 if v["pocket_shape"] == "square" else spread / (2.0 * math.pi)
        result |= {
            "bond_stress": bond,
            "tie_force": tie / 1e3,
            "tie_area": tie / steel,
            "hanger_area": 1000.0 * pull / steel,
        }
        if v["bond_strength"] is not None:
            result["bond_utilization"] = use = 100.0 * bond / v["bond_strength"]
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn(
                    "bond_too_high",
                    f"The bond on the sides of the pocket uses {use:.4g} %. Make the pocket deeper, or rough and wider at the bottom.",
                )
    if push > 0.0:
        wide, deep, gap = v["key_width"], v["key_depth"], v["grout_gap"]
        if wide is None or deep is None or deep <= gap:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the shear needs key_width and a key_depth above grout_gap.",
                hint="key_depth counts from the underside of the base plate.",
            )
        bearing = deep - gap
        stress = 1000.0 * push / (wide * bearing)
        result |= {"key_bearing": stress, "key_moment": push * (gap + bearing / 2.0) / 1000.0}
        if v["bearing_strength"] is not None:
            result["bearing_utilization"] = use = 100.0 * stress / v["bearing_strength"]
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn(
                    "bearing_too_high",
                    f"The key presses with {use:.4g} % of the allowed stress. Make it wider or deeper.",
                )
        force = push
        if v["hairpin_depth"] is not None:
            arm = v["strut_arm"]
            if arm is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: hairpin_depth also needs strut_arm.",
                    hint="Distance from the hairpins down to the middle of the pressed concrete.",
                )
            off = v["hairpin_depth"] - bearing / 2.0
            force = push * (1.0 + max(off, 0.0) / arm)
        result |= {"hairpin_force": force, "hairpin_area": 1000.0 * force / steel}
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bars around anchor pockets and shear key pockets",
        version="1.0.0",
        summary="Bond on the sides of a grouted anchor pocket, the ties around it, the upright bars that take over the pull, and the hairpins and the bearing stress at the pocket of a shear key, from statics.",
        keywords=(
            "预留螺栓孔四周 钢筋",
            "bars around a grouted hole for an anchor bolt",
            "anchor pocket",
            "bolt box",
            "grouted pocket",
            "anchor sleeve",
            "shear key",
            "shear lug",
            "hairpin",
            "ties",
            "splitting",
            "anchor reinforcement",
            "地脚螺栓预留孔",
            "螺栓盒",
            "预埋套管",
            "抗剪键",
            "抗剪键槽",
            "孔口加强筋",
            "附加钢筋",
            "二次灌浆",
        ),
        inputs=(
            zero("bolt_pull", "Design pull of the anchor bolt in the pocket.", "kN", "N", "no pull"),
            zero("shear", "Design shear on the key, towards an edge.", "kN", "V", "no shear key"),
            positive("steel_strength", "Design strength of the ties and bars.", "MPa", "f_y"),
            Param(
                "pocket_shape",
                "Shape of the pocket.",
                kind="choice",
                choices=("square", "round"),
                default="square",
                default_reason="most pockets are square boxes",
            ),
            positive("pocket_side", "Side or diameter of the pocket.", "mm", "a", False),
            positive("pocket_depth", "Depth of the pocket that is filled with grout.", "mm", "h", False),
            Param(
                "strut_angle",
                "Angle between the bolt and the struts that carry its pull to the sides.",
                unit="deg",
                symbol="θ",
                default=45.0,
                default_reason="struts at 45°, the usual model for bond",
                hard_min=20.0,
                hard_max=70.0,
            ),
            positive("bond_strength", "Design bond strength between grout and concrete.", "MPa", "f_b", False),
            positive("key_width", "Width of the shear key across the shear.", "mm", "b_k", False),
            positive("key_depth", "Depth of the shear key below the base plate.", "mm", "h_k", False),
            zero(
                "grout_gap",
                "Thickness of the grout between plate and concrete, which gives no support.",
                "mm",
                "t_g",
                "plate straight on the concrete",
            ),
            positive("bearing_strength", "Design bearing strength of the concrete or the grout.", "MPa", "f_cb", False),
            positive("hairpin_depth", "Depth of the hairpins below the top of the concrete.", "mm", "d_h", False),
            positive(
                "strut_arm", "Distance from the hairpins down to the middle of the pressed concrete.", "mm", "z", False
            ),
        ),
        outputs=(
            Output("bond_stress", "Bond stress on the sides of the pocket.", "MPa", "τ_b"),
            Output("bond_utilization", "Bond stress over the strength.", "percent", "η_b"),
            Output("tie_force", "Pull in the ties on each side of the pocket, over its whole depth.", "kN", "T_1"),
            Output("tie_area", "Section of the ties, one leg, all layers over the depth together.", "mm**2", "A_t"),
            Output("hanger_area", "Upright bars beside the pocket that take over the whole pull.", "mm**2", "A_v"),
            Output("key_bearing", "Pressure of the key on the concrete.", "MPa", "σ_k"),
            Output("bearing_utilization", "That pressure over the strength.", "percent", "η_k"),
            Output("key_moment", "Moment of the key at the base plate.", "kN*m", "M_k"),
            Output("hairpin_force", "Pull of the hairpins, all legs together.", "kN", "T_h"),
            Output("hairpin_area", "Section of the hairpins, all legs together.", "mm**2", "A_h"),
        ),
        formulas=(
            "τ_b = N/(4·a·h) (square) or N/(π·a·h) (round)",
            "T_1 = N·tan θ/8 (square), T_1 = N·tan θ/(2·π) (round), A_t = T_1/f_y",
            "A_v = N/f_y",
            "σ_k = V/(b_k·(h_k − t_g)), M_k = V·(t_g + (h_k − t_g)/2)",
            "T_h = V·(1 + e/z), e = d_h − (h_k − t_g)/2 ≥ 0, A_h = T_h/f_y",
        ),
        assumptions=(
            "The pull goes evenly into the four sides of the pocket.",
            "Struts from the bolt press on the sides with N·tan θ/4 each; two ties share the push on one side.",
            "The hairpins carry the whole shear; the concrete in front of the key is taken as broken off.",
        ),
        limitations=(
            SCOPE,
            "The ties must be closed and the upright bars and hairpins anchored on both sides of the crack (C-1411).",
            "The upright bars must stand close to the pocket and be anchored below it.",
            "The bolt itself, the cone and the edge distances are checked with C-8704 and C-8705.",
            "No code gives this model as a whole. It is a simple safe picture of the flow of forces.",
        ),
        sources=(statics,),
        related=(
            "mechanical/C-8704",
            "mechanical/C-8705",
            "mechanical/C-8701",
            "mechanical/C-1411",
        ),
        formula=_formula,
    )
)
