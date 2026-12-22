"""mechanical/G-8512 — overstrength factor Ω and capacity design forces of steel seismic frames, EN 1998-1 section 6."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8512"
FRAMES = ("moment_frame", "inverted_pendulum")  # 6.6.3 raises N, M and V; 6.7.4 and 6.8.3 raise only N

EN1998 = Source(
    title="EN 1998-1:2004, Eurocode 8: Design of structures for earthquake resistance — Part 1: General rules, "
    "seismic actions and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.2(3) to (5); 6.5.3 table 6.3; 6.5.5 (6.1); 6.6.3 (6.6), (6.7); 6.7.3(8); 6.7.4 (6.12); 6.8.2(7); "
    "6.8.3 (6.30); 6.9(2)",
    note="Recommended values; a National Annex may set others. Read from a public PDF copy of the 2004 text with "
    "corrigendum AC1 on 2026-12-22; amendment A1:2013 was not read.",
)


def section_class(ductility: str, q: float) -> int:
    """Highest cross-section class allowed in dissipative elements, table 6.3."""
    if ductility == "DCH":
        return 1
    return 3 if q <= 2.0 else 2


def _formula(v, ctx):
    system, ductility, q = v["system"], v["ductility_class"], v["reference_behaviour_factor"]
    if ductility == "DCM" and q > 4.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: class DCM allows a reference behaviour factor up to 4, not {q:g}. No result is returned.",
            hint="Use class DCH or a lower q; mechanical/L-7107 gives the limits.",
        )
    low, high = v["smallest_resistance_ratio"], v["largest_resistance_ratio"]
    if high is not None and high < low:
        raise CalcError(
            "invalid_input",
            f"{CALC_ID}: the largest ratio {high:g} is below the smallest ratio {low:g}.",
            hint="Take both over all dissipative zones of the seismic system.",
        )
    if low < 1.0:
        ctx.warn(
            "dissipative_zone_fails",
            "The smallest resistance ratio is below 1: that dissipative zone does not carry its seismic design force.",
        )

    omega = low * (1.5 if system == "eccentric_bracing" else 1.0)
    material = v["material_overstrength"]
    member = 1.0 if v["single_grade_with_upper_yield"] == "yes" else material
    factor = 1.1 * member * omega
    raised = factor if system in FRAMES else 1.0

    axial_g, axial_e = v["gravity_axial"], v["seismic_axial"]
    shear = v["gravity_shear"] + raised * v["seismic_shear"]
    out = {
        "seismic_multiplier": factor,
        "axial_force": axial_g + factor * axial_e,
        "smallest_axial_force": axial_g - factor * axial_e,
        "bending_moment": v["gravity_moment"] + raised * v["seismic_moment"],
        "shear_force": shear,
        "highest_section_class": section_class(ductility, q),
        "overstrength_factor": omega,
        "moment_multiplier": raised,
    }
    if v["dissipative_member_resistance"] is not None:
        out["connection_resistance"] = 1.1 * material * v["dissipative_member_resistance"]
    if v["column_shear_resistance"] is not None and system == "moment_frame":
        out["column_shear_ratio"] = shear / v["column_shear_resistance"]
        if out["column_shear_ratio"] > 0.5:
            ctx.warn("column_shear_above_half", "The column shear is above half its plastic shear resistance (6.7).")
    if high is not None:
        out["ratio_spread"] = high / low
        if system in ("concentric_bracing", "eccentric_bracing") and high > 1.25 * low * (1.0 + 1e-9):
            ctx.warn(
                "ratios_not_uniform",
                "The largest resistance ratio is more than 25 % above the smallest, so the braces or links do not "
                "yield together over the height.",
            )
    if out["smallest_axial_force"] < 0.0:
        ctx.warn("tension_under_reversal", "The axial force turns to tension when the earthquake acts the other way.")
    return out


def _force(name, text, symbol, unit="kN", **extra):
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, **extra)


_NONE = {"default": 0.0, "default_reason": "No such force given."}

register(
    Calculation(
        id=CALC_ID,
        name="Capacity design forces and overstrength Ω of steel seismic frames (EN 1998-1)",
        version="1.0.0",
        summary=(
            "Overstrength factor Ω and the raised design forces 1.1·γ_ov·Ω of the columns, beams and braces that must stay "
            "elastic in a steel moment frame, braced frame or frame with seismic links, by EN 1998-1 section 6. It also "
            "returns the connection resistance needed and the section class for ductility class DCM or DCH."
        ),
        keywords=(
            "Eurocode 8 capacity design steel",
            "EN 1998-1 overstrength factor omega",
            "1.1 gamma_ov omega",
            "DCM DCH steel section class",
            "column design force seismic steel frame",
            "concentric bracing homogeneous overstrength 25 %",
            "欧标抗震 钢结构 能力设计",
            "超强系数 Ω γov",
            "延性等级 DCM DCH 截面类别",
        ),
        inputs=(
            Param(
                "system",
                "Moment frame, concentric bracing (diagonal, X or V), eccentric bracing with seismic links, or inverted "
                "pendulum.",
                kind="choice",
                choices=("moment_frame", "concentric_bracing", "eccentric_bracing", "inverted_pendulum"),
            ),
            Param("ductility_class", "DCM medium or DCH high.", kind="choice", choices=("DCM", "DCH")),
            Param(
                "reference_behaviour_factor",
                "Reference value of the behaviour factor used in the design (mechanical/L-7107).",
                symbol="q",
                hard_min=1.5,
                hard_min_exclusive=True,
                hard_max=8.0,
            ),
            Param(
                "smallest_resistance_ratio",
                "Smallest plastic resistance over design force of all dissipative zones in the seismic situation: M_pl,Rd/M_Ed "
                "of beams, N_pl,Rd/N_Ed of diagonals, V_p/V_Ed of short links, M_p/M_Ed of other links. Without the 1.5 "
                "for links.",
                symbol="r_min",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "largest_resistance_ratio",
                "Largest of the same ratios, to check that braces or links yield together.",
                symbol="r_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "material_overstrength",
                "Overstrength of the steel in the dissipative zones: 1.25, a National Annex value, or measured yield over "
                "nominal yield.",
                symbol="γ_ov",
                default=1.25,
                default_reason="Recommended value, 6.2(3).",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "single_grade_with_upper_yield",
                "Yes when the upper yield strength of the dissipative zones is specified and is below the nominal yield "
                "strength of the other members and connections, 6.2(3)b. Members then use γ_ov = 1.0.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="No upper yield strength is specified.",
            ),
            _force(
                "gravity_axial", "Compression from the non-seismic actions of the seismic situation.", "N_G", **_NONE
            ),
            _force("seismic_axial", "Axial force from the design seismic action, as a magnitude.", "N_E", **_NONE),
            _force("gravity_moment", "Moment from the non-seismic actions, magnitude.", "M_G", "kN*m", **_NONE),
            _force("seismic_moment", "Moment from the design seismic action, magnitude.", "M_E", "kN*m", **_NONE),
            _force("gravity_shear", "Shear from the non-seismic actions, magnitude.", "V_G", **_NONE),
            _force("seismic_shear", "Shear from the design seismic action, magnitude.", "V_E", **_NONE),
            _force(
                "column_shear_resistance",
                "Plastic shear resistance of the column, for the 0.5 limit in moment frames.",
                "V_pl",
                required=False,
                hard_min_exclusive=True,
            ),
            _force(
                "dissipative_member_resistance",
                "Plastic resistance of the dissipative member that a fillet-welded or bolted connection joins.",
                "R_fy",
                required=False,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("seismic_multiplier", "Factor on the seismic axial force.", "1", "1.1γ_ovΩ"),
            Output("axial_force", "Design compression of the member that stays elastic.", "kN", "N_Ed"),
            Output(
                "smallest_axial_force", "Axial force with the earthquake reversed; negative is tension.", "kN", "N_min"
            ),
            Output("bending_moment", "Design moment to combine with the axial force.", "kN*m", "M_Ed"),
            Output("shear_force", "Design shear.", "kN", "V_Ed"),
            Output("highest_section_class", "Highest section class allowed in dissipative elements.", "1", "class"),
            Output("connection_resistance", "Least resistance of the connection.", "kN", "R_d"),
            Output("column_shear_ratio", "Column shear over plastic shear resistance; 0.5 at most.", "1", "V_Ed/V_pl"),
            Output(
                "ratio_spread", "Largest over smallest ratio; 1.25 at most for braces and links.", "1", "r_max/r_min"
            ),
            Output("overstrength_factor", "Overstrength factor of the seismic system.", "1", "Ω", intermediate=True),
            Output("moment_multiplier", "Factor on the seismic moment and shear.", "1", "k_M", intermediate=True),
        ),
        formulas=(
            "Ω = r_min, or 1.5·r_min for seismic links",
            "N_Ed = N_G + 1.1·γ_ov·Ω·N_E",
            "M_Ed = M_G + k_M·M_E, V_Ed = V_G + k_M·V_E",
            "k_M = 1.1·γ_ov·Ω for moment frames and inverted pendulums, else 1",
            "R_d ≥ 1.1·γ_ov·R_fy",
        ),
        assumptions=(
            "Seismic and non-seismic effects are added as magnitudes, which is the worst direction of the earthquake.",
            "Class DCH always asks for class 1 sections. The code table names it only for q above 4.",
            "The column shear limit is checked with the raised shear.",
        ),
        limitations=(
            "Low-dissipative design (class DCL) needs none of these forces and is not covered.",
            "The strong-column check at joints, link lengths and rotations, brace slenderness and the unbalanced force of V "
            "bracing are separate checks.",
            "Frames that combine moment frames with bracing need each part checked with its own Ω.",
        ),
        sources=(EN1998,),
        related=("mechanical/L-7107", "mechanical/G-4110", "mechanical/G-8509"),
        formula=_formula,
    )
)
