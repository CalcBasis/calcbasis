"""mechanical/B-52 — maximum and minimum preload from a torque specification (NASA-STD-5020)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, register

from ._common import NASA_STD_5020


def _formula(v, ctx):
    kd = v["nut_factor"] * v["nominal_diameter"]  # mm
    t_max = v["torque"] + v["torque_tolerance"] - v["running_torque_min"]  # N·m
    t_min = v["torque"] - v["torque_tolerance"] - v["running_torque_max"]
    if t_min <= 0.0:
        raise CalcError(
            "out_of_scope",
            "mechanical/B-52 does not apply to these inputs: the lowest torque (torque − torque_tolerance) is not "
            "larger than running_torque_max, so nothing is left to produce preload. No result is returned.",
            hint="If the torque is specified above running torque, leave both running torques at 0.",
        )
    gamma = v["preload_variation"]
    initial_max = (1.0 + gamma) * t_max * 1000.0 / kd
    initial_min = (1.0 - gamma / math.sqrt(v["fastener_count"])) * t_min * 1000.0 / kd
    preload_max = initial_max + v["thermal_increase"]
    preload_min = initial_min * (1.0 - v["relaxation_fraction"]) - v["creep_loss"] - v["thermal_decrease"]
    if preload_min <= 0.0:
        ctx.warn(
            "no_minimum_preload",
            "The minimum preload is zero or negative: after the scatter and the losses nothing is guaranteed to "
            "remain. The joint cannot be shown to stay clamped.",
        )
    out = {
        "max_preload": preload_max,
        "min_preload": preload_min,
        "max_initial_preload": initial_max,
        "min_initial_preload": initial_min,
        "max_effective_torque": t_max,
        "min_effective_torque": t_min,
    }
    if preload_min > 0.0:
        out["preload_ratio"] = preload_max / preload_min
    return out


register(
    Calculation(
        id="mechanical/B-52",
        name="Preload range from a torque specification (NASA-STD-5020)",
        version="1.1.0",
        summary=(
            "Maximum and minimum preload of a torque-tightened fastener the way NASA-STD-5020 builds them: the "
            "torque tolerance, the running (prevailing) torque of a locking feature, the preload variation of the "
            "tightening method, short-term relaxation, creep and thermal change. The maximum is for strength "
            "checks, the minimum for separation and slip (mechanical/B-53). The preload variation and the nut "
            "factor are inputs."
        ),
        keywords=(
            "NASA-STD-5020",
            "preload range",
            "maximum preload",
            "minimum preload",
            "preload uncertainty",
            "preload variation",
            "running torque",
            "prevailing torque",
            "locking feature",
            "effective torque",
            "preload relaxation",
            "预紧力范围",
            "防松力矩",
            "预紧力散差",
        ),  # fmt: skip
        inputs=(
            Param(
                "torque",
                "Specified installation torque (middle of the tolerance band).",
                unit="N*m",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "torque_tolerance",
                "Plus/minus tolerance on the specified torque.",
                unit="N*m",
                symbol="T_tol",
                hard_min=0.0,
            ),
            Param(
                "nut_factor",
                "Nominal nut factor K of the fastener, lubricant and surfaces, from tests (mechanical/B-51) or "
                "mechanical/B-02-long. No default.",
                unit="1",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.08,
                soft_max=0.35,
                range_reason="Nut factors of common fastener and lubricant combinations.",
            ),
            Param(
                "nominal_diameter",
                "Nominal thread diameter.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "preload_variation",
                "Preload variation Γ of the tightening method, as a fraction (0.25 means ±25 %). No default: it "
                "depends on the method and on whether it was tested. NASA-STD-5020 allows 0.25 for torque control "
                "of lubricated fasteners and 0.35 for unlubricated or as-received ones in joints that are not "
                "separation-critical; separation-critical joints need tested values.",
                unit="1",
                symbol="Γ",
                hard_min=0.0,
            ),
            Param(
                "fastener_count",
                "Number of fasteners in the joint n_f that share the load. Above 1 the minimum uses Γ/√n_f, which "
                "the standard allows only for slip and for separation of joints that are not separation-critical.",
                unit="1",
                symbol="n_f",
                default=1.0,
                default_reason="A single fastener: the full variation, as required for separation-critical joints.",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "running_torque_min",
                "Lowest running (prevailing) torque of the locking feature that may be included in the specified "
                "torque.",
                unit="N*m",
                symbol="T_r,min",
                default=0.0,
                default_reason="The torque is specified above running torque, or there is no locking feature.",
                hard_min=0.0,
            ),
            Param(
                "running_torque_max",
                "Highest running (prevailing) torque of the locking feature that may be included in the specified "
                "torque.",
                unit="N*m",
                symbol="T_r,max",
                default=0.0,
                default_reason="The torque is specified above running torque, or there is no locking feature.",
                hard_min=0.0,
            ),
            Param(
                "relaxation_fraction",
                "Short-term relaxation (embedment) as a fraction of the minimum initial preload.",
                unit="1",
                symbol="r",
                default=0.05,
                default_reason="NASA-STD-5020 value for joints in which all clamped parts are metallic.",
                hard_min=0.0,
            ),
            Param(
                "creep_loss",
                "Preload lost to creep of the clamped parts over the service life.",
                unit="N",
                symbol="P_pc",
                default=0.0,
                default_reason="No creep: all-metallic joint at moderate temperature.",
                hard_min=0.0,
            ),
            Param(
                "thermal_increase",
                "Largest preload increase from temperature (see hosted mechanical/B-13).",
                unit="N",
                symbol="P_th,max",
                default=0.0,
                default_reason="Bolt and clamped parts expand alike, or the temperature does not change.",
                hard_min=0.0,
            ),
            Param(
                "thermal_decrease",
                "Largest preload decrease from temperature, as a positive number.",
                unit="N",
                symbol="P_th,min",
                default=0.0,
                default_reason="Bolt and clamped parts expand alike, or the temperature does not change.",
                hard_min=0.0,
            ),
        ),  # fmt: skip
        checks=(
            Check(
                "fraction_below_one",
                "hard",
                "preload_variation and relaxation_fraction must be smaller than 1",
                lambda v: v["preload_variation"] < 1.0 and v["relaxation_fraction"] < 1.0,
                hint="Both are fractions: give 0.25 for 25 %, or pass a value with the unit percent.",
            ),
            Check(
                "running_torque_order",
                "hard",
                "running_torque_min must not be larger than running_torque_max",
                lambda v: v["running_torque_min"] <= v["running_torque_max"],
                hint="Give the lowest and the highest running torque of the locking feature.",
            ),
            Check(
                "tolerance_below_torque",
                "hard",
                "torque_tolerance must be smaller than torque",
                lambda v: v["torque_tolerance"] < v["torque"],
                hint="torque_tolerance is the plus/minus band around the specified torque, in the same unit.",
            ),
        ),
        outputs=(
            Output("max_preload", "Maximum preload, for strength checks.", "N", "P_p,max"),
            Output("min_preload", "Minimum preload, for separation and slip checks.", "N", "P_p,min"),
            Output("max_initial_preload", "Maximum preload right after tightening.", "N", "P_pi,max"),
            Output("min_initial_preload", "Minimum preload right after tightening.", "N", "P_pi,min"),
            Output("preload_ratio", "max_preload / min_preload.", "1"),
            Output("max_effective_torque", "Highest torque that produces preload.", "N*m", "T_max", intermediate=True),
            Output("min_effective_torque", "Lowest torque that produces preload.", "N*m", "T_min", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "T_max = T + T_tol − T_r,min,   T_min = T − T_tol − T_r,max",
            "P_pi,max = (1 + Γ) · T_max / (K · D)",
            "P_pi,min = (1 − Γ / √n_f) · T_min / (K · D)",
            "P_p,max = P_pi,max + P_th,max",
            "P_p,min = P_pi,min · (1 − r) − P_pc − P_th,min",
        ),
        assumptions=(
            "Torque control with one nominal nut factor; the scatter of friction is carried by the preload "
            "variation Γ.",
            "Running torque produces no preload, so the worst cases pair the highest torque with the lowest "
            "running torque and the reverse.",
        ),
        limitations=(
            "Γ and K are inputs: the standard's rules for deriving them from tests are not applied here.",
            "Thermal and creep changes are inputs (hosted mechanical/B-13 calculates them).",
            "Other tightening methods (stretch, turn angle) have their own Γ but no torque: use their nominal "
            "preload with mechanical/B-50 or B-20 instead.",
        ),
        sources=(NASA_STD_5020,),
        related=("mechanical/B-53", "mechanical/B-02-short", "mechanical/B-51", "mechanical/B-03"),
        formula=_formula,
    )
)
