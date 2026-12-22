"""mechanical/G-9607 — single steel column under wind during erection, on its anchor bolts or with guys."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9607"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

STATICS = Source(
    title="Free-standing and guyed column under a uniform lateral load (statics and beam theory)",
    license_status="own_derivation",
    note="Free-standing: base moment q·H²/2 raised by 1/(1 − W/W_cr), where the weight spread over the height buckles the "
    "cantilever at W_cr = 7.837·E·I/H², the root of the Bessel function of order −1/3. Guyed: moments about the "
    "pinned base give the guy force. Wind pressure, force coefficient and load factors are inputs, not code values.",
)
# Smallest root of J_(−1/3)(z) = 0 is z = 1.86635; W_cr = (9/4)·z²·E·I/H².
SELF_WEIGHT_FACTOR = 2.25 * 1.8663508**2


def _formula(v, ctx):
    height, weight = v["height"], v["column_weight"]
    load = v["wind_pressure"] * v["force_coefficient"] * v["face_width"] / 1e3  # kN/m
    tip = v["tip_force"]
    shear = load * height + tip
    first = load * height**2 / 2.0 + tip * height
    out = {"wind_load": load}

    if v["system"] == "anchor_bolts":
        for name in ("second_moment", "bolt_lever_arm", "tension_bolts"):
            if v[name] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a free-standing column needs {name}.",
                    hint="Give the listed input, or choose guys.",
                )
        stiffness = v["elastic_modulus"] * v["second_moment"] / 1e9  # kN·m²
        critical = SELF_WEIGHT_FACTOR * stiffness / height**2
        if weight >= critical:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the column buckles under its own weight. No result is returned.",
                hint="Use guys or a stiffer column.",
            )
        moment = first / (1.0 - weight / critical)
        # Weight acts at the column axis, half a lever arm from the compressed bolts in the usual symmetric base.
        tension = max(0.0, moment / (v["bolt_lever_arm"] / 1e3) - weight / 2.0)
        out |= {
            "base_moment": moment,
            "base_shear": shear,
            "base_compression": weight,
            "bolt_tension": tension / v["tension_bolts"],
            "tip_deflection": (load * height**4 / 8.0 + tip * height**3 / 3.0)
            / stiffness
            / (1.0 - weight / critical)
            * 1e3,
            "amplification": 1.0 / (1.0 - weight / critical),
        }
        demand, capacity = out["bolt_tension"], v["bolt_capacity"]
    else:
        for name in ("guy_height", "guy_angle"):
            if v[name] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a guyed column needs {name}.",
                    hint="Give the height of the guys on the column and their angle from the ground.",
                )
        if v["guy_height"] > height:
            raise CalcError(
                "invalid_input",
                f"{CALC_ID}: the guys are fixed above the top of the column.",
                hint="Check guy_height and height.",
            )
        angle = math.radians(v["guy_angle"])
        horizontal = first / v["guy_height"]
        pull = v["guy_pretension"]
        force = horizontal / math.cos(angle) + pull
        out |= {
            "base_moment": 0.0,
            "base_shear": abs(shear - horizontal),
            # windward guy, plus the vertical pull of the pretensioned guy on the other side
            "base_compression": weight + (force + pull) * math.sin(angle),
            "guy_force": force,
            "guy_uplift": force * math.sin(angle),
            "guy_horizontal": force * math.cos(angle),
        }
        demand, capacity = force, v["guy_capacity"]
    if capacity is not None:
        out["utilization"] = demand / capacity
        if out["utilization"] > 1.0:
            ctx.warn("strength_exceeded", f"The utilization is {out['utilization']:.2f}; the column is not safe.")
    return out


def _force(name, text, symbol, **extra):
    return Param(name, text, unit="kN", symbol=symbol, **{"hard_min": 0.0, **extra})


register(
    Calculation(
        id=CALC_ID,
        name="Single column under wind during erection",
        version="1.0.0",
        summary=(
            "Stability of one steel column that stands alone during erection: tension of the anchor bolts, base moment and "
            "deflection when it stands free, or the force in the guys and their anchors, from the wind on the column and a "
            "force at its top."
        ),
        keywords=(
            "erection stability column",
            "temporary bracing column wind",
            "free-standing steel column anchor bolts erection",
            "guy cable force column erection",
            "temporary guying steel erection",
            "安装阶段 钢柱 稳定",
            "缆风绳 拉力",
            "钢柱吊装 临时固定",
            "临时支撑 风荷载",
        ),
        inputs=(
            Param(
                "system",
                "Free-standing on its anchor bolts, or held by guys on opposite sides.",
                kind="choice",
                choices=("anchor_bolts", "guys"),
            ),
            Param("height", "Height of the column.", unit="m", symbol="H", **_POS),
            Param("face_width", "Width of the face that the wind meets.", unit="mm", symbol="b", **_POS),
            _force("column_weight", "Weight of the column.", "W", hard_min_exclusive=True),
            Param(
                "wind_pressure",
                "Design wind pressure for the erection period, with its load factor.",
                unit="kN/m^2",
                symbol="p",
                hard_min=0.0,
            ),
            Param(
                "force_coefficient",
                "Wind force coefficient of the section, from the wind code.",
                symbol="C_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=4.0,
            ),
            _force(
                "tip_force",
                "Horizontal force at the top, such as wind on a beam or a push by a crane.",
                "F_t",
                default=0.0,
                default_reason="Wind on the column alone.",
            ),
            Param(
                "second_moment",
                "Second moment of area in the wind direction. Free-standing column.",
                unit="mm^4",
                symbol="I",
                required=False,
                **_POS,
            ),
            Param(
                "bolt_lever_arm",
                "Distance between the tension bolts and the compressed side: the opposite bolts when the base stands on "
                "levelling nuts without grout. Free-standing column.",
                unit="mm",
                symbol="d",
                required=False,
                **_POS,
            ),
            Param(
                "tension_bolts",
                "Number of anchor bolts on the tension side. Free-standing column.",
                symbol="n",
                whole=True,
                required=False,
                hard_min=1,
            ),
            _force(
                "bolt_capacity",
                "Design tension of one anchor bolt, with its anchorage.",
                "T_Rd",
                required=False,
                hard_min_exclusive=True,
            ),
            Param("guy_height", "Height of the guys on the column.", unit="m", symbol="h_g", required=False, **_POS),
            Param(
                "guy_angle",
                "Angle of the guys from the ground.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=5.0,
                hard_max=80.0,
            ),
            _force("guy_pretension", "Pretension of each guy.", "S_0", default=0.0, default_reason="No pretension."),
            _force(
                "guy_capacity",
                "Design tension of one guy with its fittings.",
                "S_Rd",
                required=False,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Value for structural steel in AISC 360-16.",
                **_POS,
            ),
        ),
        outputs=(
            Output("utilization", "Bolt tension or guy force over its capacity.", "1", "U"),
            Output("bolt_tension", "Tension in one anchor bolt.", "kN", "T"),
            Output("guy_force", "Force in the windward guy.", "kN", "S"),
            Output("guy_uplift", "Uplift on the ground anchor of the guy.", "kN", "S_v"),
            Output("guy_horizontal", "Horizontal force on the ground anchor.", "kN", "S_h"),
            Output("base_moment", "Moment at the base.", "kN*m", "M"),
            Output("base_shear", "Shear at the base.", "kN", "V"),
            Output("base_compression", "Compression at the base.", "kN", "N"),
            Output("tip_deflection", "Deflection of the top.", "mm", "δ"),
            Output("wind_load", "Wind load on the column.", "kN/m", "q", intermediate=True),
            Output("amplification", "Second-order factor from the weight.", "1", "k", intermediate=True),
        ),
        formulas=(
            "q = p·C_f·b",
            "M_1 = q·H²/2 + F_t·H",
            "Free: k = 1/(1 − W/W_cr), W_cr = 7.837·E·I/H²",
            "Free: M = k·M_1, T = max(0, M/d − W/2)/n",
            "Free: δ = k·(q·H⁴/8 + F_t·H³/3)/(E·I)",
            "Guys: S = M_1/(h_g·cos α) + S_0",
            "Guys: N = W + (S + S_0)·sin α, V = |q·H + F_t − S_h + S_0·cos α|",
        ),
        assumptions=(
            "The wind load is uniform over the height, and the column weight is spread evenly along it.",
            "A free-standing base is symmetric and rigid, so the weight acts half a lever arm from the compressed side.",
            "With guys the base is taken as a pin, which gives the largest guy force. One guy on the windward side works.",
            "The guy on the other side keeps its full pretension, which is on the safe side.",
            "The weight raises the moment and the deflection by the same factor k, an approximation for W well below W_cr.",
        ),
        limitations=(
            "Bending and shear of anchor bolts between levelling nuts and concrete, base plate, welds and concrete are "
            "separate checks.",
            "Sag and stretch of the guys, dynamic wind effects and impact during erection are not included.",
            "The erection wind and the safety factors come from the local rules. ASCE 37 and AISC guide 10 were not used here.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-9306", "mechanical/G-6306"),
        formula=_formula,
    )
)
