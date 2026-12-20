"""mechanical/G-7311 — EN 1993-1-3 pull-through and pull-out of screws and fired pins, and shear-tension (8.3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7311"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_3 = Source(
    title="EN 1993-1-3:2006, Eurocode 3, Part 1-3: Cold-formed members and sheeting",
    publisher="CEN",
    license_status="method_cited",
    section="8.3(6), (7), (8) and equation (8.2); tables 8.2 and 8.3 (fasteners loaded in tension)",
    note="Pull-through F_p,Rd = d_w·t·f_u/γ_M2 for static loads and 0.5·d_w·t·f_u/γ_M2 for wind, or wind with "
    "static loads (screws and pins). Screw pull-out F_o,Rd = 0.45·d·t_sup·f_u,sup/γ_M2 when t_sup/s < 1 and "
    "0.65·d·t_sup·f_u,sup/γ_M2 when t_sup/s ≥ 1 (s thread pitch); pin pull-out from tests. Fasteners off the "
    "centre of the trough: 0.9F_p,Rd at one quarter point, 0.7F_p,Rd each with fasteners at both quarter points. "
    "If F_o,Rd < F_p,Rd the deformation capacity should come from tests. Combined shear and tension: "
    "F_t,Ed/min(F_p,Rd, F_o,Rd) + F_v,Ed/min(F_b,Rd, F_n,Rd) ≤ 1 (8.2). Validity for tension: screws "
    "0.5 ≤ t ≤ 1.5 mm and t_1 ≥ 0.9 mm; pins 0.5 ≤ t ≤ 1.5 mm and t_sup ≥ 6.0 mm. The washer is assumed rigid "
    "enough. γ_M2 = 1.25 recommended. Method cited; text not reproduced. Checked against a public copy of "
    "BS EN 1993-1-3:2006 on 2026-12-20.",
)

POSITION = {"central": 1.0, "one_quarter_point": 0.9, "both_quarter_points": 0.7}


def _formula(v, ctx):
    fastener, d, dw, t, fu, gm2 = (
        v["fastener"],
        v["diameter"],
        v["washer_diameter"],
        v["thickness"],
        v["ultimate_strength"],
        v["gamma_m2"],
    )
    k_load = 1.0 if v["load_type"] == "static" else 0.5
    k_pos = POSITION[v["position"]]
    fp = k_pos * k_load * dw * t * fu / gm2 / 1000.0
    out = {"position_factor": k_pos, "pull_through_resistance": fp}
    tsup, fusup = v.get("support_thickness"), v.get("support_ultimate_strength")
    fo = None
    if fastener == "self_tapping_screw":
        s = v.get("thread_pitch")
        if tsup is None or fusup is None or s is None:
            raise CalcError(
                "missing_input",
                "Screw pull-out needs t_sup, f_u,sup and the thread pitch s.",
                hint="Give support_thickness, support_ultimate_strength and thread_pitch.",
            )
        c = 0.45 if tsup / s < 1.0 else 0.65
        fo = c * d * tsup * fusup / gm2 / 1000.0
        out["pull_out_factor"] = c
    else:
        fok = v.get("pull_out_resistance")
        if fok is not None:
            fo = fok
    if fo is not None:
        out["pull_out_resistance"] = fo
        if fo < fp:
            ctx.warn("pull_out_governs", "F_o,Rd < F_p,Rd: the deformation capacity should be shown by tests (8.3(6)).")
    frd = fp if fo is None else min(fp, fo)
    out["tension_resistance"] = frd
    ft = v.get("tension_force")
    if ft is not None:
        out["tension_utilization"] = ft / frd
        if fo is None:
            ctx.warn(
                "pull_out_not_checked", "Pin pull-out comes from tests and was not given; only pull-through is checked."
            )
        fv, fvr = v.get("shear_force"), v.get("shear_resistance")
        if (fv is None) != (fvr is None):
            raise CalcError(
                "missing_input",
                "The interaction needs both F_v,Ed and min(F_b,Rd, F_n,Rd).",
                hint="Give shear_force and shear_resistance (G-7310 gives the latter), or neither.",
            )
        total = ft / frd + (fv / fvr if fv is not None else 0.0)
        out["interaction"] = total
        if total > 1.0:
            ctx.warn("resistance_exceeded", f"The utilization is {total:.3f}, above 1.")
    bad = not (0.5 <= t <= 1.5)
    if fastener == "self_tapping_screw":
        t1 = v.get("thickness_thicker")
        bad = bad or (t1 is not None and t1 < 0.9) or not (3.0 <= d <= 8.0)
    else:
        bad = bad or (tsup is not None and tsup < 6.0) or not (3.7 <= d <= 6.0)
    bad = bad or fu > 550.0
    if bad:
        ctx.warn("outside_validity", "Outside the range of validity for tension: determine the resistance by tests.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Screws and fired pins in tension: pull-through, pull-out and shear interaction (EN 1993-1-3 8.3)",
        version="1.0.0",
        summary=(
            "Pull-through resistance of self-tapping screws and cartridge fired pins through sheeting (static or "
            "wind loads, with the reduction for fasteners at quarter points of a trough), pull-out of screws from "
            "the supporting member, and the shear-tension interaction (8.2), by EN 1993-1-3:2006 8.3 and tables "
            "8.2 and 8.3."
        ),
        keywords=(
            "self-tapping screw pull-through EN 1993-1-3",
            "screw pull-out resistance support",
            "roof sheeting wind uplift fastener",
            "fastener shear tension interaction",
            "自攻螺钉 拉穿",
            "自攻螺钉 拔出",
            "屋面板 抗风揭 紧固件",
            "射钉 拉穿",
        ),
        inputs=(
            Param(
                "fastener",
                "self_tapping_screw or cartridge_fired_pin.",
                kind="choice",
                choices=("self_tapping_screw", "cartridge_fired_pin"),
            ),
            Param("diameter", "Nominal fastener diameter d.", unit="mm", symbol="d", **_POS),
            Param("washer_diameter", "Diameter d_w of the washer or head.", unit="mm", symbol="d_w", **_POS),
            Param("thickness", "Thickness t of the sheet under the head.", unit="mm", symbol="t", **_POS),
            Param(
                "thickness_thicker",
                "Thickness t_1 of the thicker part, for the screw validity check. Optional.",
                unit="mm",
                symbol="t_1",
                required=False,
                **_POS,
            ),
            Param("ultimate_strength", "Ultimate tensile strength f_u of the sheet.", unit="MPa", symbol="f_u", **_POS),
            Param(
                "load_type",
                "static, or wind (wind loads, or wind combined with static loads).",
                kind="choice",
                choices=("static", "wind"),
            ),
            Param(
                "position",
                "central in the trough; one_quarter_point; both_quarter_points (one fastener at each).",
                kind="choice",
                choices=tuple(POSITION),
                default="central",
                default_reason="Fastener in the middle of the trough.",
            ),
            Param(
                "support_thickness",
                "Thickness t_sup of the supporting member.",
                unit="mm",
                symbol="t_sup",
                required=False,
                **_POS,
            ),
            Param(
                "support_ultimate_strength",
                "Ultimate strength f_u,sup of the supporting member.",
                unit="MPa",
                symbol="f_u,sup",
                required=False,
                **_POS,
            ),
            Param("thread_pitch", "Thread pitch s of the screw.", unit="mm", symbol="s", required=False, **_POS),
            Param(
                "pull_out_resistance",
                "Tested design pull-out resistance F_o,Rd of a pin. Optional.",
                unit="kN",
                symbol="F_o,Rd",
                required=False,
                **_POS,
            ),
            Param(
                "tension_force",
                "Design tension per fastener F_t,Ed. Optional.",
                unit="kN",
                symbol="F_t,Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "shear_force",
                "Design shear per fastener F_v,Ed, for (8.2). Optional.",
                unit="kN",
                symbol="F_v,Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "shear_resistance",
                "min(F_b,Rd, F_n,Rd) from table 8.2 or 8.3, for (8.2). Optional.",
                unit="kN",
                symbol="F_v,Rd",
                required=False,
                **_POS,
            ),
            Param(
                "gamma_m2",
                "Partial factor γ_M2.",
                symbol="γ_M2",
                default=1.25,
                default_reason="EN 1993-1-3 8.3(5) recommended value.",
                **_POS,
            ),
        ),
        outputs=(
            Output("pull_through_resistance", "F_p,Rd, with the position factor.", "kN", "F_p,Rd"),
            Output("pull_out_resistance", "F_o,Rd.", "kN", "F_o,Rd"),
            Output("tension_resistance", "min(F_p,Rd, F_o,Rd).", "kN", "F_t,Rd"),
            Output("tension_utilization", "F_t,Ed/min(F_p,Rd, F_o,Rd).", "1", "η_t"),
            Output("interaction", "Left side of (8.2).", "1", "η"),
            Output("position_factor", "1.0, 0.9 or 0.7 (figure 8.2).", "1", "k_pos", intermediate=True),
            Output("pull_out_factor", "0.45 or 0.65.", "1", "c_o", intermediate=True),
        ),
        formulas=(
            "F_p,Rd = d_w·t·f_u/γ_M2 (static); 0.5·d_w·t·f_u/γ_M2 (wind); × 0.9 or 0.7 off-centre",
            "F_o,Rd = 0.45·d·t_sup·f_u,sup/γ_M2 (t_sup/s < 1); 0.65·d·t_sup·f_u,sup/γ_M2 (t_sup/s ≥ 1)",
            "F_t,Ed/min(F_p,Rd, F_o,Rd) + F_v,Ed/min(F_b,Rd, F_n,Rd) ≤ 1 (8.2)",
        ),
        assumptions=(
            "The washer is rigid enough not to deform or pull over the head, as the tables assume.",
            "The tension resistance of the fastener itself comes from tests and is not checked.",
        ),
        limitations=(
            "Blind rivets and bolts in tension need tests (tables 8.1 and 8.4) and are not covered.",
            "The AISI S100 J4.4 rules named in the list are not covered.",
        ),
        sources=(EN_1993_1_3,),
        related=("mechanical/G-7310",),
        formula=_formula,
    )
)
