"""mechanical/V-2308 — flat covers, GB/T 150.3-2024 clause 7.9 (7.9.3 and 7.9.4)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2308"

GB_7_9 = Source(
    title="GB/T 150.3-2024 Pressure vessels, Part 3: Design, clause 7.9 (flat covers), 7.9.3 and 7.9.4",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2024 edition and restated here in our own words. Circular cover: "
    "δ_p = D_c·√(K·p_c/([σ]^t·φ)), formula (7-40). Non-circular cover: δ_p = a·√(K·Z·p_c/([σ]^t·φ)) with "
    "Z = 3.4 − 2.4·a/b, not above 2.5, formula (7-41); with a bolted gasket joint δ_p = a·√(K·p_c/([σ]^t·φ)), "
    "formula (7-42), where K already contains Z. The structural factor K follows table 7-9 by the number of "
    "the sketch: 1, cover with a knuckle and straight flange, 0.145 (circular only, up to 0.6 MPa, flange "
    "length at least 1.1·√(D_c·δ_ep), knuckle radius at least 3·δ_ep); 2 and 3, fillet or combined welds, "
    "0.4·m with m = δ/δ_e of the cylinder and not below 0.3 (0.4 when non-circular); 4 and 5, 0.44·m and not "
    "below 0.3 (0.44 when non-circular); 6, locked butt weld, 0.4·m and not below 0.3; 7, locked butt weld, "
    "0.4 where the cylinder is thickened to at least 1.25·δ over 2·√(D_c·δ_e), otherwise 0.5 (6 and 7 "
    "circular only); 8, cover bolted with a full-face joint, 0.25; 9 and 10, bolted with a gasket inside the "
    "bolt circle, 0.3 + 1.78·W·L_G/(p_c·D_c³) in operation and 1.78·W·L_G/(p_c·D_c³) at gasket seating "
    "(non-circular: 0.3·Z + 6·W·L_G/(p_c·L·a²) and 6·W·L_G/(p_c·L·a²)), the larger thickness governing, "
    "with the allowable stress at ambient temperature for seating. The weld sizes that go with each sketch "
    "are in the table and are not checked here. For the plastic-design joints of table 7-10, K is read from "
    "figures 7-23 and 7-24, which are not reproduced: K is then an input. Bolt loads W come from the flange "
    "chapter (chapter 9). Stiffened covers (7.9.5) are not included. The 2011 edition (clause 5.9) was not "
    "read.",
)

WELDED = {
    "fillet_welded_2_3": 0.40,
    "fillet_welded_4_5": 0.44,
    "locked_butt_6": 0.40,
}
ATTACHMENTS = (
    "flanged_knuckle_1",
    "fillet_welded_2_3",
    "fillet_welded_4_5",
    "locked_butt_6",
    "locked_butt_thick_shell_7a",
    "locked_butt_7b",
    "bolted_full_face_8",
    "bolted_gasket_9_10",
    "table_7_10",
)
CIRCULAR_ONLY = ("flanged_knuckle_1", "locked_butt_6", "locked_butt_thick_shell_7a", "locked_butt_7b", "table_7_10")


def shape_factor(short: float, long: float) -> float:
    return min(3.4 - 2.4 * short / long, 2.5)


def _need(v, name: str, why: str) -> float:
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: {why} needs {name}.", hint=f"Give {name}.")
    return v[name]


def _formula(v, ctx):
    p, attachment = v["design_pressure"], v["attachment"]
    f = v["allowable_stress"] * v["joint_efficiency"]
    circular = v["shape"] == "circular"
    out = {}
    if circular:
        size = _need(v, "calculation_diameter", "a circular cover")
        z = 1.0
    else:
        if attachment in CIRCULAR_ONLY:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the attachment {attachment} is for circular covers "
                "only (table 7-9). No result is returned.",
                hint="Non-circular covers use sketches 2 to 5 and 8 to 10.",
            )
        size = _need(v, "short_span", "a non-circular cover")
        long = _need(v, "long_span", "a non-circular cover")
        if long < size:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the long span is below the short span. No result "
                "is returned.",
                hint="short_span is the smaller dimension.",
            )
        z = out["shape_factor"] = shape_factor(size, long)

    if attachment == "bolted_gasket_9_10":
        arm = _need(v, "gasket_moment_arm", "a cover bolted with a gasket")
        w_op = _need(v, "operating_bolt_load", "a cover bolted with a gasket")
        w_seat = _need(v, "seating_bolt_load", "a cover bolted with a gasket")
        f_seat = _need(v, "ambient_allowable_stress", "a cover bolted with a gasket") * v["joint_efficiency"]
        if circular:
            moment = 1.78 * arm / (p * size**3)
            k_op, k_seat = 0.3 + moment * w_op, moment * w_seat
        else:
            perimeter = _need(v, "bolt_perimeter", "a non-circular cover bolted with a gasket")
            moment = 6.0 * arm / (p * perimeter * size**2)
            k_op, k_seat = 0.3 * z + moment * w_op, moment * w_seat
        out["operating_thickness"] = size * math.sqrt(k_op * p / f)
        out["seating_thickness"] = size * math.sqrt(k_seat * p / f_seat)
        out["structural_factor"] = k_op
        out["seating_factor"] = k_seat
        out["required_thickness"] = max(out["operating_thickness"], out["seating_thickness"])
        return out

    if attachment == "table_7_10":
        k = _need(v, "factor_k", "a joint of table 7-10")
    elif attachment == "flanged_knuckle_1":
        k = 0.145
        if p > 0.6 * (1.0 + 1.0e-9):
            ctx.warn("pressure_above_sketch_limit", "Sketch 1 of table 7-9 is limited to 0.6 MPa.")
    elif attachment in WELDED:
        if circular:
            m = _need(v, "shell_required_thickness", attachment) / _need(v, "shell_effective_thickness", attachment)
            out["thickness_ratio"] = m
            k = max(WELDED[attachment] * m, 0.3)
            if m > 1.0 + 1.0e-9:
                ctx.warn(
                    "shell_thinner_than_required",
                    f"m = δ/δ_e = {m:.3g} is above 1: the cylinder is thinner than its own required thickness.",
                )
        else:
            k = WELDED[attachment]
    else:
        k = {"locked_butt_thick_shell_7a": 0.4, "locked_butt_7b": 0.5, "bolted_full_face_8": 0.25}[attachment]
    out["structural_factor"] = k
    out["required_thickness"] = size * math.sqrt(k * z * p / f)
    return out


def _opt(name: str, text: str, unit: str, symbol: str, **more) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Flat cover thickness with structural factor K (GB/T 150.3)",
        version="1.0.0",
        summary=(
            "Thickness of a circular or non-circular flat cover by GB/T 150.3-2024 clause 7.9: the structural "
            "factor K of the welded, locked or bolted attachment, the shape factor Z of non-circular covers, "
            "and the operating and gasket seating cases of a cover bolted with a gasket."
        ),
        keywords=(
            "flat cover",
            "flat head GB 150",
            "GB/T 150.3",
            "structural factor K",
            "bolted flat cover",
            "blind cover thickness",
            "non-circular flat cover",
            "国标平盖",
            "平盖厚度",
            "结构特征系数",
            "非圆形平盖",
            "螺栓连接平盖",
        ),
        inputs=(
            Param(
                "design_pressure",
                "Calculation pressure p_c.",
                unit="MPa",
                symbol="p_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress",
                "Allowable stress [σ]^t of the cover at the design temperature.",
                unit="MPa",
                symbol="[σ]^t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joint_efficiency",
                "Welded joint efficiency φ of the cover (1 for a cover without welds).",
                unit="1",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("shape", "Circular or non-circular cover.", kind="choice", choices=("circular", "non_circular")),
            Param(
                "attachment",
                "Attachment by the sketch number of table 7-9, or table_7_10 with K given.",
                kind="choice",
                choices=ATTACHMENTS,
            ),
            _opt("calculation_diameter", "Calculation diameter D_c of a circular cover.", "mm", "D_c"),
            _opt("short_span", "Short span a of a non-circular cover.", "mm", "a"),
            _opt("long_span", "Long span b of a non-circular cover.", "mm", "b"),
            _opt("shell_required_thickness", "Required thickness δ of the cylinder (sketches 2 to 6).", "mm", "δ"),
            _opt("shell_effective_thickness", "Effective thickness δ_e of the cylinder (2 to 6).", "mm", "δ_e"),
            _opt("operating_bolt_load", "Bolt design load W in operation (sketches 9, 10).", "N", "W_p"),
            _opt("seating_bolt_load", "Bolt design load W at gasket seating (sketches 9, 10).", "N", "W_a"),
            _opt("gasket_moment_arm", "Radial distance L_G from bolt circle to gasket reaction.", "mm", "L_G"),
            _opt("ambient_allowable_stress", "Allowable stress of the cover at ambient temperature.", "MPa", "[σ]"),
            _opt("bolt_perimeter", "Perimeter L through the bolt centres of a non-circular cover.", "mm", "L"),
            _opt("factor_k", "K read from figure 7-23 or 7-24 (attachment table_7_10).", "1", "K", hard_max=1.0),
        ),
        outputs=(
            Output("required_thickness", "Calculation thickness of the cover.", "mm", "δ_p"),
            Output("structural_factor", "Structural factor K (operating case for sketches 9, 10).", "1", "K"),
            Output("shape_factor", "Shape factor Z of a non-circular cover.", "1", "Z"),
            Output("operating_thickness", "Thickness for the operating case.", "mm", "δ_p,op", intermediate=True),
            Output("seating_thickness", "Thickness for gasket seating.", "mm", "δ_p,a", intermediate=True),
            Output("seating_factor", "K at gasket seating.", "1", "K_a", intermediate=True),
            Output("thickness_ratio", "m = δ/δ_e of the cylinder.", "1", "m", intermediate=True),
        ),
        formulas=(
            "δ_p = D_c·√( K·p_c / ([σ]^t·φ) )",
            "non-circular: δ_p = a·√( K·Z·p_c / ([σ]^t·φ) ), Z = 3.4 − 2.4·a/b ≤ 2.5",
            "bolted with gasket: K = 0.3 + 1.78·W·L_G / (p_c·D_c³) in operation, 1.78·W·L_G / (p_c·D_c³) at seating",
            "non-circular bolted: K = 0.3·Z + 6·W·L_G / (p_c·L·a²) in operation, 6·W·L_G / (p_c·L·a²) at seating",
        ),
        assumptions=(
            "Cover without openings, or with openings that are fully reinforced.",
            "The weld sizes and proportions shown with each sketch of the table are met.",
        ),
        limitations=(
            "K of table 7-10 comes from figures of the standard that are not included.",
            "Bolt loads are inputs; stiffened covers are not covered.",
            "The result is a calculation thickness: add corrosion allowance and tolerances.",
        ),
        sources=(GB_7_9,),
        related=("mechanical/V-2301", "mechanical/V-2302", "mechanical/V-2311"),
        formula=_formula,
    )
)
