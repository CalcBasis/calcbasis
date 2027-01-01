"""mechanical/G-6504 — rotation capacity of beam-to-column joints for plastic analysis, EN 1993-1-8 6.4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6504"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-8:2005, Eurocode 3: Design of steel structures, part 1-8: Design of joints",
    publisher="CEN",
    license_status="method_cited",
    section="6.4.1(2), (3); 6.4.2(1) to (3) (6.32); 6.4.3(1), (2) (6.33), with AC1 and AC2",
    note="6.4.2 and 6.4.3 apply to S235, S275 and S355 and N_Ed ≤ 0.05N_pl,Rd in the connected member. No check is "
    "needed if M_j,Rd ≥ 1.2M_pl,Rd of the connected member. Bolted: adequate if M_j,Rd is governed by the column web "
    "panel in shear with d_wc/t_w ≤ 69ε; or, for end-plates and angle cleats, if governed by column flange or "
    "end-plate/cleat bending and t ≤ 0.36d√(f_ub/f_y); not adequate if governed by bolt shear. Welded: φ_Cd = "
    "0.025h_c/h_b with the web stiffened in compression and unstiffened in tension, φ_Cd = 0.015 rad unstiffened, "
    "provided M_j,Rd is not governed by the web panel in shear. Method cited; text not reproduced. Checked against "
    "the text of EN 1993-1-8:2005 (BS EN copy with the corrigenda) on 2026-12-19; clause numbers differ in the 2024 "
    "edition.",
)


def _need(v, names, what):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {what} needs {', '.join(missing)}. No result is returned.",
            hint="See 6.4.2 and 6.4.3.",
        )


def _formula(v, ctx):
    out = {}
    if v["joint_moment"] is not None and v["member_plastic_moment"] is not None:
        ratio = v["joint_moment"] / v["member_plastic_moment"]
        out["overstrength_ratio"] = ratio
        if ratio >= 1.2:
            out["adequate"] = 1
            ctx.warn("no_check_needed", "M_j,Rd ≥ 1.2M_pl,Rd: rotation capacity need not be checked (6.4.1(3)).")
            return out
    fy = v["yield_strength"]
    if fy > 355.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: f_y = {fy:g} MPa; 6.4.2 and 6.4.3 cover S235, S275 and S355 only. No result is returned.",
            hint="Use tests to EN 1990 annex D, or make M_j,Rd ≥ 1.2M_pl,Rd.",
        )
    if v["axial_ratio"] > 0.05:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: N_Ed/N_pl,Rd = {v['axial_ratio']:g} exceeds 0.05 (6.4.1(2)). No result is returned.",
            hint="The rules apply only with small axial force in the connected member.",
        )
    joint = v["joint"]
    if joint == "welded_stiffened":
        _need(v, ["column_depth", "beam_depth"], "a welded joint stiffened in compression")
        out["rotation_capacity"] = 0.025 * v["column_depth"] / v["beam_depth"]
    elif joint == "welded_unstiffened":
        out["rotation_capacity"] = 0.015
    elif joint == "bolted_plate_bending":
        _need(v, ["plate_thickness", "bolt_diameter", "bolt_ultimate"], "a joint governed by flange or plate bending")
        limit = 0.36 * v["bolt_diameter"] * math.sqrt(v["bolt_ultimate"] / fy)
        out["thickness_limit"] = limit
        out["thickness_ratio"] = v["plate_thickness"] / limit
        out["adequate"] = 1 if v["plate_thickness"] <= limit else 0
        if not out["adequate"]:
            ctx.warn("plate_too_thick", f"t = {v['plate_thickness']:g} mm exceeds 0.36d√(f_ub/f_y) = {limit:.1f} mm.")
    elif joint == "bolted_web_panel":
        _need(v, ["web_depth", "web_thickness"], "a joint governed by the column web panel")
        slender = v["web_depth"] / v["web_thickness"]
        limit = 69.0 * math.sqrt(235.0 / fy)
        out["web_slenderness"] = slender
        out["web_limit"] = limit
        out["adequate"] = 1 if slender <= limit else 0
        if not out["adequate"]:
            ctx.warn("slender_web", f"d_wc/t_w = {slender:.1f} exceeds 69ε = {limit:.1f}.")
    else:
        out["adequate"] = 0
        ctx.warn(
            "bolt_shear", "A joint governed by bolt shear should not be assumed to have rotation capacity (6.4.2(3))."
        )
    if "rotation_capacity" in out and v["required_rotation"] is not None:
        out["adequate"] = 1 if out["rotation_capacity"] >= v["required_rotation"] else 0
        if not out["adequate"]:
            ctx.warn(
                "rotation_short",
                f"φ_Cd = {out['rotation_capacity']:.4f} rad is less than the required {v['required_rotation']:g} rad.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rotation capacity of beam-to-column joints for plastic global analysis (EN 1993-1-8 6.4)",
        version="1.0.0",
        summary=(
            "Checks whether a bolted or welded beam-to-column joint at a plastic hinge has enough rotation capacity, "
            "to EN 1993-1-8 6.4: the 1.2M_pl,Rd exemption, the bolted-joint rules (web panel in shear, plate bending "
            "with t ≤ 0.36d√(f_ub/f_y), bolt shear not ductile) and the welded-joint rotation capacity φ_Cd."
        ),
        keywords=(
            "EN 1993-1-8 6.4",
            "rotation capacity",
            "joint ductility",
            "phi Cd",
            "plastic global analysis joint",
            "欧标",
            "节点转动能力",
            "节点延性",
            "塑性分析节点",
        ),
        inputs=(
            Param(
                "joint",
                "welded_stiffened (compression zone stiffened, tension not), welded_unstiffened, bolted_plate_bending "
                "(governed by column flange or end-plate/cleat bending), bolted_web_panel (governed by web panel shear) "
                "or bolted_bolt_shear.",
                kind="choice",
                choices=(
                    "welded_stiffened",
                    "welded_unstiffened",
                    "bolted_plate_bending",
                    "bolted_web_panel",
                    "bolted_bolt_shear",
                ),
            ),
            Param(
                "yield_strength",
                "Yield strength f_y of the relevant component (S235 to S355).",
                unit="MPa",
                symbol="f_y",
                **_POS,
            ),
            Param(
                "axial_ratio",
                "N_Ed/N_pl,Rd of the connected member.",
                symbol="N_Ed/N_pl,Rd",
                default=0.0,
                default_reason="axial force taken as small unless entered",
                hard_min=0.0,
            ),
            Param(
                "joint_moment",
                "M_j,Rd, for the 1.2M_pl,Rd exemption.",
                unit="kN*m",
                symbol="M_j,Rd",
                required=False,
                **_POS,
            ),
            Param(
                "member_plastic_moment",
                "M_pl,Rd of the connected member.",
                unit="kN*m",
                symbol="M_pl,Rd",
                required=False,
                **_POS,
            ),
            Param("column_depth", "Column depth h_c (welded).", unit="mm", symbol="h_c", required=False, **_POS),
            Param("beam_depth", "Beam depth h_b (welded).", unit="mm", symbol="h_b", required=False, **_POS),
            Param(
                "required_rotation",
                "Rotation required at the hinge, to compare with φ_Cd (welded).",
                unit="rad",
                symbol="φ_req",
                required=False,
                **_POS,
            ),
            Param(
                "plate_thickness",
                "Thickness t of the column flange or the end-plate or tension flange cleat.",
                unit="mm",
                symbol="t",
                required=False,
                **_POS,
            ),
            Param(
                "bolt_diameter",
                "Nominal bolt diameter d.",
                unit="mm",
                symbol="d",
                required=False,
                **_POS,
                metric_thread=True,
            ),
            Param("bolt_ultimate", "Bolt ultimate strength f_ub.", unit="MPa", symbol="f_ub", required=False, **_POS),
            Param("web_depth", "d_wc of the column web.", unit="mm", symbol="d_wc", required=False, **_POS),
            Param("web_thickness", "Column web thickness t_w.", unit="mm", symbol="t_w", required=False, **_POS),
        ),
        outputs=(
            Output("adequate", "1 if the rotation capacity is adequate, 0 if not.", "1"),
            Output("rotation_capacity", "φ_Cd of a welded joint (6.33 or 0.015).", "rad", "φ_Cd"),
            Output("thickness_limit", "0.36d√(f_ub/f_y) (6.32).", "mm", "t_max"),
            Output("thickness_ratio", "t/t_max.", "1"),
            Output("web_slenderness", "d_wc/t_w.", "1", "d_wc/t_w"),
            Output("web_limit", "69ε.", "1", "69ε"),
            Output("overstrength_ratio", "M_j,Rd/M_pl,Rd.", "1"),
        ),
        formulas=(
            "M_j,Rd ≥ 1.2M_pl,Rd: no check needed",
            "bolted, web panel: d_wc/t_w ≤ 69ε",
            "bolted, plate bending: t ≤ 0.36d√(f_ub/f_y)",
            "welded, stiffened in compression: φ_Cd = 0.025h_c/h_b",
            "welded, unstiffened: φ_Cd = 0.015 rad",
        ),
        assumptions=(
            "The joint type names the component that governs M_j,Rd; finding that component is a separate calculation.",
            "For welded joints M_j,Rd is not governed by the column web panel in shear (6.4.3(1)).",
        ),
        limitations=(
            "Other joints need tests to EN 1990 annex D (6.4.1(4)).",
            "Steel grades above S355 are not covered by 6.4.2 and 6.4.3.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-6502", "mechanical/G-6002", "mechanical/G-6505"),
        formula=_formula,
    )
)
