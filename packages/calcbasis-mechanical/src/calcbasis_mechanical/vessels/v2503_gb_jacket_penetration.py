"""mechanical/V-2503 — closure of a nozzle that passes through a jacket (GB/T 150.3 annex G, table G.3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2503"
CLOSURES = ("nozzle_wall", "radiused", "flexible_torus", "flexible_with_cylinder")
THIN_WALL_SHARE = 0.4
TOL = 1e-9

GB1503_G = Source(
    title="GB/T 150.3-2024, Pressure vessels, Part 3: Design, annex G (jacketed vessels), clause G.4.3.4 and table G.3",
    publisher="SAC (Standardization Administration of China)",
    license_status="method_cited",
    note="Read from the standard: table G.3, sketches 1, 3 and 5, with the thickness formulas of the flexible "
    "element and the weld dimensions. The table gives no validity limit for the flexible-element formula; it "
    "is a thin-wall membrane formula, so pressures above 0.4 times the joint efficiency times the allowable "
    "stress are refused here, which is our limit. The verification cases are separate arithmetic on these "
    "formulas; no published worked example was found to compare with. ASME VIII-1 appendix 9, which has "
    "comparable rules, was not read and is not covered. The standard's text is not reproduced here.",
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
    closure, t_j = v["closure_type"], v["jacket_shell_thickness"]
    out = {"minimum_weld_a": 2.0 * t_j, "minimum_weld_b": t_j}
    if closure == "nozzle_wall":
        return out
    if closure == "radiused":
        t_rc = _need(v, "jacket_required_thickness", closure)
        out = {"minimum_corner_radius": 3.0 * t_j}
    else:
        p2 = _need(v, "jacket_pressure", closure)
        s_c = _need(v, "allowable_stress", closure)
        phi = _need(v, "joint_efficiency", closure)
        radius = _need(v, "torus_radius" if closure == "flexible_torus" else "opening_radius", closure)
        if p2 > THIN_WALL_SHARE * phi * s_c * (1.0 + TOL):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the jacket pressure {p2:g} MPa is above 0.4·φ·[σ] = "
                f"{THIN_WALL_SHARE * phi * s_c:.4g} MPa, beyond a thin-wall formula.",
                hint="The closure needs a detailed analysis.",
            )
        t_rc = p2 * radius / (phi * s_c - 0.5 * p2)
        if v["inner_closure_thickness"] is not None:
            out["minimum_weld_c"] = 1.25 * v["inner_closure_thickness"]
    out["required_closure_thickness"] = t_rc
    t_c = v["closure_thickness"]
    if t_c is not None:
        out["thickness_ratio"] = t_rc / t_c
        if t_c < t_rc * (1.0 - TOL):
            ctx.warn("closure_too_thin", f"The closure thickness {t_c:g} mm is below the required {t_rc:.4g} mm.")
    return out


def _pos(name, text, unit, symbol, required=False):
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Closure of a nozzle through a jacket (GB/T 150.3 annex G)",
        version="1.0.0",
        summary=(
            "Closure between a jacket and a nozzle of the inner vessel that passes through it, to GB/T 150.3-2024 "
            "annex G table G.3: the required thickness of a radiused closure and of a flexible (toroidal) "
            "element, and the least weld dimensions."
        ),
        keywords=(
            "jacket penetration",
            "nozzle through jacket",
            "jacket nozzle closure",
            "flexible closure element",
            "GB/T 150.3 annex G",
            "穿过夹套的接管",
            "夹套接管封闭件",
            "夹套开孔",
            "柔性元件",
            "夹套穿透件",
        ),
        inputs=(
            Param(
                "closure_type",
                "nozzle_wall: the jacket is welded to the nozzle wall, which acts as the closure. radiused: a "
                "closure with a corner radius between jacket and nozzle. flexible_torus: a flexible toroidal "
                "element joined directly to the jacket. flexible_with_cylinder: a flexible element with a "
                "cylindrical part between it and the jacket. No default.",
                kind="choice",
                choices=CLOSURES,
            ),
            _pos("jacket_shell_thickness", "Nominal thickness of the jacket shell.", "mm", "t_j", True),
            _pos(
                "jacket_required_thickness",
                "Required (calculated) thickness of the jacket shell. For radiused.",
                "mm",
                "t_rj",
            ),
            _pos("jacket_pressure", "Calculation pressure of the jacket. For the flexible kinds.", "MPa", "P_2"),
            _pos(
                "allowable_stress",
                "Allowable stress of the closure material at design temperature. For the flexible kinds.",
                "MPa",
                "[σ]_c^t",
            ),
            Param(
                "joint_efficiency",
                "Weld joint efficiency of the closure. For the flexible kinds. No default.",
                unit="1",
                symbol="φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            _pos("torus_radius", "Radius of the toroidal section. For flexible_torus.", "mm", "r"),
            _pos(
                "opening_radius",
                "Radius of the opening in the jacket where the nozzle passes. For flexible_with_cylinder.",
                "mm",
                "R_p",
            ),
            _pos(
                "inner_closure_thickness",
                "Thickness of the closure part attached to the inner vessel, for its weld (optional, flexible kinds).",
                "mm",
                "t_c1",
            ),
            _pos(
                "closure_thickness",
                "Thickness of the closure or flexible element as built (optional).",
                "mm",
                "t_c",
            ),
        ),
        outputs=(
            Output(
                "required_closure_thickness",
                "Required thickness of the radiused closure or the flexible element.",
                "mm",
                "t_rc",
            ),
            Output("thickness_ratio", "Required over actual thickness; 1 or less passes.", "1", "t_rc/t_c"),
            Output("minimum_weld_a", "Least weld dimension a at the jacket.", "mm", "a_min"),
            Output("minimum_weld_b", "Least weld dimension b at the jacket.", "mm", "b_min"),
            Output("minimum_weld_c", "Least weld dimension c at the inner closure part.", "mm", "c_min"),
            Output("minimum_corner_radius", "Smallest corner radius of the radiused closure.", "mm", "r_min"),
        ),  # fmt: skip
        formulas=(
            "nozzle wall as closure:   a ≥ 2·t_j,   b ≥ t_j",
            "radiused:   t_rc = t_rj,   r ≥ 3·t_j",
            "flexible torus:   t_rc = P_2·r/(φ·[σ]_c^t − 0.5·P_2)",
            "flexible element with cylinder:   t_rc = P_2·R_p/(φ·[σ]_c^t − 0.5·P_2);   a ≥ 2·t_j,   b ≥ t_j,   c ≥ 1.25·t_c1",
        ),
        assumptions=(
            "Only jacket pressure acts on the closure, as in the table; axial loads on the nozzle and "
            "differential expansion have to be considered separately.",
        ),
        limitations=(
            "The closure kinds of the table that are designed as shells under external pressure are not "
            "covered; use the external-pressure rules for them, and for the part of a flexible closure that is "
            "attached to the inner vessel.",
            "Opening reinforcement of the inner vessel and of the jacket is separate; their reinforcement "
            "zones may not overlap.",
            "Materials with a yield-to-tensile ratio of at most 0.625 and no pressure cycling; not checked here.",
            "The weld between closure and nozzle or inner vessel follows the standard's sketch and is not sized here.",
        ),
        sources=(GB1503_G,),
        related=("mechanical/V-2502", "mechanical/V-2501", "mechanical/V-4012"),
        formula=_formula,
    )
)
