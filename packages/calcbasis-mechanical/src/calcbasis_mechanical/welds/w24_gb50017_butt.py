"""mechanical/W-24 — butt (groove) weld to GB 50017: normal stress, shear stress and their combination."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from .._gb import GB_50017


def _formula(v, ctx):
    t = v["thickness"]
    length = v["weld_length"] if v["run_off_tabs"] == "yes" else v["weld_length"] - 2.0 * t
    if length <= 0.0:
        raise CalcError(
            "out_of_scope",
            "mechanical/W-24 does not apply to these inputs: without run-off tabs the effective length is the "
            "weld length less twice the thickness, which leaves nothing. No result is returned.",
            hint="Check weld_length and thickness, or weld with run-off tabs.",
        )
    area = length * t
    axial, moment, shear = v["axial_force"], v["bending_moment"], v["shear_force"]
    sigma_axial = axial / area
    sigma_bending = 6.0 * abs(moment) * 1000.0 / (t * length * length)
    tension = sigma_axial + sigma_bending
    compression = sigma_bending - sigma_axial
    tau = 1.5 * abs(shear) / area
    out = {
        "effective_length": length,
        "max_tensile_stress": max(tension, 0.0),
        "max_compressive_stress": max(compression, 0.0),
        "max_shear_stress": tau,
        "tension_utilization": max(tension, 0.0) / v["tensile_strength"],
        "compression_utilization": max(compression, 0.0) / v["compressive_strength"],
        "shear_utilization": tau / v["shear_strength"],
    }
    # Middle of the length: the bending stress is zero, the shear stress is largest.
    reduced = math.sqrt(sigma_axial**2 + 3.0 * tau**2)
    out["reduced_stress"] = reduced
    out["reduced_stress_utilization"] = reduced / (1.1 * v["tensile_strength"])
    failed = sorted(name for name, value in out.items() if name.endswith("_utilization") and value > 1.0)
    if failed:
        ctx.warn("strength_exceeded", "Not met: " + ", ".join(failed) + ".")
    return out


_STRENGTH = dict(unit="MPa", hard_min=0.0, hard_min_exclusive=True)

register(
    Calculation(
        id="mechanical/W-24",
        name="Butt weld check (GB 50017)",
        version="1.0.0",
        summary=(
            "Full-penetration butt weld between plates of equal thickness to GB 50017-2017: normal stress from "
            "axial force and in-plane bending, shear stress from shear force, and the reduced stress where "
            "normal and shear stress act together, each against the design strength of the weld. Without "
            "run-off tabs the effective length is the weld length less twice the thickness. Design strengths "
            "are inputs."
        ),
        keywords=(
            "GB 50017",
            "butt weld",
            "groove weld",
            "full penetration",
            "reduced stress",
            "run-off tab",
            "对接焊缝",
            "全熔透",
            "引弧板",
            "折算应力",
            "钢结构设计标准",
        ),  # fmt: skip
        inputs=(
            Param(
                "thickness",
                "Thickness of the thinner plate joined (the throat of the weld).",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "weld_length",
                "Actual length of the weld.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "run_off_tabs",
                "yes: welded with run-off tabs, so the whole length counts. no: the effective length is reduced "
                "by twice the thickness. No default.",
                kind="choice",
                choices=("yes", "no"),
            ),
            Param(
                "axial_force",
                "Design axial force across the weld; tension positive, compression negative.",
                unit="N",
                symbol="N",
                default=0.0,
                default_reason="No axial force.",
            ),
            Param(
                "bending_moment",
                "Design bending moment in the plane of the plate.",
                unit="N*m",
                symbol="M",
                default=0.0,
                default_reason="No bending moment.",
            ),
            Param(
                "shear_force",
                "Design shear force along the weld.",
                unit="N",
                symbol="V",
                default=0.0,
                default_reason="No shear force.",
            ),
            Param(
                "tensile_strength",
                "Design tensile strength of the butt weld f_t^w, from the standard for the steel, thickness and "
                "weld quality grade (grade 3 welds have a lower value than the base metal).",
                symbol="f_t^w",
                **_STRENGTH,
            ),
            Param(
                "compressive_strength",
                "Design compressive strength of the butt weld f_c^w.",
                symbol="f_c^w",
                **_STRENGTH,
            ),
            Param(
                "shear_strength",
                "Design shear strength of the butt weld f_v^w.",
                symbol="f_v^w",
                **_STRENGTH,
            ),
        ),  # fmt: skip
        outputs=(
            Output("tension_utilization", "Largest tensile stress / f_t^w.", "1"),
            Output("compression_utilization", "Largest compressive stress / f_c^w.", "1"),
            Output("shear_utilization", "Largest shear stress / f_v^w.", "1"),
            Output("reduced_stress_utilization", "Reduced stress / (1.1 · f_t^w).", "1"),
            Output("max_tensile_stress", "N / (l_w · t) + 6 · M / (t · l_w²), if tensile.", "MPa", "σ_t"),
            Output("max_compressive_stress", "6 · M / (t · l_w²) − N / (l_w · t), if compressive.", "MPa", "σ_c"),
            Output("max_shear_stress", "1.5 · V / (l_w · t).", "MPa", "τ"),
            Output("reduced_stress", "√(σ² + 3 · τ²) at mid-length.", "MPa"),
            Output("effective_length", "Effective length of the weld l_w.", "mm", "l_w", intermediate=True),
        ),
        formulas=(
            "l_w = l (with run-off tabs),   l_w = l − 2 · t (without)",
            "σ = N / (l_w · t) ± 6 · M / (t · l_w²) ≤ f_t^w or f_c^w",
            "τ = 1.5 · V / (l_w · t) ≤ f_v^w",
            "√(σ_N² + 3 · τ²) ≤ 1.1 · f_t^w",
        ),
        assumptions=(
            "Full penetration, so the weld section is the rectangle l_w × t.",
            "The reduced stress is checked at mid-length, where the shear stress is largest and the bending "
            "stress is zero.",
        ),
        limitations=(
            "Design strengths are inputs; the standard's tables are not included here.",
            "Welds of quality grade 1 or 2 in tension are as strong as the base metal and need no check; the "
            "check matters for grade 3 welds and for welds without run-off tabs.",
            "I and T sections, where the reduced stress governs at the web-to-flange junction, need the "
            "stresses at that point by hand; inclined welds and partial penetration are not covered.",
        ),
        sources=(GB_50017,),
        related=("mechanical/W-05", "mechanical/W-16", "mechanical/W-13"),
        formula=_formula,
    )
)
