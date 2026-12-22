"""mechanical/M-5105 — fatigue of a helical compression spring."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._spring import IS_7906_1, coil, index, shear, wahl, wire
from ._strength import optional

CALC_ID = "mechanical/M-5105"
GOODMAN = Source(
    title="Goodman line of a spring wire in torsion",
    license_status="own_derivation",
    note="The line runs through the endurance point (τ_Dm, τ_Da) of the test and through the shear strength τ_B on the mean axis. In service the "
    "low force of a spring is its preload and stays; only the high force grows. The safety that counts keeps τ_1 and stretches the stroke.",
)


def _formula(v, ctx):
    d, big_d = v["wire_diameter"], v["coil_diameter"]
    low, high = v["lowest_force"], v["highest_force"]
    if high <= low:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the highest force of {high:g} N is not above the lowest force of {low:g} N.",
            hint="A spring that does not move does not tire; use mechanical/M-5101.",
        )
    strength, mean_test, swing_test = v["shear_strength"], v["endurance_mean"], v["endurance_amplitude"]
    if mean_test >= strength:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the mean stress of the endurance test is not below the shear strength.",
            hint="Check endurance_mean and shear_strength; both are shear stresses.",
        )
    w = index(CALC_ID, ctx, d, big_d)
    k = wahl(w)
    first, last = k * shear(low, d, big_d), k * shear(high, d, big_d)
    swing, mean = (last - first) / 2.0, (last + first) / 2.0
    reversed_ = swing_test / (1.0 - mean_test / strength)
    if first >= strength:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the preload alone reaches the shear strength.",
            hint="The spring would set at once. Use a thicker wire or a lower force.",
        )
    slope = 1.0 / reversed_ + 1.0 / strength
    stroke_safety = (1.0 - first / strength) / (swing * slope)
    out = {
        "stroke_safety": stroke_safety,
        "load_safety": 1.0 / (swing / reversed_ + mean / strength),
        "stress_amplitude": swing,
        "mean_stress": mean,
        "lowest_stress": first,
        "highest_stress": last,
        "allowable_amplitude": reversed_ * (1.0 - mean / strength),
        "reversed_endurance": reversed_,
        "allowable_highest_force": low + stroke_safety / v["safety_factor"] * (high - low),
        "correction_factor": k,
        "spring_index": w,
    }
    if v["yield_strength"] is not None:
        out["static_safety"] = v["yield_strength"] / last
        if last > v["yield_strength"]:
            ctx.warn("spring_sets", "The highest stress is above the shear yield strength. The spring gets shorter.")
    if stroke_safety < v["safety_factor"] * (1.0 - 1e-9):
        ctx.warn("fatigue", "The safety against fatigue is below the wanted one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compression spring fatigue (Goodman)",
        version="1.0.0",
        summary="Safety of a helical compression spring that moves between two forces, with the Goodman line through an endurance point "
        "of the wire, and the highest force it can take.",
        keywords=(
            "spring fatigue",
            "compression spring endurance",
            "Goodman spring",
            "valve spring life",
            "dynamic spring load",
            "Zimmerli",
            "弹簧疲劳",
            "压缩弹簧疲劳强度",
            "弹簧动载荷",
            "气门弹簧",
            "弹簧安全系数",
        ),
        inputs=(
            wire(),
            coil(),
            Param("lowest_force", "Lowest force, the preload.", unit="N", symbol="F_1", hard_min=0.0),
            positive("highest_force", "Highest force.", "N", "F_2"),
            positive("shear_strength", "Ultimate strength of the wire in shear.", "MPa", "τ_B"),
            positive(
                "endurance_amplitude",
                "Shear stress amplitude that the wire endures, from tests or the data of the wire maker.",
                "MPa",
                "τ_Da",
            ),
            Param(
                "endurance_mean",
                "Mean shear stress of these tests.",
                unit="MPa",
                symbol="τ_Dm",
                default=0.0,
                default_reason="fully reversed test",
                hard_min=0.0,
            ),
            optional("yield_strength", "Yield strength of the wire in shear.", "MPa", "τ_S"),
            Param(
                "safety_factor",
                "Wanted safety of the stroke.",
                symbol="S",
                default=1.0,
                default_reason="no margin",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("stroke_safety", "Factor by which the stroke could grow with the same preload.", "1", "S_h"),
            Output("load_safety", "Factor by which both forces could grow together.", "1", "S_v"),
            Output(
                "allowable_highest_force", "Highest force for the wanted safety, with the same preload.", "N", "F_zul"
            ),
            Output("static_safety", "Yield strength over highest stress.", "1", "S_S"),
            Output("stress_amplitude", "Amplitude of the shear stress.", "MPa", "τ_a"),
            Output("allowable_amplitude", "Amplitude that the wire endures at this mean stress.", "MPa", "τ_A"),
            Output("mean_stress", "Mean shear stress.", "MPa", "τ_m"),
            Output("lowest_stress", "Shear stress at the lowest force.", "MPa", "τ_1"),
            Output("highest_stress", "Shear stress at the highest force.", "MPa", "τ_2"),
            Output("reversed_endurance", "Endurance limit without mean stress.", "MPa", "τ_W"),
            Output("correction_factor", "Factor for the inner side of the coil.", "1", "k"),
            Output("spring_index", "Coil diameter over wire diameter.", "1", "w"),
        ),
        formulas=(
            "w = D/d, k = (4·w − 1)/(4·w − 4) + 0.615/w",
            "τ_1 = k·8·D·F_1/(π·d³), τ_2 = k·8·D·F_2/(π·d³)",
            "τ_a = (τ_2 − τ_1)/2, τ_m = (τ_2 + τ_1)/2",
            "τ_W = τ_Da/(1 − τ_Dm/τ_B), τ_A = τ_W·(1 − τ_m/τ_B)",
            "S_h = (1 − τ_1/τ_B)/(τ_a·(1/τ_W + 1/τ_B))",
            "S_v = 1/(τ_a/τ_W + τ_m/τ_B), S_S = τ_S/τ_2",
            "F_zul = F_1 + (F_2 − F_1)·S_h/S",
        ),
        assumptions=(
            "The correction factor counts for the amplitude and the mean stress alike, on the safe side.",
            "The endurance point belongs to the same wire diameter, surface and shot peening as the spring.",
        ),
        limitations=(
            "Surging of the coils adds stress when the machine runs near the frequency of the spring; see mechanical/M-5107.",
            "Rust and scratches lower the endurance a lot.",
            "The endurance data have to be given; none are stored here.",
        ),
        sources=(IS_7906_1, GOODMAN),
        related=("mechanical/M-5101", "mechanical/M-5107", "mechanical/M-1303"),
        formula=_formula,
    )
)
