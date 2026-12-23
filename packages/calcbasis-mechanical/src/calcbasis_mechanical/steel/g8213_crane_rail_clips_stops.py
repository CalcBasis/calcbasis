"""mechanical/G-8213 — forces of the clips that hold a crane rail and of the bolts of an end stop."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8213"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    side, wheel = v["lateral_force"], v["wheel_load"]
    high, base = v["rail_height"], v["rail_base"]
    sharing, friction = v["clips_in_action"], v["friction"]
    toe, heel = v["bolt_to_rail"], v["bolt_to_heel"]
    slide = max(side - friction * wheel, 0.0) / sharing
    tilt = side * high - wheel * base / 2.0
    lift = max(tilt, 0.0) / base / sharing
    bolts = v["bolts_per_clip"]
    out = {"clip_side_force": slide, "clip_uplift": lift}
    out["clip_bolt_tension"] = lift * (toe + heel) / heel / bolts
    out["clip_bolt_shear"] = slide / bolts
    out["clip_moment"] = lift * toe / 1e3
    out["wheel_load_no_tilt"] = 2.0 * side * high / base
    if tilt > 0.0:
        ctx.warn("rail_tilts", "The wheel load alone does not hold the rail down. The clips must keep it from tilting.")
    need = {name: v[name] for name in ("stop_force", "stop_height", "stop_bolts", "stop_tension_bolts", "stop_lever")}
    given = [name for name, value in need.items() if value is not None]
    if given and len(given) < len(need):
        missing = ", ".join(name for name, value in need.items() if value is None)
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the end stop needs more inputs. No result is returned.",
            hint=f"Enter {missing}, or leave out all inputs of the end stop.",
        )
    if given:
        if need["stop_tension_bolts"] >= need["stop_bolts"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: at least one bolt of the end stop must be on the compression side. No result is returned.",
                hint="Check stop_bolts and stop_tension_bolts.",
            )
        moment = need["stop_force"] * need["stop_height"] / 1e3
        out["stop_moment"] = moment
        out["stop_bolt_shear"] = need["stop_force"] / need["stop_bolts"]
        out["stop_bolt_tension"] = moment * 1e3 / need["stop_lever"] / need["stop_tension_bolts"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Crane rail clips and end stop: forces in clips and bolts",
        version="1.0.0",
        summary="Forces that a crane wheel puts on the clips of its rail, from sliding and tilting of the rail, and forces in the bolts of an end stop that is hit by the buffer of the crane.",
        keywords=(
            "crane rail clip force",
            "rail clamp bolt tension",
            "rail fastening crane girder",
            "crane end stop bolts",
            "crane runway stop",
            "crane rail tilting",
            "wheel lateral force rail clip",
            "吊车轨道 压板",
            "轨道压板 螺栓 受力",
            "吊车 车挡 螺栓",
            "车挡 受力",
            "轨道 倾覆 侧滑",
            "钢轨 固定",
        ),
        inputs=(
            Param(
                "lateral_force", "Horizontal design force of one wheel across the rail.", unit="kN", symbol="H", **_POS
            ),
            Param(
                "wheel_load",
                "Smallest vertical load of the same wheel at the same time.",
                unit="kN",
                symbol="P",
                hard_min=0.0,
            ),
            Param("rail_height", "Height of the rail, from its base to its top.", unit="mm", symbol="h_R", **_POS),
            Param("rail_base", "Width of the rail base.", unit="mm", symbol="b_R", **_POS),
            Param(
                "clips_in_action",
                "Number of clips on one side that share the force of the wheel. 1 is safe. A larger number needs proof by a model of the rail as a beam.",
                unit="1",
                symbol="n",
                default=1.0,
                default_reason="One clip carries the wheel, on the safe side.",
                hard_min=1.0,
            ),
            Param(
                "friction",
                "Friction factor between rail and girder that may be counted. Oil and vibration speak for 0.",
                unit="1",
                symbol="μ",
                default=0.0,
                default_reason="No friction, on the safe side.",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "bolt_to_rail",
                "Distance from the clip bolt to the line where the clip presses on the rail base.",
                unit="mm",
                symbol="a",
                **_POS,
            ),
            Param(
                "bolt_to_heel",
                "Distance from the clip bolt to the heel of the clip on the girder.",
                unit="mm",
                symbol="c",
                **_POS,
            ),
            Param(
                "bolts_per_clip",
                "Number of bolts of one clip.",
                unit="1",
                symbol="m",
                default=1.0,
                default_reason="One bolt.",
                hard_min=1.0,
            ),
            Param(
                "stop_force",
                "Design force of the buffer on one end stop, from K-1306.",
                unit="kN",
                symbol="F",
                required=False,
                **_POS,
            ),
            Param(
                "stop_height",
                "Height of the buffer above the base of the stop.",
                unit="mm",
                symbol="h",
                required=False,
                **_POS,
            ),
            Param("stop_bolts", "Number of bolts of the stop.", unit="1", symbol="n_s", required=False, **_POS),
            Param(
                "stop_tension_bolts",
                "Number of these bolts on the tension side, next to the crane.",
                unit="1",
                symbol="n_t",
                required=False,
                **_POS,
            ),
            Param(
                "stop_lever",
                "Distance from the tension bolts to the centre of pressure on the other side.",
                unit="mm",
                symbol="z",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("clip_side_force", "Force across the rail on one clip.", "kN", "T"),
            Output("clip_uplift", "Upward force of the rail base on one clip.", "kN", "U"),
            Output("clip_bolt_tension", "Tension of one clip bolt.", "kN", "N_b"),
            Output("clip_bolt_shear", "Shear of one clip bolt.", "kN", "V_b"),
            Output("clip_moment", "Bending moment of the clip at the bolt.", "kN*m", "M_c"),
            Output("wheel_load_no_tilt", "Wheel load that keeps the rail from tilting without clips.", "kN", "P_0"),
            Output("stop_bolt_tension", "Tension of one bolt on the tension side of the end stop.", "kN", "N_s"),
            Output("stop_bolt_shear", "Shear of one bolt of the end stop.", "kN", "V_s"),
            Output("stop_moment", "Moment at the base of the end stop.", "kN*m", "M_s", intermediate=True),
        ),
        formulas=(
            "T = max(H − μ·P; 0)/n",
            "U = max(H·h_R − P·b_R/2; 0)/(b_R·n)",
            "N_b = U·(a + c)/(c·m), V_b = T/m",
            "M_c = U·a",
            "P_0 = 2·H·h_R/b_R",
            "M_s = F·h",
            "N_s = M_s/(z·n_t), V_s = F/n_s",
        ),
        assumptions=(
            "The wheel load acts at the middle of the rail head and the lateral force at the top of the rail.",
            "The rail tilts about the edge of its base. The clip on the other edge holds it down.",
            "The bending stiffness of the rail is not counted unless you enter more than one clip.",
            "All bolts of the end stop share the shear equally.",
        ),
        limitations=(
            "The strength of clips, bolts, rail and stop is not checked. Use the bolt calculations for it.",
            "Movement of the rail along the girder and temperature are not covered.",
            "Prying of the end stop base plate is not included.",
            "Follow the data of the clip maker for soft clips and rail pads.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="Statics of a crane rail held by clips and of a bolted end stop",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Own derivation from the equilibrium of rail, clip and stop.",
            ),
        ),
        related=(
            "mechanical/G-8203",
            "mechanical/G-8214",
            "mechanical/K-1306",
            "mechanical/G-8207",
        ),
        formula=_formula,
    )
)
