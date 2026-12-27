"""mechanical/G-8416 — equivalent time of standard fire exposure, EN 1991-1-2 annex F."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8416"

EN = Source(
    title="EN 1991-1-2:2002, Eurocode 1: Actions on structures, Part 1-2: Actions on structures exposed to fire",
    publisher="CEN",
    license_status="method_cited",
    section="Annex F (informative), equations (F.1) to (F.5), tables F.1 and F.2",
    note="t_e,d = q_f,d·k_b·w_f·k_c [min]; k_c = 1.0 for reinforced concrete and protected steel, 13.7·O for "
    "unprotected steel; k_b = 0.07 min·m²/MJ without a detailed assessment, otherwise 0.04 (b > 2500), 0.055 (720 ≤ "
    "b ≤ 2500) or 0.07 (b < 720); w_f = (6.0/H)^0.3·[0.62 + 90(0.4 − α_v)⁴/(1 + b_v·α_h)] ≥ 0.5 with α_v = A_v/A_f "
    "(0.025 to 0.25), α_h = A_h/A_f, b_v = 12.5(1 + 10α_v − α_v²) ≥ 10; for A_f < 100 m² without roof openings w_f "
    "= O^(−½)·A_f/A_t may be used; verify t_e,d < t_fi,d. Not applicable to composite steel-concrete or timber "
    "construction. Method cited; text not reproduced. Checked against the public copy (PDF pages 55 and 56) on "
    "2026-12-27.",
)

KC = {"reinforced_concrete": 1.0, "protected_steel": 1.0}


def conversion_factor(b):
    """k_b from table F.2, or 0.07 when b is not given (F.2)."""
    if b is None or b < 720.0:
        return 0.07
    if b <= 2500.0:
        return 0.055
    return 0.04


def ventilation_factor(height, alpha_v, alpha_h):
    """(w_f, b_v, w_f before the 0.5 floor) by (F.3)."""
    b_v = max(12.5 * (1.0 + 10.0 * alpha_v - alpha_v**2), 10.0)
    w = (6.0 / height) ** 0.3 * (0.62 + 90.0 * (0.4 - alpha_v) ** 4 / (1.0 + b_v * alpha_h))
    return max(w, 0.5), b_v, w


def _need(v, names, why):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {why} needs {', '.join(missing)}. No result is returned.",
            hint="See the input descriptions.",
        )


def _formula(v, ctx):
    out = {}
    if v["ventilation_method"] == "openings":
        _need(v, ("compartment_height", "vertical_opening_ratio"), "the ventilation factor (F.3)")
        w, b_v, w_raw = ventilation_factor(
            v["compartment_height"], v["vertical_opening_ratio"], v["horizontal_opening_ratio"]
        )
        out["roof_opening_factor"] = b_v
        if w_raw < 0.5:
            ctx.warn("ventilation_floor", "w_f from (F.3) is below 0.5; 0.5 is used.")
    else:
        _need(v, ("opening_factor", "area_ratio", "floor_area"), "the small-compartment ventilation factor (F.4)")
        if v["floor_area"] >= 100.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: (F.4) is for compartments with A_f < 100 m²; A_f = {v['floor_area']:g} m². No result is "
                "returned.",
                hint="Use ventilation_method = openings (F.3).",
            )
        if v["horizontal_opening_ratio"] > 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: (F.4) is for compartments without roof openings. No result is returned.",
                hint="Use ventilation_method = openings (F.3).",
            )
        w = 1.0 / (v["opening_factor"] ** 0.5 * v["area_ratio"])
    material = v["material"]
    if material == "unprotected_steel":
        _need(v, ("opening_factor",), "k_c for unprotected steel (13.7·O)")
        kc = 13.7 * v["opening_factor"]
    else:
        kc = KC[material]
    kb = conversion_factor(v["thermal_inertia"])
    te = v["fire_load_density"] * kb * w * kc
    out.update(
        {
            "equivalent_time": te,
            "conversion_factor": kb,
            "ventilation_factor": w,
            "material_factor": kc,
        }
    )
    if v["fire_resistance"] is not None:
        out["time_ratio"] = te / v["fire_resistance"]
        if te >= v["fire_resistance"]:
            ctx.warn(
                "not_verified",
                f"t_e,d = {te:.1f} min is not less than t_fi,d = {v['fire_resistance']:g} min: (F.5) is not met.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent time of standard fire exposure t_e,d (EN 1991-1-2 annex F)",
        version="1.0.1",
        summary=(
            "Equivalent time of standard fire exposure t_e,d = q_f,d·k_b·w_f·k_c of a compartment from the design "
            "fire load density, the thermal properties of the enclosure, the ventilation factor from the openings "
            "or the opening factor, and the material of the members, with the check t_e,d < t_fi,d, to EN 1991-1-2 "
            "annex F."
        ),
        keywords=(
            "equivalent time of fire exposure",
            "time equivalence fire",
            "EN 1991-1-2 annex F",
            "ventilation factor wf",
            "fire load density to standard fire minutes",
            "欧标",
            "火灾时间当量法",
            "等效耐火时间",
            "通风系数",
            "火灾荷载密度",
        ),
        inputs=(
            Param(
                "fire_load_density",
                "Design fire load density q_f,d related to the floor area A_f (EN 1991-1-2 annex E).",
                unit="MJ/m**2",
                symbol="q_f,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "material",
                "Member material for k_c (table F.1): reinforced_concrete, protected_steel or unprotected_steel.",
                kind="choice",
                choices=("reinforced_concrete", "protected_steel", "unprotected_steel"),
            ),
            Param(
                "ventilation_method",
                "openings: w_f by (F.3) from H, α_v and α_h; opening_factor: w_f = O^(−½)·A_f/A_t (F.4), A_f < 100 m².",
                kind="choice",
                choices=("openings", "opening_factor"),
            ),
            Param(
                "compartment_height",
                "Height of the fire compartment H (F.3).",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vertical_opening_ratio",
                "α_v = A_v/A_f, vertical openings in the façade over the floor area (F.3).",
                symbol="α_v",
                required=False,
                hard_min=0.025,
                hard_max=0.25,
            ),
            Param(
                "horizontal_opening_ratio",
                "α_h = A_h/A_f, horizontal openings in the roof over the floor area.",
                symbol="α_h",
                default=0.0,
                default_reason="no roof openings",
                hard_min=0.0,
            ),
            Param(
                "opening_factor",
                "Opening factor O = A_v·√h_eq/A_t (annex A); needed for (F.4) and for unprotected steel.",
                unit="m**0.5",
                symbol="O",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area_ratio",
                "A_t/A_f, total enclosure area over floor area (F.4).",
                symbol="A_t/A_f",
                required=False,
                hard_min=1.0,
            ),
            Param(
                "floor_area",
                "Floor area of the compartment A_f (F.4 needs A_f < 100 m²).",
                unit="m**2",
                symbol="A_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thermal_inertia",
                "b = √(ρcλ) of the enclosure for table F.2; leave empty for k_b = 0.07.",
                unit="J/(m**2*s**0.5*K)",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fire_resistance",
                "Design standard fire resistance of the members t_fi,d, for the check (F.5).",
                unit="min",
                symbol="t_fi,d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("equivalent_time", "Equivalent time of standard fire exposure t_e,d.", "min", "t_e,d"),
            Output("time_ratio", "t_e,d/t_fi,d; below 1 meets (F.5).", "1", "t_e,d/t_fi,d"),
            Output("conversion_factor", "Conversion factor k_b.", "min*m**2/MJ", "k_b", intermediate=True),
            Output("ventilation_factor", "Ventilation factor w_f.", "1", "w_f", intermediate=True),
            Output("material_factor", "Correction factor k_c.", "1", "k_c", intermediate=True),
            Output("roof_opening_factor", "b_v = 12.5(1 + 10α_v − α_v²) ≥ 10.", "1", "b_v", intermediate=True),
        ),
        formulas=(
            "t_e,d = q_f,d·k_b·w_f·k_c   [min],   check t_e,d < t_fi,d",
            "k_c = 1.0 (reinforced concrete, protected steel),   k_c = 13.7·O (unprotected steel)",
            "k_b = 0.07 (no assessment, or b < 720);   0.055 (720 ≤ b ≤ 2500);   0.04 (b > 2500)",
            "w_f = (6.0/H)^0.3·[0.62 + 90(0.4 − α_v)⁴/(1 + b_v·α_h)] ≥ 0.5,   0.025 ≤ α_v ≤ 0.25",
            "b_v = 12.5(1 + 10α_v − α_v²) ≥ 10",
            "A_f < 100 m², no roof openings:   w_f = O^(−½)·A_f/A_t",
        ),
        assumptions=(
            "q_f,d and w_f are both related to the floor area A_f (the first form of F.1).",
            "k_b = 0.07 when b is not given, as (F.2) allows without a detailed assessment.",
        ),
        limitations=(
            "Not applicable to composite steel and concrete or timber construction (annex F NOTE).",
            "With q_f,d not considering combustion behaviour, limited to compartments with mainly cellulosic fire "
            "loads. q_f,d itself (annex E) and t_fi,d (material fire Parts) are inputs.",
            "Layered boundaries and different materials for b must be combined beforehand (annex A (5), (6)).",
        ),
        sources=(EN,),
        formula=_formula,
    )
)
