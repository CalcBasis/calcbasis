"""mechanical/L-5009 — unbalanced snow on curved, sawtooth and dome roofs, ASCE 7-02 7.6.2 to 7.6.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import (
    SURFACES,
    THERMAL,
    asce7_02,
    check_flat_load,
    slope_break,
    slope_factor,
    snow_density,
    warn_edition,
)

CALC_ID = "mechanical/L-5009"

SAWTOOTH_MIN = 1.79  # degrees, 3/8 in. per ft


def _need(v, names):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input", f"{CALC_ID}: this roof needs {', '.join(missing)}.", hint=f"Give {', '.join(missing)}."
        )


def _sawtooth(v, ctx):
    _need(v, ("slope",))
    pf = v["flat_roof_load"]
    out = {"balanced_load": pf}
    if v["slope"] <= SAWTOOTH_MIN:
        ctx.warn("not_required", "Unbalanced snow is not required up to 1.79° (3/8 in. per ft).")
        return out
    crown, valley = 0.5 * pf, 2.0 * pf / v["exposure_factor"]
    if v["ridge_height"] is not None:
        _need(v, ("ground_snow_load",))
        check_flat_load(CALC_ID, pf, v["ground_snow_load"])
        cap = crown + snow_density(v["ground_snow_load"]) * v["ridge_height"]
        if cap < valley:
            valley = cap
            ctx.warn(
                "valley_limited", "The snow surface at the valley was limited to the level of the snow above the ridge."
            )
    out["crown_load"], out["valley_load"] = crown, valley
    return out


def _curved(v, ctx):
    _need(v, ("eave_slope", "eave_crown_angle", "thermal", "surface"))
    eaves, chord, pf = v["eave_slope"], v["eave_crown_angle"], v["flat_roof_load"]
    if chord > min(eaves, 70.0):
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: the line to the crown is steeper than the roof at its lower end.",
            hint="A convex roof is steepest at the eaves; from slopes above 70° measure the line from the 70° point.",
        )
    start = slope_break(v["thermal"], v["surface"], v["ventilated"] == "yes", v["r_value"])
    low, mid = slope_factor(eaves, start), slope_factor(30.0, start)
    out = {"balanced_load": pf, "balanced_eaves": pf * low}
    if chord < 10.0 or chord > 60.0:
        ctx.warn("not_required", "Unbalanced snow is not taken into account for this rise (below 10° or above 60°).")
        return out
    double = 2.0 * pf / v["exposure_factor"]
    out["crown_load"] = 0.5 * pf
    if eaves < 30.0:
        out["case_number"], out["eaves_load"] = 1.0, double * low
        return out
    out["case_number"] = 2.0 if eaves <= 70.0 else 3.0
    out["point_30_load"] = double * mid
    out["eaves_load"] = double * low
    if v["abutting"] == "yes":
        out["eaves_load"] = double * mid
        ctx.warn(
            "abutting",
            "Ground or a roof within 0.91 m of the eaves: the load stays constant from the 30° point to the eaves.",
        )
    return out


def _formula(v, ctx):
    out = _sawtooth(v, ctx) if v["roof"] == "folded_sawtooth_barrel" else _curved(v, ctx)
    if v["roof"] == "dome" and "crown_load" in out:
        ctx.warn(
            "dome_sector",
            "Dome: the loads act on the downwind 90° sector and fall linearly to zero over 22.5° on each side.",
        )
    warn_edition(ctx)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Unbalanced snow load on curved, sawtooth and dome roofs (ASCE 7-02)",
        version="1.0.0",
        summary="Unbalanced snow loads of ASCE 7-02 at the crown, the 30° point and the eaves of curved and dome roofs, and at the ridge and valley of folded plate, sawtooth and barrel vault roofs.",
        keywords=(
            "ASCE 7-02",
            "curved roof snow",
            "arch roof snow load",
            "dome snow load",
            "sawtooth roof snow",
            "barrel vault",
            "folded plate",
            "valley snow",
            "美标雪荷载",
            "曲面屋面雪",
            "锯齿形屋面雪",
            "穹顶雪荷载",
            "天沟积雪",
        ),
        inputs=(
            Param(
                "roof",
                "Roof type; folded_sawtooth_barrel is a row of folded plates, sawteeth or vaults.",
                kind="choice",
                choices=("curved", "dome", "folded_sawtooth_barrel"),
            ),
            Param(
                "flat_roof_load",
                "Flat roof snow load (mechanical/L-5002).",
                unit="kN/m^2",
                symbol="p_f",
                hard_min=0.0,
                soft_max=15.0,
            ),
            Param("exposure_factor", "Exposure factor (mechanical/L-5002).", symbol="C_e", hard_min=0.7, hard_max=1.3),
            Param(
                "eave_slope",
                "Curved and dome: slope of the roof at the eaves.",
                unit="deg",
                symbol="θ_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "eave_crown_angle",
                "Curved and dome: angle of the straight line from the eaves, or the 70° point, to the crown.",
                unit="deg",
                symbol="θ_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "thermal",
                "Curved and dome: thermal condition (Table 7-3).",
                kind="choice",
                choices=tuple(THERMAL),
                required=False,
            ),
            Param(
                "surface",
                "Curved and dome: slippery (unobstructed) or other surface.",
                kind="choice",
                choices=SURFACES,
                required=False,
            ),
            Param(
                "ventilated",
                "Warm roof ventilated from eaves to ridge below the roof surface.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="Unventilated roof, on the safe side.",
            ),
            Param(
                "r_value",
                "Thermal resistance of a warm roof; the slippery line needs at least 5.3 (unventilated) or 3.5 (ventilated).",
                unit="m^2*K/W",
                symbol="R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "abutting",
                "Ground or another roof within 3 ft (0.91 m) of the eaves.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="Free eaves.",
            ),
            Param(
                "slope",
                "Sawtooth and folded plate: roof slope.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "ridge_height",
                "Sawtooth and folded plate: height of the ridge above the valley, to limit the valley snow.",
                unit="m",
                symbol="h_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ground_snow_load",
                "Ground snow load, for the snow density with ridge_height.",
                unit="kN/m^2",
                symbol="p_g",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("crown_load", "Unbalanced load at the crown or ridge.", "kN/m^2", "p_c"),
            Output("point_30_load", "Unbalanced load where the slope is 30°, leeward side.", "kN/m^2", "p_30"),
            Output("eaves_load", "Unbalanced load at the leeward eaves.", "kN/m^2", "p_e"),
            Output("valley_load", "Unbalanced load at the valley.", "kN/m^2", "p_v"),
            Output("balanced_load", "Balanced load at the crown, a separate case.", "kN/m^2", "p_f"),
            Output("balanced_eaves", "Balanced load at the eaves.", "kN/m^2", "p_s,e"),
            Output("case_number", "Case of Figure 7-3 by the slope at the eaves.", "1", "case"),
        ),
        formulas=(
            "curved: p_c = 0.5 p_f; windward side 0",
            "case 1 (θ_e < 30°): p_e = 2 p_f C_s(θ_e)/C_e",
            "case 2 (30° to 70°) and case 3 (> 70°): p_30 = 2 p_f C_s(30°)/C_e, p_e = 2 p_f C_s(θ_e)/C_e",
            "folded plate, sawtooth, vaults: p_c = 0.5 p_f, p_v = 2 p_f/C_e ≤ p_c + γ h_r",
            "γ = 0.13 p_g + 14 ≤ 30 (lb/ft³, p_g in lb/ft²)",
        ),
        assumptions=(
            "The load varies in a straight line between the points given.",
            "From slopes of 70° the roof is free of snow, so the case 3 load ends at the 70° point.",
        ),
        limitations=(
            "No unbalanced case for curved roofs with θ_c below 10° or above 60°, or for sawteeth up to 1.79°.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "7.4.3, 7.4.4, 7.6.2, 7.6.3, 7.6.4, Eq. 7-4, Figures 7-3 and 7-6; commentary example 2",
                "Unbalanced loads for curved, folded plate, sawtooth, barrel vault and dome roofs.",
            ),
        ),
        related=(
            "mechanical/L-5005",
            "mechanical/L-5002",
            "mechanical/L-5008",
        ),
        formula=_formula,
    )
)
