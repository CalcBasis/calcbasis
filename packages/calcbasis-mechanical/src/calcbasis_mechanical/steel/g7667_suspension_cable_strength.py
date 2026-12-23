"""mechanical/G-7667 — strength of a corroded parallel wire cable by the simplified and the brittle wire model, after FHWA-IF-11-045, chapter 4."""

from __future__ import annotations

from math import ceil, exp, lgamma, log, pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7667"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _shape(variation):
    """Weibull shape for a coefficient of variation, by bisection."""
    low, high = 0.5, 1e5
    target = log(1.0 + variation**2)
    for _ in range(200):
        middle = sqrt(low * high)
        if lgamma(1.0 + 2.0 / middle) - 2.0 * lgamma(1.0 + 1.0 / middle) > target:
            low = middle
        else:
            high = middle
    return sqrt(low * high)


def _reduction(variation):
    """Largest s·(1 − F(s)) over the mean, for one Weibull distribution."""
    if variation < 1e-4:
        return 1.0
    shape = _shape(variation)
    return exp(-(1.0 + log(shape)) / shape - lgamma(1.0 + 1.0 / shape))


def _brittle(groups):
    """Largest mean stress of the cable; groups holds share, mean and deviation."""
    curves = []
    for share, mean, deviation in groups:
        if deviation < 1e-4 * mean:
            curves.append((share, mean, None))
        else:
            shape = _shape(deviation / mean)
            curves.append((share, mean / exp(lgamma(1.0 + 1.0 / shape)), shape))

    def stress(s):
        total = 0.0
        for share, scale, shape in curves:
            if shape is None:
                total += share * (s <= scale)
            else:
                total += share * exp(-exp(min(700.0, shape * log(s / scale))))
        return s * total

    top = 1.2 * max(mean for _, mean, _ in groups)
    marks = [top * k / 4000.0 for k in range(1, 4001)] + [scale for _, scale, shape in curves if shape is None]
    best = max(marks, key=stress)
    step = top / 4000.0
    low, high = max(best - step, 1e-9), best + step
    for _ in range(80):
        a, b = low + (high - low) / 3.0, high - (high - low) / 3.0
        if stress(a) < stress(b):
            low = a
        else:
            high = b
    return max(stress(best), stress(0.5 * (low + high)))


def _formula(v, ctx):
    healthy, third, fourth = v["stage_12_wires"], v["stage_3_wires"], v["stage_4_wires"]
    total = healthy + third + fourth
    broken = max(0.0, v["broken_wires"] - v["repaired_wires"])
    if broken > fourth:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: more wires are broken than the cable has in stage 4. No result is returned.",
            hint="The printed steps take the broken wires from stage 4. Use the full report for such a cable.",
        )
    fourth -= broken
    cracked_3 = float(ceil(v["cracked_share_3"] * third - 1e-9))
    cracked_4 = float(ceil(v["cracked_share_4"] * fourth - 1e-9))
    cracked = cracked_3 + cracked_4
    groups = [(healthy, "2"), (third - cracked_3, "3"), (fourth - cracked_4, "4")]
    sound = sum(count for count, _ in groups)
    if sound <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: no sound wire is left. No result is returned.",
            hint="Check the number of wires in each stage and the cracked shares.",
        )
    mean = square = 0.0
    parts = []
    for count, name in groups:
        if count <= 0.0:
            continue
        middle, spread = v[f"mean_{name}"], v[f"deviation_{name}"]
        if middle is None or spread is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: group {name} has wires but no strength. No result is returned.",
                hint=f"Enter mean_{name} and deviation_{name} from the tests of the sample wires.",
            )
        parts.append((count, middle, spread))
        mean += count / sound * middle
        square += count / sound * (spread**2 + middle**2)
    deviation = sqrt(max(0.0, square - mean**2))
    variation = deviation / mean
    factor = _reduction(variation)
    area = v["wire_area"] if v["wire_area"] is not None else pi * v["wire_diameter"] ** 2 / 4.0
    strength = sound * area * mean * factor / 1000.0
    out = {
        "cable_strength": strength,
        "sound_wires": sound,
        "cracked_wires": cracked,
        "net_broken_wires": broken,
        "mean_strength": mean,
        "deviation": deviation,
        "reduction_factor": factor,
    }
    if cracked > 0.0 and v["mean_5"] is not None:
        everything = parts + [(cracked, v["mean_5"], v["deviation_5"])]
        out["brittle_wire_strength"] = (
            _brittle([(count, middle, spread) for count, middle, spread in everything]) * area / 1000.0
        )
    tension = v["cable_tension"]
    if tension is not None:
        out["safety_factor"] = strength / tension
        if tension > strength:
            ctx.warn("overloaded", "The cable tension is above the estimated strength.")
    if cracked > 0.1 * total:
        ctx.warn(
            "many_cracked_wires",
            "More than 10 % of the wires are cracked: use the brittle wire model, which counts them.",
        )
    if variation > 0.4:
        ctx.warn("wide_scatter", "The scatter lies outside the printed curve of the reduction factor.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strength of a corroded suspension bridge main cable",
        version="1.0.0",
        summary="Estimated strength and safety factor of a parallel wire cable from the wires in each corrosion stage, the broken and cracked wires and the tested strength of each group.",
        keywords=(
            "suspension bridge main cable strength evaluation",
            "NCHRP 534 simplified strength model",
            "brittle wire model cable strength",
            "cracked wires broken wires cable safety factor",
            "悬索桥 主缆 剩余强度",
            "主缆 安全系数 腐蚀 断丝",
            "平行钢丝 主缆 承载力 评估",
        ),
        inputs=(
            Param("stage_12_wires", "Wires in stages 1 and 2.", unit="1", symbol="N_2", hard_min=0.0),
            Param("stage_3_wires", "Wires in stage 3.", unit="1", symbol="N_3s", hard_min=0.0),
            Param("stage_4_wires", "Wires in stage 4, with the broken ones.", unit="1", symbol="N_4s", hard_min=0.0),
            Param(
                "broken_wires",
                "Broken wires in the panel.",
                unit="1",
                symbol="N_b",
                hard_min=0.0,
                default=0.0,
                default_reason="No broken wire.",
            ),
            Param(
                "repaired_wires",
                "Broken wires that were spliced.",
                unit="1",
                symbol="N_r",
                hard_min=0.0,
                default=0.0,
                default_reason="No repair.",
            ),
            Param(
                "cracked_share_3",
                "Share of the stage 3 wires that are cracked. The primer takes one third of the share in the samples when cracks are near the surface.",
                unit="1",
                symbol="p_c3",
                hard_min=0.0,
                default=0.0,
                default_reason="No cracked sample.",
                hard_max=1.0,
            ),
            Param(
                "cracked_share_4",
                "Share of the stage 4 wires that are cracked, as in the samples.",
                unit="1",
                symbol="p_c4",
                hard_min=0.0,
                default=0.0,
                default_reason="No cracked sample.",
                hard_max=1.0,
            ),
            Param(
                "mean_2",
                "Mean of the lowest strengths, stages 1 and 2.",
                unit="MPa",
                symbol="μ_2",
                required=False,
                **_POS,
            ),
            Param(
                "deviation_2",
                "Standard deviation of these strengths, stages 1 and 2.",
                unit="MPa",
                symbol="σ_2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "mean_3",
                "Mean of the lowest strengths, stage 3 without cracks.",
                unit="MPa",
                symbol="μ_3",
                required=False,
                **_POS,
            ),
            Param(
                "deviation_3",
                "Standard deviation of these strengths, stage 3 without cracks.",
                unit="MPa",
                symbol="σ_3",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "mean_4",
                "Mean of the lowest strengths, stage 4 without cracks.",
                unit="MPa",
                symbol="μ_4",
                required=False,
                **_POS,
            ),
            Param(
                "deviation_4",
                "Standard deviation of these strengths, stage 4 without cracks.",
                unit="MPa",
                symbol="σ_4",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "mean_5",
                "Mean strength of cracked wires. It adds the brittle wire model.",
                unit="MPa",
                symbol="μ_5",
                required=False,
                **_POS,
            ),
            Param(
                "deviation_5",
                "Standard deviation of the strength of cracked wires.",
                unit="MPa",
                symbol="σ_5",
                default=0.0,
                default_reason="No scatter.",
                hard_min=0.0,
            ),
            Param(
                "wire_diameter",
                "Diameter of a wire.",
                unit="mm",
                symbol="d_w",
                default=4.877,
                default_reason="0.192 in, the wire of the example.",
                **_POS,
            ),
            Param(
                "wire_area",
                "Nominal area of a wire, used in place of the diameter.",
                unit="mm^2",
                symbol="a_w",
                required=False,
                **_POS,
            ),
            Param(
                "cable_tension",
                "Tension of the cable from dead load, live load and temperature.",
                unit="kN",
                symbol="T",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("cable_strength", "Strength of the cable, simplified model.", "kN", "R"),
            Output("safety_factor", "Strength over tension.", "1", "SF"),
            Output("brittle_wire_strength", "Strength with the cracked wires, brittle wire model.", "kN", "R_b"),
            Output("sound_wires", "Wires that are neither broken nor cracked.", "1", "N_u"),
            Output("cracked_wires", "Cracked wires.", "1", "N_5"),
            Output("net_broken_wires", "Broken wires less the repaired ones.", "1", "N_n", intermediate=True),
            Output("mean_strength", "Mean strength of the sound wires.", "MPa", "μ_s", intermediate=True),
            Output("deviation", "Standard deviation of that strength.", "MPa", "σ_s", intermediate=True),
            Output("reduction_factor", "Reduction factor for the scatter.", "1", "K", intermediate=True),
        ),
        formulas=(
            "N_n = N_b − N_r ≥ 0, taken from stage 4",
            "N_5 = p_c3·N_3s + p_c4·(N_4s − N_n), each rounded up",
            "p_k = N_k/N_u; μ_s = Σ p_k·μ_k",
            "σ_s = √(Σ p_k·(σ_k² + μ_k²) − μ_s²)",
            "R = N_u·a_w·μ_s·K",
            "K = exp(−(1 + ln m)/m)/Γ(1 + 1/m), m from σ_s/μ_s",
            "R_b = a_w·max(s·Σ N_k·(1 − F_k(s)))",
            "SF = R/T",
        ),
        assumptions=(
            "One panel is judged on its own: the neighbours are sound and broken wires carry nothing in the panel.",
            "The strength of each group follows a Weibull distribution. The factor K is solved from it and agrees with the printed curve.",
            "All wires share the same strain and a wire drops out when it reaches its strength.",
        ),
        limitations=(
            "The effective development length over several panels and the regained force of broken wires are left out.",
            "The simplified model is meant to rank panels. It usually gives a low estimate.",
            "Load and resistance factors for normal bridges are not calibrated for suspension cables.",
            "The primer summarizes NCHRP Report 534 (2004). Use the full report and an experienced team for a real cable.",
        ),
        sources=(
            fhwa(
                "suspension_cables",
                "Chapter 4 and 7.4",
                "Equations 5.3.2.3-1 to 5.3.3.1.2-1 as printed, Figure 4-1 and the example of panel 77-78.",
            ),
        ),
        related=(
            "mechanical/G-7665",
            "mechanical/G-7666",
            "mechanical/G-9501",
        ),
        formula=_formula,
    )
)
