"""mechanical/V-4012 — reinforcement of a single opening by the equal-area method, GB/T 150.3-2024 clause 8.3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-4012"

GB_8_3 = Source(
    title="GB/T 150.3-2024 Pressure vessels, Part 3: Design, clauses 8.1.2, 8.1.6 and 8.3 (equal-area method)",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2024 edition and restated here in our own words. Range of the method "
    "(8.1.2): in a cylinder up to 1500 mm inside diameter the opening is not above D_i/2 nor 520 mm, in a "
    "larger cylinder not above D_i/3 nor 1000 mm; in a formed head or sphere not above D_i/2; in a cone not "
    "above D_i/3 nor 1000 mm with D_i at the centre of the opening. Required area under internal pressure "
    "A = d_op·δ + 2·δ·δ_et·(1 − f_r), formula (8-1); under external pressure half of that, formula (8-4). "
    "d_op is the nozzle inside diameter plus twice the thickness allowance. δ is the calculation thickness of "
    "the shell at the opening: for an opening inside the central 80 % of an ellipsoidal head or in the crown "
    "of a torispherical head the standard gives reduced forms, formulas (8-2) and (8-3), which the user "
    "applies when entering δ. Limits of reinforcement: width B the larger of 2·d_op and d_op + 2·δ_n + 2·δ_nt, "
    "formula (8-6); heights the smaller of √(d_op·δ_nt) and the actual projection, formulas (8-7) and (8-8). "
    "Available area A_e = A_1 + A_2 + A_3, formulas (8-9) to (8-11), with the strength ratio f_r of nozzle to "
    "shell allowable stress (1.0 for a set-on nozzle; 8.1.6 asks for 0.8 to 1.0); any shortfall A − A_e is "
    "added inside the limits as A_4, formula (8-12). A reinforcing pad needs R_m below 540 MPa, a pad not "
    "thicker than 1.5·δ_n and a shell not thicker than 38 mm (8.3.2.1). Flat covers (8.3.4), several "
    "openings (8.4) and the analysis method for large openings (8.6) are not included. The 2011 edition "
    "(clause 6.3) was not read.",
)

SHELLS = ("cylinder", "formed_head_or_sphere", "cone")


def diameter_limit(shell: str, inside_diameter: float) -> float:
    """Largest opening the equal-area method covers (8.1.2), mm."""
    if shell == "formed_head_or_sphere":
        return inside_diameter / 2.0
    if shell == "cylinder" and inside_diameter <= 1500.0:
        return min(inside_diameter / 2.0, 520.0)
    return min(inside_diameter / 3.0, 1000.0)


def areas(d, t_req, t_eff, t_nom, tn_nom, tn_eff, tn_req, out_proj, in_proj, in_allow, fr) -> dict:
    """Formulas (8-1) and (8-6) to (8-11); every length in mm."""
    width = max(2.0 * d, d + 2.0 * t_nom + 2.0 * tn_nom)
    reach = math.sqrt(d * tn_nom)
    h1, h2 = min(reach, out_proj), min(reach, in_proj)
    return {
        "required_area": d * t_req + 2.0 * t_req * tn_eff * (1.0 - fr),
        "effective_width": width,
        "outside_height": h1,
        "inside_height": h2,
        "shell_excess_area": (width - d) * (t_eff - t_req) - 2.0 * tn_eff * (t_eff - t_req) * (1.0 - fr),
        "nozzle_excess_area": 2.0 * h1 * (tn_eff - tn_req) * fr + 2.0 * h2 * (tn_eff - in_allow) * fr,
    }


def _formula(v, ctx):
    d, shell = v["opening_diameter"], v["shell_type"]
    limit = diameter_limit(shell, v["shell_inside_diameter"])
    if d > limit * (1.0 + 1.0e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the opening of {d:g} mm is above {limit:g} mm, the "
            "range of the equal-area method for this shell (8.1.2). No result is returned.",
            hint="Larger openings need the analysis method or a stress analysis.",
        )
    t_req, t_eff = v["shell_required_thickness"], v["shell_effective_thickness"]
    tn_eff, tn_req = v["nozzle_effective_thickness"], v["nozzle_required_thickness"]
    in_proj = v["inside_projection"] or 0.0
    in_allow = v["inside_allowance"] or 0.0
    if tn_eff > v["nozzle_nominal_thickness"] or t_eff > v["shell_nominal_thickness"]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: an effective thickness is above its nominal thickness. "
            "No result is returned.",
            hint="Effective thickness is nominal less corrosion allowance and negative tolerance.",
        )
    fr = v["strength_ratio"]
    out = areas(
        d,
        t_req,
        t_eff,
        v["shell_nominal_thickness"],
        v["nozzle_nominal_thickness"],
        tn_eff,
        tn_req,
        v["outside_projection"],
        in_proj,
        in_allow,
        fr,
    )
    if v["loading"] == "external_pressure":
        out["required_area"] *= 0.5
    if t_eff < t_req * (1.0 - 1.0e-9):
        ctx.warn("shell_below_required_thickness", "The shell effective thickness is below its required thickness.")
    if tn_eff < tn_req * (1.0 - 1.0e-9):
        ctx.warn("nozzle_below_required_thickness", "The nozzle effective thickness is below its required thickness.")
    if fr < 0.8 - 1.0e-9:
        ctx.warn("strength_ratio_below_range", "f_r is below 0.8, the range clause 8.1.6 asks for.")
    weld, added = v["weld_area"] or 0.0, v["added_area"] or 0.0
    available = out["shell_excess_area"] + out["nozzle_excess_area"] + weld
    out["available_area"] = available
    out["additional_area_needed"] = max(out["required_area"] - available, 0.0)
    out["area_ratio"] = (available + added) / out["required_area"]
    if available + added < out["required_area"] * (1.0 - 1.0e-9):
        ctx.warn(
            "reinforcement_insufficient",
            f"A_e + A_4 = {available + added:.0f} mm² is below A = {out['required_area']:.0f} mm²: add "
            f"{out['required_area'] - available - added:.0f} mm² inside the limits of reinforcement.",
        )
    return out


def _mm(name: str, text: str, symbol: str, required: bool = True, zero: bool = False) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=not zero)


def _area(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm**2", symbol=symbol, required=False, hard_min=0.0)


register(
    Calculation(
        id=CALC_ID,
        name="Reinforcement of a single opening by the equal-area method (GB/T 150.3)",
        version="1.0.0",
        summary=(
            "Required and available reinforcement area of a single nozzle opening in a cylinder, cone, formed "
            "head or sphere by GB/T 150.3-2024 clause 8.3: limits of reinforcement, excess metal of shell and "
            "nozzle, weld and pad area, and the shortfall to add."
        ),
        keywords=(
            "opening reinforcement",
            "equal area method",
            "GB/T 150.3",
            "GB 150 nozzle reinforcement",
            "reinforcing pad area",
            "area replacement",
            "等面积补强",
            "开孔补强",
            "国标开孔补强",
            "补强圈",
            "补强面积",
        ),
        inputs=(
            Param("shell_type", "Shell at the opening.", kind="choice", choices=SHELLS),
            Param(
                "loading", "Pressure on the shell.", kind="choice", choices=("internal_pressure", "external_pressure")
            ),
            _mm("shell_inside_diameter", "Inside diameter D_i of the shell (cone: at the opening).", "D_i"),
            _mm("opening_diameter", "Opening diameter d_op: nozzle inside diameter plus twice the allowance.", "d_op"),
            _mm("shell_required_thickness", "Calculation thickness δ of the shell at the opening.", "δ"),
            _mm("shell_effective_thickness", "Effective thickness δ_e of the shell.", "δ_e"),
            _mm("shell_nominal_thickness", "Nominal thickness δ_n of the shell.", "δ_n"),
            _mm("nozzle_nominal_thickness", "Nominal thickness δ_nt of the nozzle.", "δ_nt"),
            _mm("nozzle_effective_thickness", "Effective thickness δ_et of the nozzle.", "δ_et"),
            _mm("nozzle_required_thickness", "Calculation thickness δ_t of the nozzle.", "δ_t", zero=True),
            _mm("outside_projection", "Actual projection of the nozzle outside the shell.", "h_1a", zero=True),
            Param(
                "strength_ratio",
                "f_r, allowable stress of the nozzle over that of the shell, not above 1 (1 for a set-on nozzle).",
                unit="1",
                symbol="f_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            _mm(
                "inside_projection",
                "Actual projection of the nozzle inside the shell (optional).",
                "h_2a",
                required=False,
            ),
            _mm("inside_allowance", "Allowance C_2 on the inside projection (optional).", "C_2", required=False),
            _area("weld_area", "Weld metal area A_3 inside the limits (optional).", "A_3"),
            _area("added_area", "Added reinforcement A_4, such as a pad, inside the limits (optional).", "A_4"),
        ),
        outputs=(
            Output("required_area", "Required reinforcement area.", "mm**2", "A"),
            Output("available_area", "Available area A_1 + A_2 + A_3.", "mm**2", "A_e"),
            Output("additional_area_needed", "Area still to add, A − A_e (0 if none).", "mm**2", "A_4,min"),
            Output("area_ratio", "(A_e + A_4)/A; at least 1.", "1", "(A_e+A_4)/A"),
            Output("shell_excess_area", "Excess metal of the shell.", "mm**2", "A_1", intermediate=True),
            Output("nozzle_excess_area", "Excess metal of the nozzle.", "mm**2", "A_2", intermediate=True),
            Output("effective_width", "Width of the limits of reinforcement.", "mm", "B", intermediate=True),
            Output("outside_height", "Effective height outside.", "mm", "h_1", intermediate=True),
            Output("inside_height", "Effective height inside.", "mm", "h_2", intermediate=True),
        ),
        formulas=(
            "A = d_op·δ + 2·δ·δ_et·(1 − f_r); half of it under external pressure",
            "B = max(2·d_op, d_op + 2·δ_n + 2·δ_nt), h_1 and h_2 = min(√(d_op·δ_nt), actual projection)",
            "A_1 = (B − d_op)·(δ_e − δ) − 2·δ_et·(δ_e − δ)·(1 − f_r)",
            "A_2 = 2·h_1·(δ_et − δ_t)·f_r + 2·h_2·(δ_et − C_2)·f_r",
            "A_e = A_1 + A_2 + A_3; A_4 ≥ A − A_e",
        ),
        assumptions=(
            "A single circular opening, far enough from others to be treated alone (8.3.1).",
            "The section through the opening that needs the largest area is the one entered.",
            "Pad metal counts in A_4 at the shell's allowable stress; scale it down if the pad is weaker.",
        ),
        limitations=(
            "The shell and nozzle calculation thicknesses are inputs from the shell rules.",
            "Flat covers, groups of openings and openings beyond the limits of 8.1.2 are not covered.",
            "Weld sizes and the strength of attachment welds are not checked.",
        ),
        sources=(GB_8_3,),
        related=("mechanical/V-4001", "mechanical/V-4006", "mechanical/V-2007", "mechanical/V-2108"),
        formula=_formula,
    )
)
