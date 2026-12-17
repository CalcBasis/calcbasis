"""mechanical/V-8315 — U-tube axial stress and tube joint pull-out load, GB/T 151-2026 clauses 8.4.4.3 and 8.4.7."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8315"
UNGROOVED_ALLOWABLE = 2.0
# joint: (factor on min([σ]r, [σ]t), compare the tube stress itself instead of q)
JOINTS = {
    "expanded_ungrooved": (None, False),
    "expanded_single_groove_or_flared": (0.5, True),
    "expanded_multi_groove": (0.6, True),
    "expanded_grooved_nonferrous": (0.5, True),
    "strength_welded": (0.6, False),
    "strength_welded_pullout_tested": (0.7, False),
}

GB_844 = Source(
    title="GB/T 151-2026 Heat exchangers, clause 8.4.4.3 e) and f) (tube axial stress and pull-out load of "
    "U-tube exchangers), formulas (8-20) to (8-22), and clause 8.4.7 (allowable pull-out load), tables 8-12 "
    "and 8-13",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2026 edition and restated here in our own words. Metal area of one tube "
    "a = π·δ_t·(d − δ_t) (8-21). Tube axial stress of a U-tube exchanger "
    "σ_t = −(p_s − p_t)·π·d²/(4a) − p_t (8-20), for three cases: shell-side design pressure alone, "
    "tube-side design pressure alone, and both together; |σ_t| is within the allowable stress of the tube. "
    "Pull-out load of a welded or ungrooved expanded joint q = σ_t·a/(π·d·l) (8-22), |q| within [q]; for "
    "grooved strength-expanded joints the tube stress itself is compared with [q]. Allowable pull-out load "
    "(8.4.7): strength expansion of steel tubes, 0.5 times the smaller of the allowable stresses of "
    "tubesheet (or its cladding) and tube at design temperature with one groove or a flared tube end and "
    "0.6 times with two or more grooves; grooved non-ferrous tubes 0.5 times; ungrooved expansion 2 MPa; "
    "strength welds 0.6 times, or 0.7 times when verified by a pull-out test. The expansion table does not "
    "cover duplex steel tubes in non-duplex tubesheets. Substituting (8-21) into (8-20) shows that "
    "tube-side pressure alone stresses the tube by p_t times its bore area over its metal area; the unit "
    "tests check this. The joint length l is defined in clauses 7.6.1 and 7.6.2 (expanded length, or weld "
    "leg), which were not read in detail, so l is an input. Internal-bore welded joints, and the tube "
    "stresses of floating-head and fixed-tubesheet exchangers (other formulas of clause 8.4), are not "
    "covered. TEMA RCB-7 was not read.",
)


def tube_metal_area(diameter: float, wall: float) -> float:
    return math.pi * wall * (diameter - wall)


def tube_stress(shell_pressure: float, tube_pressure: float, diameter: float, area: float) -> float:
    """Formula (8-20), MPa; tension positive."""
    return -(shell_pressure - tube_pressure) * math.pi * diameter**2 / (4.0 * area) - tube_pressure


def allowable_pullout(joint: str, tubesheet_allowable: float, tube_allowable: float) -> float:
    factor = JOINTS[joint][0]
    if factor is None:
        return UNGROOVED_ALLOWABLE
    return factor * min(tubesheet_allowable, tube_allowable)


def _formula(v, ctx):
    d, wall = v["tube_outside_diameter"], v["tube_wall_thickness"]
    if 2.0 * wall >= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: twice the wall ({2.0 * wall:.4g} mm) is not below the outside diameter ({d:.4g} mm).",
            hint="Check the tube outside diameter and wall thickness.",
        )
    ps, pt = v["shell_pressure"], v["tube_pressure"]
    area = tube_metal_area(d, wall)
    cases = {
        "stress_shell_pressure_only": tube_stress(ps, 0.0, d, area),
        "stress_tube_pressure_only": tube_stress(0.0, pt, d, area),
        "stress_both_pressures": tube_stress(ps, pt, d, area),
    }
    governing = max(abs(s) for s in cases.values())
    limit = allowable_pullout(v["tube_joint"], v["tubesheet_allowable_stress"], v["tube_allowable_stress"])
    out = dict(cases)
    out["governing_stress"] = governing
    out["tube_metal_area"] = area
    out["allowable_pullout_load"] = limit
    if governing > v["tube_allowable_stress"] * (1.0 + 1.0e-9):
        ctx.warn("tube_stress_above_allowable", "The tube axial stress is above the allowable stress of the tube.")
    if JOINTS[v["tube_joint"]][1]:
        out["pullout_utilisation"] = governing / limit
    else:
        if v.get("joint_length") is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs joint_length for a welded or ungrooved expanded joint.",
                hint="Give the expanded length or the weld leg l of the joint.",
            )
        q = governing * area / (math.pi * d * v["joint_length"])
        out["pullout_load"] = q
        out["pullout_utilisation"] = q / limit
    if out["pullout_utilisation"] > 1.0 + 1.0e-9:
        ctx.warn("pullout_above_allowable", "The joint load is above the allowable pull-out load [q].")
    return out


def _positive(name, text, unit, symbol, required=True):
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Tube joint pull-out load of U-tube exchangers (GB/T 151)",
        version="1.0.0",
        summary=(
            "Gives the axial stress in the tubes of a U-tube exchanger for shell-side pressure, tube-side "
            "pressure and both, the pull-out load on the tube-to-tubesheet joint and the allowable pull-out "
            "load for the kind of joint, by GB/T 151-2026 clauses 8.4.4.3 and 8.4.7."
        ),
        keywords=(
            "tube pull-out",
            "tubesheet joint load",
            "strength weld",
            "U-tube exchanger",
            "expanded joint strength",
            "allowable pull-out load",
            "GB/T 151 8.4.7",
            "拉脱力",
            "许用拉脱力",
            "换热管拉脱",
            "胀接",
            "强度焊",
            "U 形管",
        ),
        inputs=(
            Param("shell_pressure", "Shell-side design pressure p_s.", unit="MPa", symbol="p_s", hard_min=0.0),
            Param("tube_pressure", "Tube-side design pressure p_t.", unit="MPa", symbol="p_t", hard_min=0.0),
            _positive("tube_outside_diameter", "Tube outside diameter d.", "mm", "d"),
            _positive("tube_wall_thickness", "Tube wall thickness δ_t.", "mm", "δ_t"),
            Param("tube_joint", "Kind of tube-to-tubesheet joint.", kind="choice", choices=tuple(JOINTS)),
            _positive(
                "joint_length",
                "Expanded length or weld leg l of the joint (welded and ungrooved expanded joints).",
                "mm",
                "l",
                required=False,
            ),
            _positive(
                "tubesheet_allowable_stress",
                "Allowable stress of the tubesheet, or of its cladding, at design temperature.",
                "MPa",
                "[σ]_r^t",
            ),
            _positive("tube_allowable_stress", "Allowable stress of the tube at design temperature.", "MPa", "[σ]_t^t"),
        ),
        outputs=(
            Output("governing_stress", "Largest absolute tube axial stress of the three cases.", "MPa", "|σ_t|"),
            Output("pullout_load", "Pull-out load on the joint.", "MPa", "q"),
            Output("allowable_pullout_load", "Allowable pull-out load.", "MPa", "[q]"),
            Output("pullout_utilisation", "Joint load over the allowable pull-out load.", "1", "q/[q]"),
            Output("stress_shell_pressure_only", "Tube stress, shell-side pressure alone.", "MPa", "σ_t,s"),
            Output("stress_tube_pressure_only", "Tube stress, tube-side pressure alone.", "MPa", "σ_t,t"),
            Output("stress_both_pressures", "Tube stress, both pressures.", "MPa", "σ_t,st"),
            Output("tube_metal_area", "Metal cross-section of one tube.", "mm**2", "a", intermediate=True),
        ),
        formulas=(
            "a = π·δ_t·(d − δ_t)",
            "σ_t = −(p_s − p_t)·π·d²/(4a) − p_t, for p_t = 0, for p_s = 0 and for both",
            "q = |σ_t|·a/(π·d·l) ≤ [q] (welded and ungrooved expanded joints); |σ_t| ≤ [q] (grooved expanded joints)",
            "[q] = 0.5, 0.6 or 0.7 times min([σ]r, [σ]t) by kind of joint; 2 MPa for ungrooved expansion",
        ),
        assumptions=(
            "U-tube exchanger: the tubes carry only the pressure load on their own ends.",
            "Tension is positive; the largest absolute value of the three cases is checked.",
        ),
        limitations=(
            "Floating-head, stuffing-box and fixed-tubesheet exchangers use other tube stress formulas and "
            "are not covered.",
            "Duplex steel tubes expanded into non-duplex tubesheets and internal-bore welded joints are not covered.",
            "Expansion length and groove details of the joint are not checked.",
        ),
        sources=(GB_844,),
        related=("mechanical/V-8111", "mechanical/V-8007", "mechanical/V-8312"),
        formula=_formula,
    )
)
