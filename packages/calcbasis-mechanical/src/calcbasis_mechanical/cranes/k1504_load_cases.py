"""mechanical/K-1504 — load cases of crane structures (IS 807)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import INDIAN, is807, optional_zero, positive

CALC_ID = "mechanical/K-1504"
IMPACT = {"M1": 1.06, "M2": 1.12, "M3": 1.18, "M4": 1.25, "M5": 1.32, "M6": 1.4, "M7": 1.4, "M8": 1.5}
DUTY = {"M1": 1.0, "M2": 1.0, "M3": 1.0, "M4": 1.05, "M5": 1.06, "M6": 1.1, "M7": 1.12, "M8": 1.2}
SAFETY = {"I": (1.5, 1.8), "II": (1.3, 1.5), "III": (1.15, 1.4)}


def _formula(v, ctx):
    impact, duty = IMPACT[v["group"]], DUTY[v["group"]]
    own, load = v["dead_stress"], v["load_stress"]
    shares = [0.0, 1.0, impact]
    if own * load < 0.0:
        shares.append((1.0 - impact) / 2.0)
    side = v["horizontal_stress"]
    most = max(own + x * load for x in shares) + side
    least = min(own + x * load for x in shares) - side
    extra = v["wind_stress"] + v["heat_stress"]
    test = max(impact * v["dynamic_test"], v["static_test"])
    rare = [own + v["storm_stress"], own - v["storm_stress"], own + test * load]
    rare += [own + x * load + s * v["buffer_stress"] for x in (0.0, 1.0) for s in (-1.0, 1.0)]
    cases = {
        "I": (duty * most, duty * least),
        "II": (duty * most + extra, duty * least - extra),
        "III": (max(rare), min(rare)),
    }
    out = {"impact_factor": impact, "duty_factor": duty}
    used = []
    for key, (high, low) in cases.items():
        name = key.lower()
        basic = min(v["yield_strength"] / SAFETY[key][0], v["tensile_strength"] / SAFETY[key][1])
        pull, push = max(high, 0.0), max(-low, 0.0)
        used.append(100.0 * max(pull, 1.15 * push) / basic)
        out[f"tension_{name}"], out[f"compression_{name}"] = pull, push
        out[f"use_{name}"] = used[-1]
    out["utilization"] = max(used)
    out["governing"] = 1.0 + used.index(max(used))
    if max(used) > 100.0 * (1.0 + 1e-9):
        ctx.warn("overstressed", "The stress is above the allowable stress in at least one load case.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Load cases of a crane structure (IS 807)",
        version="1.0.0",
        summary="Impact factor and duty factor of a crane group and the largest stress in a member for the three load cases of IS 807, from the stress of each single load, against the allowable stress.",
        keywords=(
            "crane load combinations IS 807",
            "impact factor duty factor crane",
            "load case I II III crane structure",
            "起重机 载荷组合",
            "冲击系数 工作系数 起重机",
            "工作无风 工作有风 特殊载荷",
        ),
        inputs=(
            Param(
                "group",
                "Group of the crane in the tables of IS 807, M1 to M8.",
                kind="choice",
                choices=("M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8"),
            ),
            Param("dead_stress", "Stress from self weight, tension positive.", unit="MPa", symbol="σ_G"),
            Param(
                "load_stress",
                "Stress from the hoisted load at rest, tension positive.",
                unit="MPa",
                symbol="σ_L",
            ),
            optional_zero(
                "horizontal_stress",
                "Stress from inertia and skewing, taken with either sign.",
                "MPa",
                "σ_H",
                "none given",
            ),
            optional_zero(
                "wind_stress", "Stress from wind in service, taken with either sign.", "MPa", "σ_W", "no wind"
            ),
            optional_zero(
                "heat_stress", "Stress from temperature, taken with either sign.", "MPa", "σ_T", "none given"
            ),
            optional_zero(
                "storm_stress",
                "Stress from storm wind out of service, taken with either sign.",
                "MPa",
                "σ_S",
                "no storm",
            ),
            optional_zero(
                "buffer_stress",
                "Stress from a buffer impact, taken with either sign.",
                "MPa",
                "σ_B",
                "none given",
            ),
            positive(
                "dynamic_test",
                "Load of the dynamic test over the rated load.",
                None,
                "ρ_1",
                default=1.1,
                default_reason="clause 3.3.2.3 of ISO 4310:1981",
            ),
            positive(
                "static_test",
                "Load of the static test over the rated load.",
                None,
                "ρ_2",
                default=1.25,
                default_reason="clause 3.3.1.3 of ISO 4310:1981",
            ),
            positive("yield_strength", "Yield strength of the steel.", "MPa", "f_y"),
            positive("tensile_strength", "Tensile strength of the steel.", "MPa", "f_u"),
        ),
        outputs=(
            Output("utilization", "Largest stress over allowable stress of all cases.", "percent", "η"),
            Output("governing", "Load case that counts: 1, 2 or 3.", "1", "i"),
            Output("impact_factor", "Impact factor on the hoisted load.", "1", "Ψ"),
            Output("duty_factor", "Duty factor.", "1", "M"),
            Output("tension_i", "Largest tension in case I, work without wind.", "MPa", "σ_t1"),
            Output("compression_i", "Largest compression in case I.", "MPa", "σ_c1"),
            Output("use_i", "Stress over allowable stress in case I.", "percent", "η_1"),
            Output("tension_ii", "Largest tension in case II, work with wind.", "MPa", "σ_t2"),
            Output("compression_ii", "Largest compression in case II.", "MPa", "σ_c2"),
            Output("use_ii", "Stress over allowable stress in case II.", "percent", "η_2"),
            Output("tension_iii", "Largest tension in case III, storm, buffer or test.", "MPa", "σ_t3"),
            Output("compression_iii", "Largest compression in case III.", "MPa", "σ_c3"),
            Output("use_iii", "Stress over allowable stress in case III.", "percent", "η_3"),
        ),
        formulas=(
            "case I: σ = M·(σ_G + x·σ_L ± σ_H), x = 0, 1 or Ψ",
            "x = (1 − Ψ)/2 also counts if σ_L and σ_G have opposite signs",
            "case II: σ = M·(σ_G + x·σ_L ± σ_H) ± σ_W ± σ_T",
            "case III: σ = σ_G ± σ_S; σ_G ± σ_B; σ_G + σ_L ± σ_B; σ_G + max(Ψ·ρ_1, ρ_2)·σ_L",
            "σ_a = min(f_y/k_y, f_u/k_u); k_y = 1.5, 1.3, 1.15 and k_u = 1.8, 1.5, 1.4 for cases I, II, III",
            "η_j = max(σ_tj, 1.15·σ_cj)/σ_a, η = max(η_1, η_2, η_3)",
        ),
        assumptions=(
            "Every stress acts at the same point of the member, and stresses add up in line.",
            "The duty factor also applies in case I, as clause 8.3.2 says, and the horizontal forces act there too.",
            "The crane can move without load, so each case is also checked with an empty hook.",
        ),
        limitations=(
            INDIAN,
            "The compression check has no buckling. Slender members and thin plates carry less.",
            "Fatigue, transport, erection and earthquake need their own checks.",
            "IS 807 does not print the test factors. The defaults come from ISO 4310:1981. Enter the ones that your contract or law sets.",
        ),
        sources=(
            is807(
                "clauses 8.3, 8.4, 9.1 and 9.2, tables 12, 13, 15 and 16",
                "Impact and duty factors, the three load cases, and allowable stresses.",
            ),
        ),
        related=("mechanical/K-2002", "mechanical/K-1001", "mechanical/K-1110", "mechanical/K-8201"),
        formula=_formula,
    )
)
