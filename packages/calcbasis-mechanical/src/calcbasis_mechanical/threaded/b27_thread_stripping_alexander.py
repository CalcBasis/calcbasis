"""mechanical/B-27 — thread stripping with nut dilation and thread bending (Alexander's model)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

ISO_TR_16224 = Source(
    title="ISO/TR 16224, Technical aspects of nut design",
    publisher="ISO",
    year=2012,
    license_status="method_cited",
    note="Stripping loads of bolt and nut threads with the factors for nut dilation and thread bending. Method "
    "cited; text and tables not reproduced.",
)
ALEXANDER = Source(
    title="E. M. Alexander, Analysis and design of threaded assemblies, SAE Technical Paper 770420",
    publisher="SAE",
    year=1977,
    license_status="method_cited",
    note="Origin of the model and of the factors C1, C2 and C3.",
)


def _c2(rs: float) -> float:
    if rs <= 1.0:
        return 0.897
    return 5.594 - 13.682 * rs + 14.107 * rs**2 - 6.057 * rs**3 + 0.9353 * rs**4


def _c3(rs: float) -> float:
    if rs >= 1.0:
        return 0.897
    return 0.728 + 1.769 * rs - 2.896 * rs**2 + 1.296 * rs**3


def _formula(v, ctx):
    d = v["nominal_diameter"]
    area_ext, area_int = v["shear_area_external"], v["shear_area_internal"]
    rm_ext, rm_int = v["external_tensile_strength"], v["internal_tensile_strength"]
    c1 = 1.0
    if v["width_across_flats"] is not None:
        ratio = v["width_across_flats"] / d
        if ratio < 1.4:
            raise CalcError(
                "out_of_scope",
                "mechanical/B-27 does not apply to these inputs: width_across_flats is less than 1.4 times the "
                f"nominal diameter (ratio {ratio:.3g}), below the range of the nut dilation factor. No result is "
                "returned.",
                hint="Check width_across_flats and nominal_diameter. Thin-walled nuts and inserts need tests.",
            )
        if ratio < 1.9:
            c1 = -(ratio**2) + 3.8 * ratio - 2.61
    rs = rm_int * area_int / (rm_ext * area_ext)
    rs_used = min(max(rs, 0.4), 2.2)
    if rs_used != rs:
        ctx.warn(
            "strength_ratio_outside_range",
            f"The strength ratio R_s = {rs:.3g} is outside the range 0.4 to 2.2 of the thread bending factors. "
            f"They were evaluated at R_s = {rs_used:g}, which is on the low side for the strip force.",
        )
    c2, c3 = _c2(rs_used), _c3(rs_used)
    force_ext = 0.6 * rm_ext * area_ext * c1 * c2
    force_int = 0.6 * rm_int * area_int * c1 * c3
    force = min(force_ext, force_int)
    out = {
        "strip_force": force,
        "strip_force_external": force_ext,
        "strip_force_internal": force_int,
        "strength_ratio": rs,
        "nut_dilation_factor": c1,
        "external_bending_factor": c2,
        "internal_bending_factor": c3,
    }
    if v["axial_force"] is not None:
        out["safety_factor"] = force / v["axial_force"]
        if out["safety_factor"] < 1.0:
            ctx.warn(
                "threads_strip",
                f"The axial force exceeds the calculated strip force (safety factor {out['safety_factor']:.2f}): "
                "the engaged threads are predicted to strip.",
            )
    return out


_AREA = dict(unit="mm**2", hard_min=0.0, hard_min_exclusive=True)
_STRENGTH = dict(unit="MPa", hard_min=0.0, hard_min_exclusive=True, soft_max=1600.0)

register(
    Calculation(
        id="mechanical/B-27",
        name="Thread stripping with nut dilation and thread bending (Alexander model)",
        version="1.0.0",
        summary=(
            "Strip force of a bolt and nut (or tapped hole) with the corrections that the simple geometric "
            "method leaves out: widening of the nut under load (factor C1, from the width across flats) and "
            "bending of the threads (factors C2 and C3, from the ratio of nut to bolt thread strength). Shear "
            "strength is taken as 0.6 of the tensile strength. Take the two thread shear areas from "
            "mechanical/B-07. The result is usually lower than B-07 and closer to tests on steel nuts."
        ),
        keywords=(
            "thread stripping",
            "Alexander",
            "nut dilation",
            "thread bending",
            "C1 C2 C3",
            "ISO/TR 16224",
            "VDI 2230",
            "nut design",
            "strip strength",
            "螺纹脱扣",
            "螺母扩张",
            "螺纹弯曲",
        ),  # fmt: skip
        inputs=(
            Param(
                "nominal_diameter",
                "Nominal thread diameter d.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "shear_area_external",
                "Shear area of the external (bolt) thread over the engagement length, from mechanical/B-07.",
                symbol="A_Sb",
                **_AREA,
            ),
            Param(
                "shear_area_internal",
                "Shear area of the internal (nut) thread over the engagement length, from mechanical/B-07.",
                symbol="A_Sn",
                **_AREA,
            ),
            Param("external_tensile_strength", "Tensile strength of the bolt material.", symbol="R_m", **_STRENGTH),
            Param(
                "internal_tensile_strength",
                "Tensile strength of the nut or tapped material.",
                symbol="R_mn",
                **_STRENGTH,
            ),
            Param(
                "width_across_flats",
                "Width across flats s of the nut. Optional: omit it for a tapped hole in "
                "a body much wider than the thread, where there is no dilation (C1 = 1).",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_force",
                "Axial force the threads must carry.",
                unit="N",
                symbol="F",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("strip_force", "Lower of the two strip forces.", "N"),
            Output("safety_factor", "strip_force / axial_force (when the force is given).", "1"),
            Output("strip_force_external", "Force that strips the bolt thread.", "N", "F_Sb"),
            Output("strip_force_internal", "Force that strips the nut thread.", "N", "F_Sn"),
            Output("strength_ratio", "R_s: nut thread strength over bolt thread strength.", "1", "R_s"),
            Output("nut_dilation_factor", "C1.", "1", "C_1", intermediate=True),
            Output("external_bending_factor", "C2, applied to the bolt thread.", "1", "C_2", intermediate=True),
            Output("internal_bending_factor", "C3, applied to the nut thread.", "1", "C_3", intermediate=True),
        ),
        formulas=(
            "F_Sb = 0.6 · R_m · A_Sb · C1 · C2;   F_Sn = 0.6 · R_mn · A_Sn · C1 · C3",
            "C1 = −(s/d)² + 3.8 · (s/d) − 2.61   for 1.4 ≤ s/d < 1.9;   C1 = 1 for s/d ≥ 1.9",
            "R_s = (R_mn · A_Sn) / (R_m · A_Sb)",
            "C2 = 0.897 for R_s ≤ 1;   C2 = 5.594 − 13.682·R_s + 14.107·R_s² − 6.057·R_s³ + 0.9353·R_s⁴ for 1 < R_s < 2.2",
            "C3 = 0.728 + 1.769·R_s − 2.896·R_s² + 1.296·R_s³ for 0.4 < R_s < 1;   C3 = 0.897 for R_s ≥ 1",
        ),
        assumptions=(
            "Shear strength of both materials is 0.6 of the tensile strength, as the model was calibrated for steel.",
            "60° threads; the shear areas given are for the same engagement length.",
        ),
        limitations=(
            "Calibrated on steel bolts and nuts; for aluminium, cast iron or plastics treat the result as an estimate.",
            "Outside 0.4 ≤ R_s ≤ 2.2 the bending factors are held at the end of their range, with a warning.",
            "Whether the bolt breaks before the threads strip is not checked; compare with the bolt's tensile "
            "strength (mechanical/B-05, B-10).",
        ),
        sources=(ISO_TR_16224, ALEXANDER),
        related=("mechanical/B-07", "mechanical/B-01"),
        formula=_formula,
    )
)
