"""mechanical/V-8308 — bolted flat channel cover thickness and deflection, GB/T 151-2026 clause 8.1.1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8308"
PARTITIONS = ("none", "with_partition")

GB_811 = Source(
    title="GB/T 151-2026 Heat exchangers, clause 8.1.1 (channel flat covers), formulas (8-1) to (8-6)",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2026 edition and restated here in our own words. The clause covers round "
    "flat covers held by studs and sealed by a gasket. Operating: δ_p = D_G·√(K·p_c/([σ]t·φ)) (8-1) with "
    "K = 0.3 + 1.78·W·L_G/(p_c·D_G³) (8-2); bolt-up: δ_p = D_G·√(K·p_c/([σ]·φ)) (8-3) with "
    "K = 1.78·W·L_G/(p_c·D_G³) (8-4); the larger governs. L_G is half the difference between the bolt "
    "circle and the gasket reaction diameter. With a pass partition the thickness is also not less than "
    "D_G·[(D_G/(E·[Y]))·(0.0435·p_c + 0.5·[σ]b·A_b·L_G/D_G³)]^(1/3) (8-5), with the suggested allowable "
    "deflection [Y] = 0.8 mm up to DN 600 and DN/800 mm, not above 2.0 mm, for larger sizes (8.1.1.3.3). "
    "Centre deflection y = (D_G/(E·δ_ep³))·[0.0435·D_G³·p_c + 0.25·[σ]b·A_b·(D_b − D_G)] (8-6), required "
    "to be within [Y] when there is a partition. Formula (8-5) is formula (8-6) solved for the thickness "
    "at y = [Y]; the unit tests check this. The bolt loads W come from the flange calculation of "
    "GB/T 150.3-2024 chapter 9 and are inputs here; with a pass partition they include the reaction of "
    "the partition gasket. TEMA RCB-9.21 was not read for this calculation.",
)


def allowable_deflection(nominal_diameter: float) -> float:
    """Suggested [Y] of 8.1.1.3.3, mm."""
    if nominal_diameter <= 600.0:
        return 0.8
    return min(nominal_diameter / 800.0, 2.0)


def deflection(dg: float, db: float, pressure: float, modulus: float, bolt_stress: float, bolt_area: float, t: float):
    """Formula (8-6), mm."""
    return (dg / (modulus * t**3)) * (0.0435 * dg**3 * pressure + 0.25 * bolt_stress * bolt_area * (db - dg))


def deflection_thickness(
    dg: float, db: float, pressure: float, modulus: float, bolt_stress: float, bolt_area: float, limit: float
):
    """Formula (8-5), mm."""
    lg = (db - dg) / 2.0
    return dg * ((dg / (modulus * limit)) * (0.0435 * pressure + 0.5 * bolt_stress * bolt_area * lg / dg**3)) ** (1 / 3)


def _stiffness_inputs(v, why: str):
    missing = [n for n in ("elastic_modulus", "bolt_allowable_stress", "bolt_area") if v.get(n) is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs {', '.join(missing)} {why}.",
            hint="Give the elastic modulus of the cover, the allowable stress of the studs at design "
            "temperature and the total stud area actually used.",
        )
    return v["elastic_modulus"], v["bolt_allowable_stress"], v["bolt_area"]


def _formula(v, ctx):
    dg, db, p = v["gasket_reaction_diameter"], v["bolt_circle_diameter"], v["design_pressure"]
    if db <= dg:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bolt circle ({db:.4g} mm) is not larger than the gasket reaction diameter ({dg:.4g} mm).",
            hint="Check the bolt circle diameter and the gasket reaction diameter.",
        )
    lg = (db - dg) / 2.0
    phi = v["joint_efficiency"]
    k_op = 0.3 + 1.78 * v["operating_bolt_load"] * lg / (p * dg**3)
    k_bolt = 1.78 * v["boltup_bolt_load"] * lg / (p * dg**3)
    t_op = dg * math.sqrt(k_op * p / (v["allowable_stress"] * phi))
    t_bolt = dg * math.sqrt(k_bolt * p / (v["allowable_stress_ambient"] * phi))
    required = max(t_op, t_bolt)
    out = {
        "operating_thickness": t_op,
        "boltup_thickness": t_bolt,
        "operating_factor": k_op,
        "boltup_factor": k_bolt,
        "moment_arm": lg,
    }
    partition = v["pass_partition"] == "with_partition"
    limit = None
    if partition:
        if v.get("nominal_diameter") is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs nominal_diameter when the channel has a pass partition.",
                hint="Give the nominal diameter DN of the exchanger; the allowable deflection depends on it.",
            )
        e, sb, ab = _stiffness_inputs(v, "when the channel has a pass partition")
        limit = allowable_deflection(v["nominal_diameter"])
        t_defl = deflection_thickness(dg, db, p, e, sb, ab, limit)
        out["deflection_thickness"] = t_defl
        out["allowable_deflection"] = limit
        required = max(required, t_defl)
    out["required_thickness"] = required
    if v.get("effective_thickness") is not None:
        e, sb, ab = _stiffness_inputs(v, "to calculate the deflection")
        y = deflection(dg, db, p, e, sb, ab, v["effective_thickness"])
        out["centre_deflection"] = y
        if v["effective_thickness"] < required * (1.0 - 1.0e-9):
            ctx.warn("thickness_below_required", "The effective thickness is below the calculated thickness.")
        if limit is not None and y > limit * (1.0 + 1.0e-9):
            ctx.warn("deflection_above_allowable", "The centre deflection is above the allowable deflection [Y].")
    return out


def _positive(name, text, unit, symbol, required=True):
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Channel flat cover thickness and deflection (GB/T 151)",
        version="1.0.0",
        summary=(
            "Sizes a bolted, gasketed round flat channel cover by GB/T 151-2026 clause 8.1.1: thickness for "
            "the operating and bolt-up cases, the extra thickness that limits deflection when the channel has "
            "a pass partition, and the centre deflection of a chosen thickness."
        ),
        keywords=(
            "channel cover",
            "flat cover",
            "cover deflection",
            "pass partition",
            "bolted cover",
            "channel flat cover thickness",
            "GB/T 151 8.1.1",
            "管箱平盖",
            "管箱平盖厚度",
            "平盖挠度",
            "许用挠度",
            "分程隔板",
        ),
        inputs=(
            _positive("gasket_reaction_diameter", "Diameter D_G of the gasket load reaction.", "mm", "D_G"),
            _positive("bolt_circle_diameter", "Bolt circle diameter D_b.", "mm", "D_b"),
            _positive("design_pressure", "Calculation pressure p_c of the cover.", "MPa", "p_c"),
            _positive(
                "operating_bolt_load",
                "Stud design load W in the operating case, from the flange calculation.",
                "N",
                "W_p",
            ),
            _positive(
                "boltup_bolt_load", "Stud design load W in the bolt-up case, from the flange calculation.", "N", "W_a"
            ),
            _positive("allowable_stress", "Allowable stress of the cover at design temperature.", "MPa", "[σ]^t"),
            _positive("allowable_stress_ambient", "Allowable stress of the cover at room temperature.", "MPa", "[σ]"),
            Param(
                "joint_efficiency",
                "Weld joint efficiency φ of the cover (1 for a cover without a butt weld).",
                unit="1",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("pass_partition", "Pass partition in the channel.", kind="choice", choices=PARTITIONS),
            _positive(
                "nominal_diameter",
                "Nominal diameter DN of the exchanger (with a partition).",
                "mm",
                "DN",
                required=False,
            ),
            _positive(
                "elastic_modulus",
                "Elastic modulus of the cover at design temperature (partition or deflection).",
                "MPa",
                "E^t",
                required=False,
            ),
            _positive(
                "bolt_allowable_stress",
                "Allowable stress of the studs at design temperature (partition or deflection).",
                "MPa",
                "[σ]_b^t",
                required=False,
            ),
            _positive(
                "bolt_area",
                "Total stud area actually used, at the thread root or the smallest shank (partition or deflection).",
                "mm**2",
                "A_b",
                required=False,
            ),
            _positive(
                "effective_thickness",
                "Effective thickness of the cover: nominal less the allowances, or less the partition groove "
                "depth when that is larger. Give it to get the centre deflection.",
                "mm",
                "δ_ep",
                required=False,
            ),
        ),
        outputs=(
            Output("required_thickness", "Calculated thickness of the cover.", "mm", "δ_p"),
            Output("operating_thickness", "Thickness for the operating case.", "mm", "δ_p,op"),
            Output("boltup_thickness", "Thickness for the bolt-up case.", "mm", "δ_p,a"),
            Output("deflection_thickness", "Thickness that keeps the deflection at [Y].", "mm", "δ_p,Y"),
            Output("allowable_deflection", "Allowable deflection [Y].", "mm", "[Y]"),
            Output("centre_deflection", "Centre deflection of the given thickness.", "mm", "y"),
            Output("operating_factor", "Factor K, operating.", "1", "K_op", intermediate=True),
            Output("boltup_factor", "Factor K, bolt-up.", "1", "K_a", intermediate=True),
            Output("moment_arm", "Moment arm L_G = (D_b − D_G)/2.", "mm", "L_G", intermediate=True),
        ),
        formulas=(
            "L_G = (D_b − D_G)/2; K_op = 0.3 + 1.78·W_p·L_G/(p_c·D_G³); K_a = 1.78·W_a·L_G/(p_c·D_G³)",
            "δ_p = max(D_G·√(K_op·p_c/([σ]t·φ)), D_G·√(K_a·p_c/([σ]·φ)))",
            "δ_p ≥ D_G·[(D_G/(E·[Y]))·(0.0435·p_c + 0.5·[σ]b·A_b·L_G/D_G³)]^(1/3) (with a partition)",
            "[Y] = 0.8 mm (DN ≤ 600); DN/800 mm, not above 2.0 mm (DN > 600)",
            "y = (D_G/(E·δ_ep³))·[0.0435·D_G³·p_c + 0.25·[σ]b·A_b·(D_b − D_G)]",
        ),
        assumptions=(
            "Round flat cover held by studs and sealed by a gasket.",
            "The bolt loads come from a flange calculation by GB/T 150.3-2024 chapter 9 and, with a pass "
            "partition, include the reaction of the partition gasket.",
        ),
        limitations=(
            "Welded flat covers are designed by GB/T 150.3 and are not covered here.",
            "Corrosion allowance and the partition groove depth are not added to the result.",
        ),
        sources=(GB_811,),
        related=("mechanical/V-2302", "mechanical/V-2301", "mechanical/V-2311"),
        formula=_formula,
    )
)
