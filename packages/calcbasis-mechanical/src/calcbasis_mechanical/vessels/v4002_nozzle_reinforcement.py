"""mechanical/V-4002 — area replacement for a nozzle in a shell under internal pressure (ASME VIII-1 UG-37)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-4002"

UG37 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 1, UG-37 and UG-40: reinforcement "
    "required for openings in shells and formed heads, and limits of reinforcement",
    license_status="method_cited",
    note="Area replacement for a nozzle inserted through the vessel wall. The code text was not read. The formulas "
    "for A, A1 (both alternatives), A2 (with and without a pad), A3, A41, A42, A43 and A5 and the strength "
    "reduction factors were checked against a published fabricator's calculation (Paget Equipment, "
    "'Engineering example calculation', a 5 in. nozzle with a reinforcing pad on a 42 in. shell at 200 psi), "
    "which prints each formula with its numbers; that example is reproduced in the verification cases to four "
    "figures, for internal and for external pressure. The form of A2 without a pad, the smaller of 5·(t_n − "
    "t_rn)·f_r2·t and 5·(t_n − t_rn)·f_r2·t_n, is the same formula with t_e = 0. The limit of reinforcement "
    "along the wall, the larger of d and R_n + t_n + t on each side of the axis, and the form of A2 without a "
    "pad were found on 2026-12-22 in a public design guide (kezareng.com); the example confirms the value 2·d "
    "and the second form of A1 carries the other one.",
)


def _pos(name: str, text: str, symbol: str, unit: str = "mm", required: bool = True, zero: bool = False) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=not zero)


def geometry_inputs(required_text: str) -> tuple:
    """Inputs shared with the external pressure calculation (V-4004)."""
    return (
        _pos("opening_diameter", "Finished diameter of the opening in the corroded condition.", "d"),
        _pos("shell_thickness", "Thickness of the vessel wall as built, corroded.", "t"),
        _pos("shell_required_thickness", required_text, "t_r"),
        _pos("nozzle_thickness", "Thickness of the nozzle wall, corroded.", "t_n"),
        _pos(
            "nozzle_required_thickness",
            "Required thickness of a seamless nozzle wall for the same pressure.",
            "t_rn",
            zero=True,
        ),
        _pos("shell_allowable_stress", "Allowable stress of the vessel wall material.", "S_v", unit="MPa"),
        _pos("nozzle_allowable_stress", "Allowable stress of the nozzle material.", "S_n", unit="MPa"),
        Param(
            "joint_efficiency_e1",
            "E_1: 1 when the opening is in solid plate or passes through a circumferential joint; otherwise the "
            "efficiency of the joint the opening passes through. No default.",
            symbol="E_1",
            hard_min=0.0,
            hard_min_exclusive=True,
            hard_max=1.0,
        ),
        _pos(
            "outer_weld_leg", "Leg of the outward nozzle fillet weld (to the pad if there is one).", "w_41", zero=True
        ),
        _pos("pad_thickness", "Thickness of the reinforcing pad (optional).", "t_e", required=False),
        _pos(
            "pad_outside_diameter",
            "Outside diameter of the reinforcing pad (with pad_thickness).",
            "D_p",
            required=False,
        ),
        _pos(
            "pad_allowable_stress",
            "Allowable stress of the pad material (with a pad).",
            "S_p",
            unit="MPa",
            required=False,
        ),
        _pos(
            "pad_weld_leg",
            "Leg of the fillet weld at the outer edge of the pad (optional).",
            "w_42",
            required=False,
            zero=True,
        ),
        _pos(
            "inward_projection",
            "Length the nozzle projects inside the vessel wall (optional).",
            "h",
            required=False,
            zero=True,
        ),
        _pos(
            "inward_nozzle_thickness",
            "Thickness of the inward projection, corroded on both faces (with inward_projection).",
            "t_i",
            required=False,
        ),
        _pos("inner_weld_leg", "Leg of the inward nozzle fillet weld (optional).", "w_43", required=False, zero=True),
    )


AREA_OUTPUTS = (
    Output("required_area", "Required area of reinforcement.", "mm**2", "A"),
    Output("available_area", "Total area available.", "mm**2", "A_av"),
    Output("area_ratio", "Available area over required area.", "1", "A_av/A"),
    Output("shell_area", "Excess thickness of the vessel wall.", "mm**2", "A_1"),
    Output("nozzle_area", "Excess thickness of the nozzle wall outside the vessel.", "mm**2", "A_2"),
    Output("inward_nozzle_area", "Inward projection of the nozzle.", "mm**2", "A_3"),
    Output("outer_weld_area", "Outward nozzle weld.", "mm**2", "A_41", intermediate=True),
    Output("pad_weld_area", "Weld at the outer edge of the pad.", "mm**2", "A_42", intermediate=True),
    Output("inner_weld_area", "Inward nozzle weld.", "mm**2", "A_43", intermediate=True),
    Output("pad_area", "Reinforcing pad within the limit.", "mm**2", "A_5"),
    Output("limit_diameter", "Diameter of the limit of reinforcement along the wall.", "mm", "D_lim"),
)


def areas(v, ctx, calc_id: str, share: float, factor_f: float) -> dict:
    """UG-37 areas in mm². share is 1 for internal pressure and 0.5 for external pressure."""
    d, t, tr = v["opening_diameter"], v["shell_thickness"], v["shell_required_thickness"]
    tn, trn = v["nozzle_thickness"], v["nozzle_required_thickness"]
    sv, sn, e1 = v["shell_allowable_stress"], v["nozzle_allowable_stress"], v["joint_efficiency_e1"]
    te, dp, sp = v["pad_thickness"], v["pad_outside_diameter"], v["pad_allowable_stress"]
    pad = te is not None
    if pad != (dp is not None) or pad != (sp is not None):
        raise CalcError(
            "missing_input",
            f"{calc_id}: a reinforcing pad needs pad_thickness, pad_outside_diameter and pad_allowable_stress "
            "together.",
            hint="Leave all three out for a nozzle without a pad.",
        )
    if trn > tn:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: the nozzle wall is thinner than its own required "
            "thickness. No result is returned.",
            hint="Thicken the nozzle first (mechanical/V-4006 gives the minimum neck thickness).",
        )
    fr1 = fr2 = min(1.0, sn / sv)
    fr4 = min(1.0, sp / sv) if pad else 1.0
    fr3 = min(1.0, min(sn, sp) / sv) if pad else fr2
    excess = max(e1 * t - factor_f * tr, 0.0)
    loss = 2.0 * tn * (1.0 - fr1)
    required = share * (d * tr * factor_f + loss * tr * factor_f)
    a1 = max(d * excess - loss * excess, 2.0 * (t + tn) * excess - loss * excess, 0.0)
    a2 = min(5.0 * (tn - trn) * fr2 * t, 2.0 * (tn - trn) * fr2 * (2.5 * tn + (te if pad else 0.0)))
    h, ti = v["inward_projection"], v["inward_nozzle_thickness"]
    if (h is not None and h > 0.0) and ti is None:
        raise CalcError(
            "missing_input",
            f"{calc_id}: inward_projection needs inward_nozzle_thickness.",
            hint="Give the thickness of the projecting part after corrosion on both faces.",
        )
    a3 = min(5.0 * t * ti * fr2, 5.0 * ti * ti * fr2, 2.0 * h * ti * fr2) if h and ti else 0.0
    a41 = v["outer_weld_leg"] ** 2 * fr3
    a42 = (v["pad_weld_leg"] or 0.0) ** 2 * fr4 if pad else 0.0
    a43 = (v["inner_weld_leg"] or 0.0) ** 2 * fr2
    limit = 2.0 * max(d, d / 2.0 + tn + t)
    a5 = 0.0
    if pad:
        if dp <= d + 2.0 * tn:
            raise CalcError(
                "invalid_value",
                f"{calc_id}: the pad outside diameter must exceed the nozzle outside diameter d + 2·t_n.",
                hint="Give the outside diameter of the pad, not its width.",
            )
        a5 = (min(dp, limit) - d - 2.0 * tn) * te * fr4
        if dp > limit * (1.0 + 1.0e-9):
            ctx.warn(
                "pad_beyond_limit",
                f"The pad reaches beyond the limit of reinforcement ({limit:.1f} mm diameter); only the part "
                "inside the limit is counted.",
            )
    available = a1 + a2 + a3 + a41 + a42 + a43 + a5
    if available < required * (1.0 - 1.0e-9):
        ctx.warn(
            "reinforcement_insufficient",
            f"Available area {available:.0f} mm² is below the required {required:.0f} mm²: add or enlarge a "
            "pad, or thicken the nozzle or the shell.",
        )
    return {
        "required_area": required,
        "available_area": available,
        "area_ratio": available / required,
        "shell_area": a1,
        "nozzle_area": a2,
        "inward_nozzle_area": a3,
        "outer_weld_area": a41,
        "pad_weld_area": a42,
        "inner_weld_area": a43,
        "pad_area": a5,
        "limit_diameter": limit,
    }


AREA_FORMULAS = (
    "f_r1 = f_r2 = min(1, S_n/S_v), f_r3 = min(1, min(S_n, S_p)/S_v), f_r4 = min(1, S_p/S_v)",
    "A_1 = max[d·(E_1·t − F·t_r), 2·(t + t_n)·(E_1·t − F·t_r)] − 2·t_n·(E_1·t − F·t_r)·(1 − f_r1)",
    "A_2 = min[5·(t_n − t_rn)·f_r2·t, 2·(t_n − t_rn)·f_r2·(2.5·t_n + t_e)]",
    "A_3 = min(5·t·t_i·f_r2, 5·t_i²·f_r2, 2·h·t_i·f_r2)",
    "A_41 = w_41²·f_r3, A_42 = w_42²·f_r4, A_43 = w_43²·f_r2",
    "A_5 = (min(D_p, D_lim) − d − 2·t_n)·t_e·f_r4, D_lim = 2·max(d, d/2 + t_n + t)",
)
AREA_LIMITATIONS = (
    "Nozzle inserted through the wall with its axis normal to it; nozzles set on the surface and hillside or "
    "oblique nozzles are not covered.",
    "Large openings, openings close to each other and weld strength paths are separate checks.",
    "The welds are counted in full; check that they lie inside the limits of reinforcement.",
)


def _formula(v, ctx):
    return areas(v, ctx, CALC_ID, 1.0, v["correction_factor_f"])


register(
    Calculation(
        id=CALC_ID,
        name="Nozzle reinforcement by area replacement (ASME VIII-1 UG-37)",
        version="1.0.0",
        summary=(
            "Required and available reinforcement areas for a nozzle inserted in a cylindrical shell under "
            "internal pressure by ASME VIII-1 UG-37: shell and nozzle excess thickness, inward projection, welds "
            "and an optional reinforcing pad."
        ),
        keywords=(
            "nozzle reinforcement",
            "area replacement",
            "UG-37",
            "reinforcing pad",
            "opening reinforcement",
            "repad",
            "开孔补强",
            "等面积补强",
            "补强圈",
            "接管补强",
        ),
        inputs=(
            *geometry_inputs(
                "Required thickness of a seamless shell for the design pressure by the circumferential-stress "
                "formula (V-2002 with E = 1), without corrosion allowance."
            ),
            Param(
                "correction_factor_f",
                "Factor F for the plane considered; 1 except for integrally reinforced nozzles in cylinders and "
                "cones, where the code figure allows less off the longitudinal plane.",
                symbol="F",
                default=1.0,
                default_reason="F = 1 applies to every plane of every nozzle and is the only value for nozzles "
                "with a pad",
                hard_min=0.5,
                hard_max=1.0,
            ),
        ),
        outputs=AREA_OUTPUTS,
        formulas=("A = d·t_r·F + 2·t_n·t_r·F·(1 − f_r1)", *AREA_FORMULAS),
        assumptions=(
            "All dimensions are in the corroded condition.",
            "The pad, if any, is as wide as its outside diameter says all round the nozzle.",
        ),
        limitations=AREA_LIMITATIONS,
        sources=(UG37,),
        related=("mechanical/V-4001", "mechanical/V-4004", "mechanical/V-4006", "mechanical/V-2002"),
        formula=_formula,
    )
)
