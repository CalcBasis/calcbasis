"""mechanical/P-319 — cavitation index of a liquid pressure letdown and the number of orifice stages it needs."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-319"

STAGING = Source(
    title="Staging a liquid pressure drop at a constant cavitation index",
    license_status="own_derivation",
    note="With σ₁ = (p_up − p_v)/Δp for a stage, the margin above vapour pressure x = p − p_v falls by the "
    "factor r = 1 − 1/σ₁ across the stage. n stages at the same index take x from x_in to x_in·rⁿ, so "
    "r = (x_out/x_in)^(1/n) and the fewest stages that keep every stage at or above an allowable index is "
    "n = ⌈ln(x_out/x_in)/ln(1 − 1/σ₁,allow)⌉. The index referred to the downstream pressure, "
    "σ₂ = (p_down − p_v)/Δp, equals σ₁ − 1.",
)
SIGMA_DEFINITIONS = Source(
    title="Cavitation index definitions in common use (Tullis, Hydraulics of Pipelines; ISA RP75.23)",
    license_status="method_cited",
    note="Tullis writes the index with the downstream pressure, σ = (p_d − p_v)/(p_u − p_d); the ISA practice "
    "for valves writes it with the upstream pressure, σ = (p_1 − p_v)/(p_1 − p_2). Both forms are offered and "
    "the choice has no default. Neither text was consulted, and no limiting values are built in: incipient, "
    "critical and choking indices depend on the plate geometry, the diameter ratio and the size, and come "
    "from tests or the supplier.",
)


def _formula(v, ctx):
    p_in, p_out, p_v = v["inlet_pressure"], v["outlet_pressure"], v["vapor_pressure"]
    if p_out >= p_in:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outlet pressure ({p_out:g} kPa) must be below the inlet pressure ({p_in:g} kPa).",
            hint="Both are absolute pressures.",
        )
    if p_out <= p_v:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the outlet pressure ({p_out:g} kPa abs) is not above the vapour pressure ({p_v:g} kPa "
            "abs). The liquid flashes; staging cannot prevent that.",
            hint="Check that the pressures are absolute, or treat the line as flashing two-phase flow.",
        )
    upstream = v["sigma_reference"] == "upstream"
    allow_up = v["allowable_sigma"] + (0.0 if upstream else 1.0)
    if allow_up <= 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: an index of {v['allowable_sigma']:g} referred to the upstream pressure allows the "
            "pressure after a stage to reach the vapour pressure.",
            hint="With sigma_reference upstream the allowable index must exceed 1.",
        )
    x_in, x_out = p_in - p_v, p_out - p_v
    offset = 0.0 if upstream else 1.0
    single_up = x_in / (p_in - p_out)
    exact = math.log(x_out / x_in) / math.log(1.0 - 1.0 / allow_up)
    required = max(1, math.ceil(exact - 1e-9))
    stages = v["stages"]
    if stages is None:
        stages = required
    elif stages != int(stages):
        raise CalcError("invalid_value", f"{CALC_ID}: stages must be a whole number.", hint="Give 1, 2, 3 ...")
    stages = int(stages)
    ratio = (x_out / x_in) ** (1.0 / stages)
    stage_up = 1.0 / (1.0 - ratio)
    if stages < required:
        ctx.warn(
            "stages_below_required",
            f"{stages} stage(s) give an index of {stage_up - offset:.3g} per stage, below the allowable "
            f"{v['allowable_sigma']:g}. At least {required} stages are needed.",
        )
    drops = [x_in * ratio**i * (1.0 - ratio) for i in range(stages)]
    if stages > 1:
        after = [p_v + x_in * ratio ** (i + 1) for i in range(stages)]
        ctx.warn(
            "stage_schedule",
            "Pressure drop per stage, first to last: "
            + ", ".join(f"{d:.4g}" for d in drops)
            + " kPa; pressure after each stage: "
            + ", ".join(f"{p:.4g}" for p in after)
            + " kPa abs. Size each plate for its drop with mechanical/P-316.",
        )
    return {
        "single_stage_sigma": single_up - offset,
        "required_stages": float(required),
        "stages_used": float(stages),
        "stage_sigma": stage_up - offset,
        "stage_pressure_ratio": ratio,
        "first_stage_drop": drops[0],
        "last_stage_drop": drops[-1],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Multistage restriction orifice and cavitation index",
        version="1.0.0",
        summary=(
            "Cavitation index of a liquid pressure letdown taken in one stage, the fewest restriction orifice "
            "stages that keep every stage at or above an allowable index, and the pressure drop of each stage "
            "when all stages work at the same index."
        ),
        keywords=(
            "multistage restriction orifice",
            "cavitation index sigma",
            "orifice cavitation check",
            "number of orifice stages",
            "multi-plate letdown",
            "多级限流孔板",
            "汽蚀指数",
            "孔板汽蚀校核",
            "多级降压",
        ),
        inputs=(
            Param(
                "inlet_pressure",
                "Absolute pressure upstream of the first stage.",
                unit="kPa",
                symbol="p_in",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_pressure",
                "Absolute pressure downstream of the last stage, after recovery.",
                unit="kPa",
                symbol="p_out",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vapor_pressure",
                "Absolute vapour pressure of the liquid at the flowing temperature (mechanical/P-122 for water).",
                unit="kPa",
                symbol="p_v",
                hard_min=0.0,
            ),
            Param(
                "sigma_reference",
                "Pressure the index is referred to: upstream, σ = (p_up − p_v)/Δp, or downstream, "
                "σ = (p_down − p_v)/Δp. Use the form in which the allowable value was published. No default.",
                kind="choice",
                choices=("upstream", "downstream"),
            ),
            Param(
                "allowable_sigma",
                "Lowest cavitation index accepted for one stage, in the chosen form: the incipient or critical "
                "value from tests or the supplier for the plate type and size, with the margin of the project. "
                "No default.",
                symbol="σ_allow",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stages",
                "Number of stages to evaluate. Leave out to use the fewest that meet the allowable index.",
                symbol="n",
                required=False,
                hard_min=1.0,
                hard_max=50.0,
            ),
        ),
        outputs=(
            Output("single_stage_sigma", "Index if the whole drop is taken in one stage.", "1", "σ_single"),
            Output("required_stages", "Fewest stages that meet the allowable index.", "1", "n_min"),
            Output("stage_sigma", "Index of every stage with the number of stages used.", "1", "σ_stage"),
            Output("first_stage_drop", "Pressure drop of the first stage, the largest.", "kPa", "Δp_1"),
            Output("last_stage_drop", "Pressure drop of the last stage, the smallest.", "kPa", "Δp_n"),
            Output("stages_used", "Number of stages evaluated.", "1", "n", intermediate=True),
            Output(
                "stage_pressure_ratio",
                "Ratio of the margin above vapour pressure after and before a stage.",
                "1",
                "r",
                intermediate=True,
            ),
        ),
        formulas=(
            "σ₁ = (p_up − p_v)/Δp (upstream form), σ₂ = (p_down − p_v)/Δp = σ₁ − 1 (downstream form)",
            "n_min = ⌈ln((p_out − p_v)/(p_in − p_v))/ln(1 − 1/σ₁,allow)⌉",
            "r = ((p_out − p_v)/(p_in − p_v))^(1/n), σ₁,stage = 1/(1 − r)",
            "Δp_i = (p_in − p_v)·r^(i−1)·(1 − r), i = 1 … n",
        ),
        assumptions=(
            "Every stage works at the same index, so the drops fall in a geometric series from the first stage "
            "to the last.",
            "The pressure recovers fully between stages: Δp of a stage is its permanent loss, and the next "
            "plate sees the recovered pressure.",
            "Constant vapour pressure; heating of the liquid through the stages is neglected.",
        ),
        limitations=(
            "The allowable index is an input. Published limits differ by plate type, diameter ratio, pipe size "
            "and pressure, and by whether incipient, critical or choking cavitation is meant.",
            "Plates set closer than the recovery length (several pipe diameters) do not recover fully and act "
            "at a lower effective index than calculated.",
            "Liquids only, with the outlet above the vapour pressure. A flashing outlet is outside the scope.",
            "Noise and vibration limits are not checked.",
        ),
        sources=(STAGING, SIGMA_DEFINITIONS),
        related=("mechanical/P-316", "mechanical/P-315", "mechanical/P-337", "mechanical/P-122"),
        formula=_formula,
    )
)
