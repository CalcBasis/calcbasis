"""mechanical/B-03 — preload scatter of a torque-controlled joint."""

from __future__ import annotations

from calcbasis import Calculation, Check, Output, Param, register

from ._common import ISO_68_1, VDI_2230, pitch_diameter, pitch_plausible, resolve_pitch, torque_lever_arms
from .b02_torque_preload import _FRICTION_RANGE, ISO_16047, MOTOSH


def _formula(v, ctx):
    d = v["nominal_diameter"]
    pitch = resolve_pitch(d, v["pitch"], ctx)
    d2 = pitch_diameter(d, pitch)
    d_km = (v["bearing_outer_diameter"] + v["hole_diameter"]) / 2.0
    torque = v["torque"]
    tol = v["torque_tolerance"]

    def arm(mu_thread: float, mu_bearing: float) -> float:
        return sum(torque_lever_arms(d2, pitch, mu_thread, mu_bearing, d_km))

    arm_low_friction = arm(v["thread_friction_min"], v["bearing_friction_min"])
    arm_high_friction = arm(v["thread_friction_max"], v["bearing_friction_max"])
    arm_mean = arm(
        (v["thread_friction_min"] + v["thread_friction_max"]) / 2.0,
        (v["bearing_friction_min"] + v["bearing_friction_max"]) / 2.0,
    )

    preload_max = torque * (1.0 + tol) * 1000.0 / arm_low_friction
    preload_min = torque * (1.0 - tol) * 1000.0 / arm_high_friction
    preload_nominal = torque * 1000.0 / arm_mean
    factor = preload_max / preload_min
    if factor > 2.5:
        ctx.warn(
            "large_preload_scatter",
            f"The highest preload is {factor:.2f} times the lowest. With this much scatter, torque control "
            "is a poor way to reach a target preload; consider controlling friction (defined lubrication) "
            "or a different tightening method.",
        )
    return {
        "preload_min": preload_min,
        "preload_max": preload_max,
        "preload_nominal": preload_nominal,
        "tightening_factor": factor,
        "scatter": (preload_max - preload_min) / (preload_max + preload_min),
        "nut_factor_min": arm_low_friction / d,
        "nut_factor_max": arm_high_friction / d,
        "pitch": pitch,
        "pitch_diameter": d2,
        "bearing_mean_diameter": d_km,
    }


def _friction(name: str, where: str, bound: str, symbol: str) -> Param:
    return Param(
        name,
        f"{bound} coefficient of friction {where} expected over the production lot. No default: it depends on "
        "coating and lubrication; take the range from tests or supplier data.",
        symbol=symbol,
        **_FRICTION_RANGE,
    )


register(
    Calculation(
        id="mechanical/B-03",
        name="Preload scatter of a torque-controlled joint",
        version="1.0.0",
        summary=(
            "Lowest and highest bolt preload that a given tightening torque can produce, from the expected range "
            "of thread and under-head friction and the accuracy of the tightening tool. Returns the preload range, "
            "the tightening factor αA = F_max / F_min and the ± scatter. Use the minimum for clamp-force and slip "
            "checks and the maximum for bolt-stress checks (mechanical/B-05). ISO metric threads."
        ),
        keywords=(
            "preload scatter",
            "tightening factor",
            "alpha A",
            "friction range",
            "torque tolerance",
            "torque control",
            "clamp force",
            "minimum preload",
            "maximum preload",
            "预紧力散差",
            "拧紧系数",
            "预紧力",
        ),
        inputs=(
            Param(
                "nominal_diameter",
                "Nominal (major) thread diameter d, for example 12 mm for M12.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
                thread_pitch_input="pitch",
            ),
            Param(
                "pitch",
                "Thread pitch P. Optional: defaults to the ISO coarse pitch for standard sizes.",
                unit="mm",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _friction("thread_friction_min", "in the thread", "Lowest", "μ_th,min"),
            _friction("thread_friction_max", "in the thread", "Highest", "μ_th,max"),
            _friction("bearing_friction_min", "under the turned head or nut", "Lowest", "μ_b,min"),
            _friction("bearing_friction_max", "under the turned head or nut", "Highest", "μ_b,max"),
            Param(
                "bearing_outer_diameter",
                "Outer diameter of the bearing surface under the turned head or nut d_w.",
                unit="mm",
                symbol="d_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hole_diameter",
                "Inner diameter of the bearing surface: the clearance-hole diameter d_h (or washer bore).",
                unit="mm",
                symbol="d_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "torque",
                "Nominal tightening torque T set on the tool.",
                unit="N*m",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "torque_tolerance",
                "Accuracy of the applied torque as a ± fraction of the nominal torque, for example 0.05 for ±5 %. "
                "No default: it depends on the tool and its calibration. Give 0 only to study friction alone.",
                symbol="Δ",
                hard_min=0.0,
                hard_max=0.5,
                soft_max=0.3,
                range_reason="Tightening tools are usually within about ±3 % to ±25 % of the set torque.",
            ),
        ),
        checks=(
            Check(
                "thread_friction_range",
                "hard",
                "thread_friction_min must not be larger than thread_friction_max",
                lambda v: v["thread_friction_min"] <= v["thread_friction_max"],
                hint="Swap the two values, or give the same value twice if thread friction is known exactly.",
            ),
            Check(
                "bearing_friction_range",
                "hard",
                "bearing_friction_min must not be larger than bearing_friction_max",
                lambda v: v["bearing_friction_min"] <= v["bearing_friction_max"],
                hint="Swap the two values, or give the same value twice if bearing friction is known exactly.",
            ),
            Check(
                "pitch_too_large",
                "hard",
                "pitch must not exceed 0.3 × nominal_diameter (no ISO metric thread is that coarse)",
                pitch_plausible,
                hint="Check that pitch and nominal_diameter are not swapped and that both carry the right unit.",
            ),
            Check(
                "bearing_annulus",
                "hard",
                "bearing_outer_diameter must be larger than hole_diameter (the bearing surface is an annulus)",
                lambda v: v["bearing_outer_diameter"] > v["hole_diameter"],
                hint="d_w is the outside of the contact ring under the head or nut, d_h the hole it sits over.",
            ),
            Check(
                "hole_smaller_than_bolt",
                "hard",
                "hole_diameter must not be smaller than nominal_diameter (the bolt has to pass through)",
                lambda v: v["hole_diameter"] >= v["nominal_diameter"],
                hint="Use the clearance-hole diameter, for example 13.5 mm for M12 medium fit.",
            ),
        ),
        outputs=(
            Output("preload_min", "Lowest preload: highest friction and lowest torque.", "N", "F_min"),
            Output("preload_max", "Highest preload: lowest friction and highest torque.", "N", "F_max"),
            Output("preload_nominal", "Preload at nominal torque and mean friction.", "N", "F_nom"),
            Output("tightening_factor", "Tightening factor αA = F_max / F_min.", "1", "αA"),
            Output(
                "scatter",
                "Preload scatter as a ± fraction about the middle of the range: (F_max − F_min) / (F_max + F_min).",
                "1",
            ),
            Output("nut_factor_min", "Equivalent nut factor K at lowest friction.", "1", "K_min", intermediate=True),
            Output("nut_factor_max", "Equivalent nut factor K at highest friction.", "1", "K_max", intermediate=True),
            Output("pitch", "Pitch used (given, or the ISO coarse default).", "mm", "P", intermediate=True),
            Output("pitch_diameter", "Basic pitch diameter d2.", "mm", "d2", intermediate=True),
            Output(
                "bearing_mean_diameter", "Mean bearing diameter D_km = (d_w + d_h)/2.", "mm", "D_km", intermediate=True
            ),
        ),
        formulas=(
            "arm(μ_th, μ_b) = P / (2π) + μ_th · d2 / (2 · cos 30°) + μ_b · D_km / 2",
            "F_max = T · (1 + Δ) / arm(μ_th,min, μ_b,min)",
            "F_min = T · (1 − Δ) / arm(μ_th,max, μ_b,max)",
            "F_nom = T / arm(mean μ_th, mean μ_b)",
            "αA = F_max / F_min",
            "scatter = (F_max − F_min) / (F_max + F_min)",
        ),
        assumptions=(
            "Worst-case combination: lowest thread friction, lowest bearing friction and highest torque occur "
            "together, and the reverse. This is an envelope, not a statistical tolerance.",
            "ISO metric thread, 60° flank angle; same torque equation as mechanical/B-02-long.",
            "Friction coefficients are constant during tightening.",
        ),
        limitations=(
            "Only friction and tool accuracy are covered. Preload loss after tightening (embedding, relaxation, "
            "thermal effects) is not included and lowers the minimum further.",
            "No prevailing torque (locking elements) is included.",
            "Elastic torque-controlled tightening only; not for yield- or angle-controlled tightening.",
        ),
        sources=(MOTOSH, ISO_16047, VDI_2230, ISO_68_1),
        related=("mechanical/B-02-long", "mechanical/B-05"),
        formula=_formula,
    )
)
