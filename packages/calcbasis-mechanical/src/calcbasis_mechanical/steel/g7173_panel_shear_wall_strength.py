"""mechanical/G-7173 — strength of a panel-sheathed cold-formed steel shear wall, AISI S240-20 B5.2 and S400-20 E1, E6."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import available, basis_param, s240, s400

CALC_ID = "mechanical/G-7173"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
ASPECT = {"wood": 4.0, "gypsum": 2.0, "fiberboard": 1.0}
SHARE = 1.0 + 1e-6


def _need(value, name, hint):
    if value is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: {name} is needed for this wall. No result is returned.", hint=hint
        )
    return value


def _sheathing(v):
    """Unit strength of the whole wall without the slenderness factor."""
    first, second = v["unit_strength"], v["second_unit_strength"]
    if v["arrangement"] == "one_face":
        return first
    second = _need(second, "second_unit_strength", "Enter the unit strength of the other face or part.")
    weak, strong = min(first, second), max(first, second)
    if v["arrangement"] == "both_faces":
        return max(2.0 * weak, strong)
    own = _need(v["stronger_length"], "stronger_length", "Enter the length with the stronger sheathing.")
    if own > v["wall_length"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: stronger_length is above wall_length. No result is returned.",
            hint="It is the part of the wall length that has the stronger sheathing.",
        )
    return max(weak, strong * own / v["wall_length"])


def _expected_factor(v):
    """Ω_E of S400 for one sheathed face."""
    unit, finish = v["unit_strength"], v["finish_unit_strength"]
    if v["sheathing"] != "wood":
        return 1.5
    if v["design_basis"] == "LSD":
        panel = _need(v["canadian_panel"], "canadian_panel", "Enter dfp_or_osb or csp.")
        return 1.33 if panel == "dfp_or_osb" else 1.45
    return min((1.1 * unit + max(finish or 0.0, 0.1 * unit)) / unit, 1.8)


def _formula(v, ctx):
    h, w, kind = v["wall_height"], v["wall_length"], v["sheathing"]
    seismic, basis = v["loading"] == "seismic_s400", v["design_basis"]
    if h / w > ASPECT[kind] * SHARE:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: h/w = {h / w:.2f} is above {ASPECT[kind]:g}, the limit for {kind}. No result is returned.",
            hint="Make the wall longer.",
        )
    if seismic and basis == "LSD" and kind != "wood":
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: S400 has no LSD factor for walls with gypsum or fiberboard only. No result is returned.",
            hint="Section E6 of S400 is for the USA and Mexico: use LRFD or ASD.",
        )
    slender = min(1.0, 2.0 * w / h)
    nominal = _sheathing(v) * w * slender
    if seismic:
        factors = (0.60, 2.50, 0.70)
    else:
        factors = (0.65, 2.00, 0.70 if kind == "wood" else 0.60)
    strength = available(nominal, basis, factors)
    lever = v["anchor_length"] or w
    out = {
        "available_strength": strength,
        "nominal_strength": nominal,
        "wall_unit_strength": nominal / w,
        "slenderness_factor": slender,
        "aspect_ratio": h / w,
    }
    if slender < 1.0:
        ctx.warn(
            "slender_wall",
            "h/w is above 2: allowed only where the sheathing table permits it for this assembly.",
        )
    if seismic and v["arrangement"] == "one_face":
        out["expected_factor"] = _expected_factor(v)
        out["expected_strength"] = out["expected_factor"] * nominal
        out["expected_uplift"] = out["expected_strength"] * h / lever
    if v["shear"] is not None:
        out["utilisation"] = v["shear"] / strength
        out["unit_shear"] = v["shear"] / w
        out["end_uplift"] = v["shear"] * h / lever
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The shear is greater than the available strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel shear wall with wood panels, gypsum board or fiberboard: strength (AISI S240, S400)",
        version="1.0.0",
        summary=(
            "Shear strength of a cold-formed steel stud wall without openings that is sheathed with panels on one or both "
            "faces, with the rules for mixed sheathing, the reduction of slender walls, and the expected strength and uplift."
        ),
        keywords=(
            "wood structural panel shear wall cold-formed steel strength",
            "OSB plywood sheathed steel stud shear wall",
            "gypsum board shear wall steel studs",
            "different sheathing on opposite faces of shear wall",
            "expected strength factor shear wall AISI S400",
            "Type I shear wall aspect ratio reduction 2w/h",
            "冷弯薄壁型钢 剪力墙 OSB 胶合板 承载力",
            "轻钢龙骨 石膏板 剪力墙 抗剪",
            "双面覆板 剪力墙 不同板材 AISI S240",
        ),
        inputs=(
            Param(
                "loading",
                "Wind and earthquakes where S400 is not required (S240), or earthquakes with S400.",
                kind="choice",
                choices=("wind_s240", "seismic_s400"),
            ),
            basis_param(),
            Param("sheathing", "Panels of the wall.", kind="choice", choices=tuple(ASPECT)),
            Param("wall_height", "Height of the wall.", unit="m", symbol="h", **_POS),
            Param("wall_length", "Length of the wall.", unit="m", symbol="w", hard_min=0.61),
            Param(
                "unit_strength",
                "Nominal shear strength per length of the sheathing on one face, from the table of the standard.",
                unit="kN/m",
                symbol="v_1",
                **_POS,
            ),
            Param(
                "arrangement",
                "One sheathed face, both faces, or one face with two kinds of sheathing or screw spacing along the wall.",
                kind="choice",
                choices=("one_face", "both_faces", "mixed_along_wall"),
                default="one_face",
                default_reason="The usual wall, and the lowest strength.",
            ),
            Param(
                "second_unit_strength",
                "Nominal shear strength per length of the other face, or of the other part of the wall.",
                unit="kN/m",
                symbol="v_2",
                required=False,
                **_POS,
            ),
            Param(
                "stronger_length",
                "Length that has the stronger sheathing, for sheathing that changes along the wall.",
                unit="m",
                symbol="w_s",
                required=False,
                **_POS,
            ),
            Param(
                "finish_unit_strength",
                "Mean shear strength per length of the wall finish, for the expected strength.",
                unit="kN/m",
                symbol="v_f",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "canadian_panel",
                "Canadian wood panel, for the probable strength: Douglas fir plywood or OSB, or softwood plywood.",
                kind="choice",
                choices=("dfp_or_osb", "csp"),
                required=False,
            ),
            Param(
                "anchor_length",
                "Distance between the hold-downs. The wall length when left out.",
                unit="m",
                symbol="L",
                required=False,
                **_POS,
            ),
            Param("shear", "Shear in the plane of the wall.", unit="kN", symbol="V", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("available_strength", "Available shear strength of the wall.", "kN", "V_a"),
            Output("nominal_strength", "Nominal shear strength of the wall.", "kN", "V_n"),
            Output("utilisation", "Shear over available strength.", "1", "V/V_a"),
            Output("expected_strength", "Expected (probable) strength for the parts to be protected.", "kN", "E_v"),
            Output("expected_uplift", "Uplift at the wall end from the expected strength.", "kN", "C_E"),
            Output("end_uplift", "Uplift at the wall end from the shear.", "kN", "C"),
            Output("unit_shear", "Shear per length of the wall.", "kN/m", "v"),
            Output("wall_unit_strength", "Nominal strength per length of the wall.", "kN/m", "v_n", intermediate=True),
            Output("expected_factor", "Expected strength factor.", "1", "Ω_E", intermediate=True),
            Output("slenderness_factor", "Factor for h/w above 2.", "1", "k_s", intermediate=True),
            Output("aspect_ratio", "Height over length.", "1", "h/w", intermediate=True),
        ),
        formulas=(
            "V_n = v_s·w·k_s, k_s = 2·w/h ≤ 1",
            "One face: v_s = v_1",
            "Both faces: v_s = max(2·v_min, v_max)",
            "Mixed along the wall: v_s = max(v_min, v_max·w_s/w)",
            "S240: V_a = 0.65·V_n (LRFD), V_n/2.00 (ASD), 0.70·V_n (LSD; 0.60 without wood)",
            "S400: V_a = 0.60·V_n (LRFD), V_n/2.50 (ASD), 0.70·V_n (LSD)",
            "E_v = Ω_E·V_n; wood: Ω_E = (1.1·v_1 + v_f)/v_1 ≤ 1.8, v_f ≥ 0.1·v_1",
            "Ω_E = 1.33 or 1.45 (Canada), 1.5 (gypsum, fiberboard)",
            "C = V·h/L, C_E = E_v·h/L",
        ),
        assumptions=(
            "The unit strengths come from the tables of the standard for the panel, screws, stud thickness and spacing used, "
            "with panel edges blocked. They are inputs, as the tables are not reproduced.",
            "Two equal faces add up, which the rule for both faces also gives.",
        ),
        limitations=(
            "Short loads only, such as wind and earthquakes. Longer loads need the reduction in section B5.2.2.3.3 of S240.",
            "Not for walls with openings that are designed as Type II, see mechanical/G-7146, or steel sheet, see "
            "mechanical/G-7133.",
            "The expected strength is given for one sheathed face only. Uplift is for one storey and without dead load.",
            "The increase of 30 % that S240 allows for one wood and gypsum assembly is not applied.",
        ),
        sources=(s240("B5.2.2.1, B5.2.2.3.6, B5.2.3, B5.2.4.2.2"), s400("E1.3.1.1, E1.3.2, E1.3.3, E6.3")),
        related=("mechanical/G-7134", "mechanical/G-7146", "mechanical/G-7133"),
        formula=_formula,
    )
)
