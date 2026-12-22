"""mechanical/V-2502 — thickness of the closure between a full jacket and the inner vessel (GB/T 150.3 annex G)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2502"
CLOSURES = ("radiused", "knuckle", "ring")
JACKET_TYPES = ("1", "2", "3", "4", "5")
RADIUSED_TYPES = ("1", "2", "4")
RADIUSED_LIMIT = 16.0
KNUCKLE_FACTOR = 0.707
RING_FACTOR = 1.414
TOL = 1e-9

GB1503_G = Source(
    title="GB/T 150.3-2024, Pressure vessels, Part 3: Design, annex G (jacketed vessels), clause G.4.3.3 and table G.2",
    publisher="SAC (Standardization Administration of China)",
    license_status="method_cited",
    note="Read from the standard: table G.2, sketches 1, 2, 4, 5 and 6, with their thickness formulas, the "
    "limit on the jacket space and the weld throat of sketch 1. In the formula for the jacket space the "
    "standard prints a stress symbol it does not define; it is taken here as the allowable stress of the "
    "closure material, which is our reading. The standard gives the formula as the allowed width of the jacket "
    "space with R_j, the jacket inside radius, which itself contains the space; from version 1.1.0 the largest "
    "space is found by solving the formula with R_j = R_s + j (rechecked on 2026-12-22 against sketch 5 of "
    "table G.2, 2024 edition). The verification cases are separate arithmetic on these "
    "formulas; no published worked example was found to compare with. ASME VIII-1 appendix 9, which has "
    "comparable closure rules, was not read and is not covered. The standard's text is not reproduced here.",
)


def _need(v, name, closure):
    if v[name] is None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {name} is needed for closure_type {closure}.",
            hint="See the input descriptions for which values each closure needs.",
        )
    return v[name]


def _formula(v, ctx):
    closure, jtype = v["closure_type"], v["jacket_type"]
    p2, s_c, phi = v["jacket_pressure"], v["allowable_stress"], v["joint_efficiency"]
    t_c = v["closure_thickness"]
    out = {}
    if closure == "radiused":
        if jtype not in RADIUSED_TYPES:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the radiused closure is for jacket types 1, 2 "
                f"and 4, not type {jtype}.",
                hint="Use closure_type knuckle or ring.",
            )
        t_rj = _need(v, "jacket_required_thickness", closure)
        t_rc = t_rj
        if t_rc > RADIUSED_LIMIT * (1.0 + TOL):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the radiused closure is limited to a required "
                f"thickness of {RADIUSED_LIMIT:g} mm; the jacket shell needs {t_rj:g} mm.",
                hint="Use closure_type knuckle or ring.",
            )
        if t_c is not None:
            out["minimum_corner_radius"] = 3.0 * t_c
            out["minimum_weld_throat"] = (0.7 if jtype == "1" else 0.83) * t_c
    else:
        j = _need(v, "jacket_space", closure)
        plate = KNUCKLE_FACTOR * j * math.sqrt(p2 / (phi * s_c))
        if closure == "knuckle":
            t_rj = _need(v, "jacket_required_thickness", closure)
            t_rc = max(plate, t_rj)
            if t_c is not None:
                out["minimum_corner_radius"] = 3.0 * t_c
        elif jtype == "1":
            t_rj = _need(v, "jacket_required_thickness", closure)
            t_rc = max(2.0 * t_rj, plate)
        else:
            r_s = _need(v, "inner_outside_radius", closure)
            t_s = _need(v, "inner_shell_thickness", closure)
            t_j = _need(v, "jacket_shell_thickness", closure)
            r_j = r_s + j
            t_rc = RING_FACTOR * math.sqrt(p2 * r_s * j / (phi * s_c))
            # j ≤ 2·[σ]·t_s²/(P_2·R_j) − (t_s + t_j)/2 with R_j = R_s + j: the largest j solves
            # (j + c)·(R_s + j) = K, c = (t_s + t_j)/2, K = 2·[σ]·t_s²/P_2.
            c_half, k_term = (t_s + t_j) / 2.0, 2.0 * s_c * t_s**2 / p2
            b_term = r_s + c_half
            j_max = (-b_term + math.sqrt(b_term**2 - 4.0 * (c_half * r_s - k_term))) / 2.0
            out["allowable_jacket_space"] = j_max
            out["space_limit_at_design"] = k_term / r_j - c_half
            if j_max <= 0.0 or j > j_max * (1.0 + TOL):
                ctx.warn(
                    "jacket_space_above_limit",
                    f"The jacket space {j:g} mm is above the width the inner shell allows, {max(j_max, 0.0):.4g} mm.",
                )
    out["required_closure_thickness"] = t_rc
    if t_c is not None:
        out["thickness_ratio"] = t_rc / t_c
        if t_c < t_rc * (1.0 - TOL):
            ctx.warn(
                "closure_too_thin",
                f"The closure thickness {t_c:g} mm is below the required {t_rc:.4g} mm.",
            )
    return out


def _len(name, text, symbol, required=False):
    return Param(name, text, unit="mm", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Jacket closure thickness (GB/T 150.3 annex G)",
        version="1.1.0",
        summary=(
            "Required thickness of the closure that joins a full jacket to the inner vessel, to GB/T 150.3-2024 "
            "annex G table G.2: a radiused (flanged) closure, a knuckle closure and a flat ring closure, with "
            "the largest jacket space the inner shell allows for a ring closure and the corner radius and "
            "weld throat of the radiused kinds."
        ),
        keywords=(
            "jacket closure",
            "jacket closure thickness",
            "jacket sealing ring",
            "jacket space",
            "GB/T 150.3 annex G",
            "夹套封闭件",
            "封闭件厚度",
            "夹套封口环",
            "夹套间距",
            "整体夹套",
        ),
        inputs=(
            Param(
                "closure_type",
                "radiused: closure flanged from the jacket shell with a corner radius, welded to the inner shell "
                "(jacket types 1, 2 and 4). knuckle: closure with a full knuckle between jacket and inner "
                "shell, full-penetration weld. ring: flat ring between jacket and inner shell. No default.",
                kind="choice",
                choices=CLOSURES,
            ),
            Param(
                "jacket_type",
                "Jacket type of the standard: 1 jacket on part of the shell; 2 on part of the shell and one "
                "head; 3 on part of one head; 4 on the shell and one head with a support in between; 5 on the "
                "shell, one head and part of the other. No default.",
                kind="choice",
                choices=JACKET_TYPES,
            ),
            Param(
                "jacket_pressure",
                "Calculation pressure of the jacket.",
                unit="MPa",
                symbol="P_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress",
                "Allowable stress of the closure material at design temperature.",
                unit="MPa",
                symbol="[σ]_c^t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joint_efficiency",
                "Weld joint efficiency of the closure. No default.",
                unit="1",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            _len(
                "jacket_space",
                "Jacket inside radius minus inner shell outside radius. For knuckle and ring.",
                "j",
            ),
            _len(
                "jacket_required_thickness",
                "Required (calculated) thickness of the jacket shell. For radiused, knuckle, and ring on a "
                "type 1 jacket.",
                "t_rj",
            ),
            _len("inner_outside_radius", "Outside radius of the inner shell. For ring on types 2 to 5.", "R_s"),
            _len(
                "inner_shell_thickness",
                "Nominal thickness of the inner shell. For ring on types 2 to 5.",
                "t_s",
            ),
            _len(
                "jacket_shell_thickness",
                "Nominal thickness of the jacket shell. For ring on types 2 to 5.",
                "t_j",
            ),
            _len(
                "closure_thickness",
                "Thickness of the closure as built (optional): compared with the requirement and used for the "
                "corner radius and weld throat.",
                "t_c",
            ),
        ),
        outputs=(
            Output("required_closure_thickness", "Required thickness of the closure.", "mm", "t_rc"),
            Output("thickness_ratio", "Required over actual closure thickness; 1 or less passes.", "1", "t_rc/t_c"),
            Output(
                "allowable_jacket_space",
                "Largest jacket space the inner shell allows with a ring closure (types 2 to 5): the width at "
                "which the standard's limit, evaluated with R_j = R_s + j, equals j. Independent of the "
                "jacket_space entered.",
                "mm",
                "j_max",
            ),
            Output(
                "space_limit_at_design",
                "Right-hand side of the standard's limit evaluated at the jacket space entered; the jacket "
                "space passes when it is not above this value (same verdict as j ≤ j_max).",
                "mm",
                "j_lim",
                intermediate=True,
            ),
            Output(
                "minimum_corner_radius",
                "Smallest corner radius of a radiused or knuckle closure.",
                "mm",
                "r_min",
            ),
            Output(
                "minimum_weld_throat",
                "Smallest throat of the weld between a radiused closure and the inner shell.",
                "mm",
                "Y_min",
            ),
        ),  # fmt: skip
        formulas=(
            "radiused:   t_rc = t_rj (at most 16 mm);   r ≥ 3·t_c;   Y ≥ 0.7·t_c (type 1) or 0.83·t_c (types 2, 4)",
            "knuckle:   t_rc = max(t_rj, 0.707·j·√(P_2/(φ·[σ]_c^t)));   r ≥ 3·t_c",
            "ring, type 1:   t_rc = max(2·t_rj, 0.707·j·√(P_2/(φ·[σ]_c^t)))",
            "ring, types 2 to 5:   t_rc = 1.414·√(P_2·R_s·j/(φ·[σ]_c^t));   j ≤ 2·[σ]_c^t·t_s²/(P_2·R_j) − (t_s + t_j)/2,   R_j = R_s + j",
            "j_max solves (j + (t_s + t_j)/2)·(R_s + j) = 2·[σ]_c^t·t_s²/P_2",
        ),
        assumptions=(
            "The closure carries jacket pressure only. Weight carried through the closure, external loads and "
            "the differential expansion of jacket and inner vessel have to be checked separately.",
            "The jacket inside radius is the inner shell outside radius plus the jacket space.",
        ),
        limitations=(
            "The radiused and ring closures need a material with a yield-to-tensile ratio of at most 0.625 and "
            "no pressure cycling; this is not checked here.",
            "A conical closure (sketch 3 of the table) is designed as a cone and is not covered; the closures "
            "of a jacket on a head only (type 3, sketch 7) are not covered either.",
            "Of the weld sizes only the throat of the radiused closure is given; the fillet and groove sizes "
            "of the ring closures depend on the sketch chosen and are in the standard.",
            "A ring closure on a type 1 jacket is limited to a required jacket thickness of 16 mm when it is "
            "attached by fillet welds; this is not checked here.",
        ),
        sources=(GB1503_G,),
        related=("mechanical/V-2501", "mechanical/V-2505", "mechanical/V-2508"),
        formula=_formula,
    )
)
