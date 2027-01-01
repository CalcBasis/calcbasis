"""mechanical/G-7687 — pretension of anchor rods in double-nut bases of sign, signal and light poles."""

from __future__ import annotations

from math import log, pi, radians, tan

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import state_report

CALC_ID = "mechanical/G-7687"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_KSI = 6.894757293168361
# Yield strength in ksi, share of yield for the pretension, and nut turn up to and above 1.5 in
_GRADES = {
    "F1554_36": (36.0, 0.5, 1.0 / 6.0, 1.0 / 12.0),
    "F1554_55": (55.0, 0.6, 1.0 / 3.0, 1.0 / 6.0),
    "F1554_105": (105.0, 0.6, 1.0 / 3.0, 1.0 / 6.0),
}


def _formula(v, ctx):
    d, area = v["rod_diameter"], v["tensile_area"]
    strength, share, small, large = _GRADES[v["grade"]]
    if area > pi * d**2 / 4.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tensile area is larger than the full area of the rod. No result is returned.",
            hint="Enter the tensile stress area of the thread of one rod.",
        )
    force = share * strength * _KSI * area / 1000.0
    torque = v["nut_factor"] * d * force
    turn = small if d <= 38.1 * (1.0 + 1e-9) else large
    out = {
        "pretension": force,
        "verification_torque": torque,
        "retightening_torque": 1.1 * torque,
        "nut_turn": 360.0 * turn,
    }
    if v["applied_torque"] is not None:
        reached = v["applied_torque"] / (v["nut_factor"] * d)
        out["reached_pretension"] = reached
        out["reached_ratio"] = reached / force
        if reached < force:
            ctx.warn("too_loose", "The applied torque gives less than the needed pretension.")
    if v["plate_thickness"] is None or v["nut_width"] is None or v["thread_pitch"] is None:
        return out
    if v["nut_width"] <= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the nut is not wider than the rod. No result is returned.",
            hint="Enter the width across flats of the nut.",
        )
    grip = v["plate_thickness"] + 2.0 * v["washer_thickness"]
    modulus, flat = v["elastic_modulus"], v["nut_width"]
    rod = area * modulus / (grip + v["thread_pitch"])
    cone = grip * tan(radians(30.0))
    spread = (cone + flat - d) * (flat + d) / ((cone + flat + d) * (flat - d))
    plate = pi * modulus * d * tan(radians(30.0)) / (2.0 * log(spread))
    snug = 0.1 * strength * _KSI * area / 1000.0
    stretch = (force - snug) * 1000.0 * (1.0 / rod + 1.0 / plate)
    out |= {
        "rod_stiffness": rod / 1000.0,
        "plate_stiffness": plate / 1000.0,
        "load_share": rod / (rod + plate),
        "elastic_turn": 360.0 * stretch / v["thread_pitch"],
    }
    if out["elastic_turn"] > out["nut_turn"]:
        ctx.warn(
            "turn_too_small",
            "The listed turn does not reach the pretension for this grip. Tighten to the verification torque.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pretension of anchor rods in a double-nut base",
        version="1.0.0",
        summary="Pretension, verification and retightening torque and nut turn for the anchor rods of sign, signal and light poles, with the share of the load that the rod feels.",
        keywords=(
            "anchor rod pretension double nut base plate",
            "anchor bolt tightening torque sign structure",
            "anchor rod turn of nut",
            "retightening torque anchor rods light pole",
            "地脚螺栓 预紧力 双螺母",
            "灯杆 标志杆 地脚螺栓 拧紧扭矩",
            "地脚螺栓 转角法 复拧",
        ),
        inputs=(
            Param(
                "rod_diameter",
                "Nominal diameter of the rod.",
                unit="mm",
                symbol="d",
                **_POS,
                metric_thread=True,
                thread_pitch_input="thread_pitch",
            ),
            Param("tensile_area", "Tensile stress area of the thread.", unit="mm^2", symbol="A_t", **_POS),
            Param(
                "grade",
                "Grade of the rod: ASTM F1554 with 36, 55 or 105 ksi yield strength.",
                kind="choice",
                choices=("F1554_36", "F1554_55", "F1554_105"),
            ),
            Param(
                "nut_factor",
                "Nut factor of greased threads.",
                unit="1",
                symbol="K",
                default=0.12,
                default_reason="Value for lubricated galvanized anchor rods in the US rules.",
                **_POS,
            ),
            Param(
                "applied_torque",
                "Torque that was applied or measured.",
                unit="N*m",
                symbol="T_a",
                required=False,
                **_POS,
            ),
            Param(
                "plate_thickness",
                "Thickness of the base plate. Needed for the stiffness.",
                unit="mm",
                symbol="t_p",
                required=False,
                **_POS,
            ),
            Param(
                "nut_width",
                "Width across flats of the nut. Needed for the stiffness.",
                unit="mm",
                symbol="d_w",
                required=False,
                **_POS,
            ),
            Param(
                "washer_thickness",
                "Thickness of one washer.",
                unit="mm",
                symbol="t_w",
                default=0.0,
                default_reason="Washers left out.",
                hard_min=0.0,
            ),
            Param(
                "thread_pitch",
                "Pitch of the thread. Needed for the stiffness.",
                unit="mm",
                symbol="p",
                required=False,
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
            Output("pretension", "Needed pretension.", "kN", "F"),
            Output("verification_torque", "Verification torque.", "N*m", "T_v"),
            Output("retightening_torque", "Torque for the second round after 48 hours.", "N*m", "T_r"),
            Output("nut_turn", "Turn of the top nut after snug tight.", "deg", "θ"),
            Output("reached_pretension", "Pretension from the applied torque.", "kN", "F_a"),
            Output("reached_ratio", "Reached over needed pretension. At least 1.", "1", "η"),
            Output("load_share", "Share of an outside load that the rod feels between the nuts.", "1", "C"),
            Output(
                "elastic_turn",
                "Turn from snug to full pretension if everything stays elastic and in full contact.",
                "deg",
                "θ_e",
            ),
            Output("rod_stiffness", "Stiffness of the rod between the nuts.", "kN/mm", "k_r", intermediate=True),
            Output("plate_stiffness", "Stiffness of the clamped plate.", "kN/mm", "k_b", intermediate=True),
        ),
        formulas=(
            "F = 0.5·f_y·A_t (grade 36); F = 0.6·f_y·A_t (grades 55, 105)",
            "T_v = K·d·F; T_r = 1.1·T_v; F_a = T_a/(K·d)",
            "θ = 60° up to 1.5 in, 30° above (grade 36)",
            "θ = 120° up to 1.5 in, 60° above (grades 55, 105)",
            "l = t_p + 2·t_w; k_r = A_t·E/(l + p)",
            "a = l·tan 30°",
            "k_b = π·E·d·tan 30°/(2·ln((a + d_w − d)·(d_w + d)/((a + d_w + d)·(d_w − d))))",
            "C = k_r/(k_r + k_b)",
            "θ_e = 360°·(F − 0.1·f_y·A_t)·(1/k_r + 1/k_b)/p",
        ),
        assumptions=(
            "Threads and nut faces are greased. Leveling and top nuts are snug, about 10 % of yield, before the turn.",
            "The clamped part of the plate is a pair of cones at 30° that start at the width of the nut.",
        ),
        limitations=(
            "Only for bases with a leveling nut and a top nut. Rods with grout or concrete directly below the plate behave differently.",
            "Torque scatters by up to 40 %. Check the turn and the torque together.",
            "The elastic turn is own statics from the two stiffnesses. Real joints need more turn, because nuts, threads and zinc settle. The report also prints F = C·α·p·A·E/L, which is not used here.",
            "The tolerance of the listed turn is plus 20°. Sloped plates above 1:40 need beveled washers.",
            "The reports quote the AASHTO specifications for structural supports of 2013 and 2015. Check the edition that your project uses.",
        ),
        sources=(state_report("anchor_rods", "Table 1.1, Sections 2.2, 2.6 and 2.7.1, pages 4 to 15"),),
        related=(
            "mechanical/G-7686",
            "mechanical/M-3015",
        ),
        formula=_formula,
    )
)
