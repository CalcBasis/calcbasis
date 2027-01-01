"""mechanical/B-07 — thread stripping strength (shear of engaged threads)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._common import H_OVER_P, pitch_diameter, pitch_plausible, resolve_pitch

TAN_30 = math.tan(math.radians(30.0))

FED_STD_H28 = Source(
    title="FED-STD-H28/2B, Screw-Thread Standards for Federal Services, Section 2: Unified Inch Screw Threads "
    "(appendix on thread strength: shear areas of external and internal threads)",
    publisher="U.S. General Services Administration",
    year=1991,
    license_status="public_domain",
    note="Geometric shear-area formulas for 60° threads at the tolerance limits. Restated in our own words.",
)
ASME_B1_1 = Source(
    title="ASME B1.1, Unified Inch Screw Threads (non-mandatory appendix on thread strength design formulas)",
    publisher="ASME",
    license_status="method_cited",
    note="Gives the same shear-area formulas. Method cited; text and tables not reproduced.",
)

_BASIC_REASON = (
    "basic (nominal) thread dimension, used because the tolerance limit was not given. "
    "This overstates the shear area; pass the tolerance-limit diameter for a design check."
)


_SHORT_ENGAGEMENT = (
    "engagement_length is less than 3 pitches. With so few threads engaged, chamfers, incomplete "
    "threads and pitch errors dominate and the result is unreliable."
)


def _formula(v, ctx):
    d = v["nominal_diameter"]
    pitch = resolve_pitch(d, v["pitch"], ctx)
    le = v["engagement_length"]
    if v["pitch"] is None and le < 3.0 * pitch:
        ctx.warn("short_engagement", _SHORT_ENGAGEMENT)
    basic_d2 = pitch_diameter(d, pitch)
    basic_d1 = d - 1.25 * H_OVER_P * pitch

    basic = {
        "internal_minor_diameter_max": basic_d1,
        "external_pitch_diameter_min": basic_d2,
        "external_major_diameter_min": d,
        "internal_pitch_diameter_max": basic_d2,
    }
    dims: dict[str, float] = {}
    defaulted = []
    for name, basic_value in basic.items():
        if v[name] is None:
            dims[name] = basic_value
            defaulted.append(name)
            ctx.default_used(name, basic_value, "mm", _BASIC_REASON)
        else:
            dims[name] = v[name]
    if defaulted:
        ctx.warn(
            "basic_dimensions_used",
            "Basic thread dimensions were used for: " + ", ".join(defaulted) + ". Real threads are made to "
            "tolerance limits that reduce the overlap of the flanks, so the shear areas and strip forces here are "
            "upper bounds (typically several percent high, more for small or fine threads). "
            "Pass the tolerance-limit diameters of the actual thread classes for a design check.",
        )

    kn_max = dims["internal_minor_diameter_max"]
    es_min = dims["external_pitch_diameter_min"]
    ds_min = dims["external_major_diameter_min"]
    en_max = dims["internal_pitch_diameter_max"]

    problems = []
    if not kn_max < es_min:
        problems.append("internal_minor_diameter_max must be smaller than external_pitch_diameter_min")
    if not en_max < ds_min:
        problems.append("internal_pitch_diameter_max must be smaller than external_major_diameter_min")
    for name, value in dims.items():
        if abs(value - basic[name]) > 0.5 * pitch:
            problems.append(
                f"{name} = {value:g} mm is more than half a pitch away from the basic value {basic[name]:g} mm"
            )
    if problems:
        raise CalcError(
            "out_of_scope",
            "mechanical/B-07 does not apply to these inputs: " + "; ".join(problems) + ". No result is returned.",
            hint="The four limit diameters must describe mating threads of this nominal size and pitch whose flanks "
            "overlap. Check each value and its unit, or omit them to use basic dimensions.",
            details={"violations": problems},
        )
    wrong_side = [
        name
        for name, value in dims.items()
        if (value - basic[name]) * (1.0 if name.startswith("internal") else -1.0) < -1e-9
    ]
    if wrong_side:
        ctx.warn(
            "tolerance_limit_direction",
            "These limits lie on the unusual side of the basic dimension: " + ", ".join(wrong_side) + ". "
            "Internal-thread maxima are normally at or above basic and external-thread minima at or below basic. "
            "Confirm the values.",
        )

    area_ext = math.pi * le * kn_max * (0.5 + TAN_30 * (es_min - kn_max) / pitch)
    area_int = math.pi * le * ds_min * (0.5 + TAN_30 * (ds_min - en_max) / pitch)
    force_ext = v["external_shear_strength"] * area_ext
    force_int = v["internal_shear_strength"] * area_int
    force = min(force_ext, force_int)

    out = {
        "shear_area_external": area_ext,
        "shear_area_internal": area_int,
        "strip_force_external": force_ext,
        "strip_force_internal": force_int,
        "strip_force": force,
        "strength_ratio": force_int / force_ext,
        "pitch": pitch,
        "internal_minor_diameter_used": kn_max,
        "external_pitch_diameter_used": es_min,
        "external_major_diameter_used": ds_min,
        "internal_pitch_diameter_used": en_max,
    }
    if v["axial_force"] is not None:
        out["safety_factor"] = force / v["axial_force"]
        out["engagement_length_required"] = le * v["axial_force"] / force
        if out["safety_factor"] < 1.0:
            ctx.warn(
                "threads_strip",
                f"The axial force exceeds the calculated strip force (safety factor {out['safety_factor']:.2f}): "
                "the engaged threads are predicted to strip.",
            )
    return out


def _limit(name: str, description: str, symbol: str) -> Param:
    return Param(
        name,
        description + " Optional: defaults to the basic dimension, which overstates the strength.",
        unit="mm",
        symbol=symbol,
        required=False,
        hard_min=0.0,
        hard_min_exclusive=True,
    )


_STRENGTH = dict(unit="MPa", hard_min=0.0, hard_min_exclusive=True, soft_max=1500.0)

register(
    Calculation(
        id="mechanical/B-07",
        name="Thread stripping strength and engagement length",
        version="1.0.0",
        summary=(
            "Force at which the engaged threads of a bolt and nut (or tapped hole) strip by shear, for 60° threads "
            "(ISO metric, unified). Computes the shear area of the external and of the internal thread over the "
            "engagement length, the strip force of each from its material shear strength, which one fails first, "
            "and for a given axial force the safety factor and the engagement length needed. Use it to check a "
            "tapped hole in a weaker material or a short engagement. Simple geometric method: no nut dilation or "
            "thread bending corrections."
        ),
        keywords=(
            "thread stripping",
            "strip strength",
            "thread shear area",
            "engagement length",
            "length of engagement",
            "tapped hole",
            "nut",
            "thread pull-out",
            "螺纹脱扣",
            "旋合长度",
            "螺纹剪切",
        ),
        inputs=(
            Param(
                "nominal_diameter",
                "Nominal (basic major) thread diameter d, for example 12 mm for M12.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
                thread_pitch_input="pitch",
            ),
            Param(
                "pitch",
                "Thread pitch P (1 / threads per inch for unified threads). "
                "Optional for ISO coarse sizes: defaults to the ISO coarse pitch.",
                unit="mm",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "engagement_length",
                "Length of full thread engagement Le. Exclude chamfers, countersinks and incomplete threads.",
                unit="mm",
                symbol="Le",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "external_shear_strength",
                "Ultimate shear strength of the external-thread (bolt, screw, stud) material. No default: "
                "it depends on the material. If only the tensile strength is known, a ratio must be chosen and "
                "justified by the engineer (often about 0.6 for steels).",
                symbol="τ_s",
                **_STRENGTH,
            ),
            Param(
                "internal_shear_strength",
                "Ultimate shear strength of the internal-thread (nut or tapped part) material. No default.",
                symbol="τ_n",
                **_STRENGTH,
            ),
            Param(
                "axial_force",
                "Axial force the threads must carry (for example the maximum bolt force). Optional: "
                "if given, the safety factor and the required engagement length are returned.",
                unit="N",
                symbol="F",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _limit("internal_minor_diameter_max", "Maximum minor diameter of the internal thread.", "Kn_max"),
            _limit("external_pitch_diameter_min", "Minimum pitch diameter of the external thread.", "Es_min"),
            _limit("external_major_diameter_min", "Minimum major diameter of the external thread.", "Ds_min"),
            _limit("internal_pitch_diameter_max", "Maximum pitch diameter of the internal thread.", "En_max"),
        ),
        checks=(
            Check(
                "pitch_too_large",
                "hard",
                "pitch must not exceed 0.3 × nominal_diameter (no standard 60° thread is that coarse)",
                pitch_plausible,
                hint="Check that pitch and nominal_diameter are not swapped and that both carry the right unit.",
            ),
            Check(
                "long_engagement",
                "soft",
                "engagement_length is more than 1.5 × nominal_diameter. The first engaged threads carry most of the "
                "load, so strength does not keep growing in proportion to length; the calculated strip force is "
                "optimistic for long engagements.",
                lambda v: v["engagement_length"] <= 1.5 * v["nominal_diameter"],
            ),
            Check(
                "short_engagement",
                "soft",
                _SHORT_ENGAGEMENT,
                lambda v: v.get("pitch") is None or v["engagement_length"] >= 3.0 * v["pitch"],
            ),
        ),
        outputs=(
            Output("strip_force", "Governing strip force: the smaller of the two below.", "N", "F_strip"),
            Output("strip_force_external", "Force that strips the external (bolt) thread.", "N", "F_s"),
            Output("strip_force_internal", "Force that strips the internal (nut, tapped hole) thread.", "N", "F_n"),
            Output(
                "strength_ratio",
                "F_n / F_s. Below 1 the internal thread strips first; above 1 the external thread strips first.",
                "1",
            ),
            Output("safety_factor", "strip_force / axial_force (only when axial_force is given).", "1", "S"),
            Output(
                "engagement_length_required",
                "Engagement length at which strip_force equals axial_force, without any safety factor "
                "(only when axial_force is given). Multiply by the required safety factor.",
                "mm",
                "Le_req",
            ),
            Output("shear_area_external", "Shear area of the external thread AS_s.", "mm**2", "AS_s"),
            Output("shear_area_internal", "Shear area of the internal thread AS_n.", "mm**2", "AS_n"),
            Output("pitch", "Pitch used (given, or the ISO coarse default).", "mm", "P", intermediate=True),
            Output("internal_minor_diameter_used", "Kn_max used.", "mm", "Kn_max", intermediate=True),
            Output("external_pitch_diameter_used", "Es_min used.", "mm", "Es_min", intermediate=True),
            Output("external_major_diameter_used", "Ds_min used.", "mm", "Ds_min", intermediate=True),
            Output("internal_pitch_diameter_used", "En_max used.", "mm", "En_max", intermediate=True),
        ),
        formulas=(
            "AS_s = π · Le · Kn_max · [ 1/2 + tan 30° · (Es_min − Kn_max) / P ]",
            "AS_n = π · Le · Ds_min · [ 1/2 + tan 30° · (Ds_min − En_max) / P ]",
            "F_s = τ_s · AS_s ;  F_n = τ_n · AS_n ;  F_strip = min(F_s, F_n)",
            "S = F_strip / F ;  Le_req = Le · F / F_strip",
            "With basic dimensions: AS_s = 0.75 · π · Le · D1 and AS_n = 0.875 · π · Le · d, D1 = d − 1.082532 · P",
        ),
        assumptions=(
            "60° symmetrical thread profile (ISO metric or unified).",
            "The external thread shears on the cylinder at the internal thread's minor diameter; the internal thread "
            "shears on the cylinder at the external thread's major diameter.",
            "All engaged threads share the load equally at failure (full plastic redistribution).",
            "Shear strengths are ultimate values; the result is a failure load, not an allowable load.",
        ),
        limitations=(
            "No reduction for nut dilation, thread bending or the strength ratio of the two materials. These effects "
            "lower the real strip force, noticeably for thin-walled nuts and for mating materials of similar "
            "strength. Standard nuts of a matching property class are already proven by test; this method is for "
            "tapped holes and non-standard engagements.",
            "Static loading only; no fatigue, no temperature effects, no thread inserts.",
            "Does not check that the bolt shank breaks before the threads strip; compare strip_force with the "
            "bolt's tensile breaking load (stress area from mechanical/B-01 × tensile strength).",
        ),
        sources=(FED_STD_H28, ASME_B1_1),
        related=("mechanical/B-01", "mechanical/B-05"),
        formula=_formula,
    )
)
