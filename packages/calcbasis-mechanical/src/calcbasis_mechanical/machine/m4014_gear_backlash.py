"""mechanical/M-4014 — backlash of a gear pair from tooth thickness allowances and centre distance (IS 3681)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._strength import need, optional

CALC_ID = "mechanical/M-4014"
IS_3681 = Source(
    title="IS 3681:1995, General plan for spur and helical gears — Tooth thickness allowances, tolerances and backlash (second revision)",
    publisher="Bureau of Indian Standards, 1995",
    license_status="cite_only",
    section="7.5, with the example of 7.5.3",
    url="https://law.resource.org/pub/in/bis/S01/is.3681.1995.pdf",
    note="Same system of allowance series and tolerance series as DIN 3967, which was not read. The tables 7 to 11 are not reproduced; "
    "their values are inputs. The example is a verification case.",
)


def _formula(v, ctx):
    beta, alpha = math.radians(v["helix_angle"]), math.radians(v["pressure_angle"])
    low, high = v["centre_lower_deviation"], v["centre_upper_deviation"]
    if low > high:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the lower deviation of the centre distance ({low:g} µm) is above the upper one ({high:g} µm).",
            hint="Give the deviations with their signs, such as −23 and 23.",
        )
    upper = v["pinion_allowance"] + v["gear_allowance"]
    total = v["pinion_tolerance"] + v["gear_tolerance"]
    cos = math.cos(beta)
    thin, thinnest = upper / cos, (upper - total) / cos
    per = 2.0 * math.tan(alpha) / cos
    near, far = per * low, per * high
    least, most = -thin + near, -thinnest + far
    normal = math.cos(alpha) * cos
    out = {
        "min_backlash": least,
        "max_backlash": most,
        "min_normal_backlash": least * normal,
        "max_normal_backlash": most * normal,
        "backlash_range": most - least,
        "thickness_upper": thin,
        "thickness_lower": thinnest,
        "centre_effect_low": near,
        "centre_effect_high": far,
    }
    errors = ("axis_error", "pinion_tooth_error", "gear_tooth_error")
    smallest = least
    if any(v[name] is not None for name in errors):
        need(CALC_ID, v, "the acceptance backlash", *errors, "face_width", "bearing_distance")
        skew = v["axis_error"] * v["face_width"] / v["bearing_distance"]
        one, two = v["pinion_tooth_error"], v["gear_tooth_error"]
        p = -(far**2) + skew**2 + (one / 2.0) ** 2 + (two / 2.0) ** 2
        smallest = -thin - math.sqrt(near**2 + skew**2 + one**2 + two**2)
        out |= {
            "min_acceptance_backlash": smallest,
            "max_acceptance_backlash": -thinnest + math.copysign(math.sqrt(abs(p)), p),
            "skew_effect": skew,
        }
    if smallest <= 0.0:
        ctx.warn("no_backlash", "The gears can jam: the smallest backlash is not above zero. Make the teeth thinner.")
    if v["pinion_allowance"] > 0.0 or v["gear_allowance"] > 0.0:
        ctx.warn("thick_teeth", "A positive allowance makes the teeth thicker than without backlash. Check the sign.")
    return out


def _micron(name, text, symbol, **more):
    return Param(name, text, unit="um", symbol=symbol, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Gear backlash from tooth thickness and centre distance tolerances",
        version="1.0.0",
        summary="Smallest and largest backlash of a spur or helical gear pair from the tooth thickness allowances, their tolerances and the "
        "centre distance, and the backlash to expect when the gears are inspected.",
        keywords=(
            "gear backlash",
            "tooth thickness allowance",
            "tooth thickness tolerance",
            "DIN 3967",
            "centre distance tolerance gear",
            "circumferential backlash",
            "acceptance backlash",
            "齿轮侧隙",
            "齿厚偏差",
            "齿厚公差",
            "最小侧隙",
            "法向侧隙",
            "中心距偏差 侧隙",
        ),
        inputs=(
            _micron(
                "pinion_allowance", "Upper tooth thickness allowance of the pinion, negative for thinner teeth.", "A_1"
            ),
            _micron(
                "gear_allowance", "Upper tooth thickness allowance of the gear, negative for thinner teeth.", "A_2"
            ),
            _micron("pinion_tolerance", "Tooth thickness tolerance of the pinion.", "T_1", hard_min=0.0),
            _micron("gear_tolerance", "Tooth thickness tolerance of the gear.", "T_2", hard_min=0.0),
            _micron("centre_lower_deviation", "Lower deviation of the centre distance, with its sign.", "A_ai"),
            _micron("centre_upper_deviation", "Upper deviation of the centre distance, with its sign.", "A_ae"),
            Param(
                "helix_angle",
                "Helix angle.",
                unit="deg",
                symbol="β",
                default=0.0,
                default_reason="spur gears",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "pressure_angle",
                "Normal pressure angle.",
                unit="deg",
                symbol="α",
                default=20.0,
                default_reason="usual pressure angle",
                hard_min=5.0,
                hard_max=45.0,
            ),
            _micron(
                "axis_error",
                "Error of parallelism of the bore axes over the bearing distance.",
                "f_Σ",
                required=False,
                hard_min=0.0,
            ),
            optional("face_width", "Face width.", "mm", "b"),
            optional("bearing_distance", "Distance of the bearings over which the axis error counts.", "mm", "L_G"),
            _micron(
                "pinion_tooth_error",
                "Change of backlash from tooth errors of the pinion.",
                "j_F1",
                required=False,
                hard_min=0.0,
            ),
            _micron(
                "gear_tooth_error",
                "Change of backlash from tooth errors of the gear.",
                "j_F2",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("min_backlash", "Smallest backlash along the pitch circle.", "um", "j_min"),
            Output("max_backlash", "Largest backlash along the pitch circle.", "um", "j_max"),
            Output(
                "min_normal_backlash",
                "Smallest backlash at right angles to the flanks, as a feeler gauge finds it.",
                "um",
                "j_n,min",
            ),
            Output("max_normal_backlash", "Largest backlash at right angles to the flanks.", "um", "j_n,max"),
            Output("min_acceptance_backlash", "Smallest backlash to expect at inspection.", "um", "j_a,min"),
            Output("max_acceptance_backlash", "Largest backlash to expect at inspection.", "um", "j_a,max"),
            Output("backlash_range", "Largest minus smallest backlash.", "um", "Δj"),
            Output(
                "thickness_upper",
                "Sum of the upper allowances in the transverse section.",
                "um",
                "S_e",
                intermediate=True,
            ),
            Output(
                "thickness_lower",
                "Sum of the lower allowances in the transverse section.",
                "um",
                "S_i",
                intermediate=True,
            ),
            Output(
                "centre_effect_low", "Change from the lower centre distance deviation.", "um", "j_ai", intermediate=True
            ),
            Output(
                "centre_effect_high",
                "Change from the upper centre distance deviation.",
                "um",
                "j_ae",
                intermediate=True,
            ),
            Output("skew_effect", "Change from the skew of the axes.", "um", "j_Σ", intermediate=True),
        ),
        formulas=(
            "S_e = (A_1 + A_2)/cos β, S_i = (A_1 − T_1 + A_2 − T_2)/cos β",
            "j_ai = 2·A_ai·tan α/cos β, j_ae = 2·A_ae·tan α/cos β",
            "j_min = −S_e + j_ai, j_max = −S_i + j_ae, Δj = j_max − j_min",
            "j_n = j·cos α·cos β",
            "j_Σ = f_Σ·b/L_G, j_a,min = −S_e − √(j_ai² + j_Σ² + j_F1² + j_F2²)",
            "j_a,max = −S_i ± √|P|, P = −j_ae² + j_Σ² + (j_F1/2)² + (j_F2/2)²",
            "the sign before the root is that of P",
        ),
        assumptions=(
            "External gear pair at 20 °C, at rest and without load.",
            "The pitch cylinders are used for the working cylinders.",
        ),
        limitations=(
            "Heat, swelling, bending and bearing clearance change the backlash in service and are not covered.",
            "Take allowances and tolerances from the tables of the standard you use.",
            "Internal gear pairs react to the centre distance in the opposite way and are not covered.",
        ),
        sources=(IS_3681,),
        related=("mechanical/M-4005", "mechanical/M-4103", "mechanical/M-4101"),
        formula=_formula,
    )
)
