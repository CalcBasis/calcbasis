"""mechanical/M-3214 — preloaded pair of bearings under an axial force."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import bisect, need

CALC_ID = "mechanical/M-3214"
POWER = {"ball": 1.5, "roller": 1.0}
PAIR = Source(
    title="Two bearings pressed against each other",
    license_status="own_derivation",
    note="Each bearing follows F = k·δ^m, with m = 3/2 for balls (Hertz point contact) and m = 1 for rollers. Clamped rings keep the sum of "
    "the two deflections, so a shaft shift s adds to one bearing and takes from the other. A spring keeps the force of the second bearing instead.",
)


def _formula(v, ctx):
    m = POWER[v["bearing_type"]]
    if (v["reference_load_b"] is None) != (v["reference_deflection_b"] is None):
        need(CALC_ID, v, "bearing B", "reference_load_b", "reference_deflection_b")
    first = v["reference_load"] * 1e3 / v["reference_deflection"] ** m  # N/µm^m
    second = first if v["reference_load_b"] is None else v["reference_load_b"] * 1e3 / v["reference_deflection_b"] ** m
    preload, force = v["preload"] * 1e3, v["axial_force"] * 1e3
    start_a, start_b = (preload / first) ** (1.0 / m), (preload / second) ** (1.0 / m)
    alone = (force / first) ** (1.0 / m)
    if v["preload_type"] == "rigid":

        def balance(s: float) -> float:
            return first * (start_a + s) ** m - second * max(start_b - s, 0.0) ** m - force

        shift = bisect(balance, 0.0, max(start_b, alone)) if force > 0.0 else 0.0
        load_a, load_b = first * (start_a + shift) ** m, second * max(start_b - shift, 0.0) ** m
        lift = first * (start_a + start_b) ** m
        needed = preload * force / lift
        stiffness = m * preload * (1.0 / start_a + 1.0 / start_b)
        loose = force >= lift * (1.0 - 1e-9)
    else:
        load_a, load_b = preload + force, preload
        shift = (load_a / first) ** (1.0 / m) - start_a
        lift, needed, loose = None, None, False
        stiffness = m * preload / start_a
    out = {
        "shaft_shift": shift,
        "bearing_a_load": load_a / 1e3,
        "bearing_b_load": load_b / 1e3,
        "preloaded_stiffness": stiffness,
        "preload_offset": start_a + start_b,
        "shift_without_preload": alone,
    }
    if force > 0.0:
        out["shift_ratio"] = shift / alone
    if lift is not None:
        out["lift_off_force"] = lift / 1e3
        out["needed_preload"] = needed / 1e3
    if loose:
        ctx.warn("bearing_unloaded", "The axial force lifts bearing B off. Its balls can slip; use more preload.")
    return out


def _reference(name: str, text: str, unit: str, symbol: str, required: bool):
    return positive(name, text, unit, symbol, required=required)


register(
    Calculation(
        id=CALC_ID,
        name="Bearing preload: stiffness and lift-off force",
        version="1.0.0",
        summary="Axial shift, bearing loads, stiffness and lift-off force of a pair of angular contact or tapered roller bearings that are "
        "preloaded rigidly or with a spring.",
        keywords=(
            "bearing preload",
            "angular contact bearing pair",
            "spindle bearing stiffness",
            "lift-off force",
            "preload diagram",
            "spring preload",
            "轴承预紧",
            "定位预紧",
            "角接触轴承配对",
            "预紧力",
            "轴向刚度",
        ),
        inputs=(
            Param(
                "bearing_type",
                "Ball bearings get stiffer with the load; roller bearings are counted as linear.",
                kind="choice",
                choices=("ball", "roller"),
                default="ball",
                default_reason="angular contact ball bearings",
            ),
            _reference(
                "reference_load", "Axial load of a point on the deflection curve of bearing A.", "kN", "F_1", True
            ),
            _reference("reference_deflection", "Axial deflection of bearing A at that load.", "um", "δ_1", True),
            _reference("reference_load_b", "The same for bearing B, if it differs.", "kN", "F_2", False),
            _reference("reference_deflection_b", "Axial deflection of bearing B at that load.", "um", "δ_2", False),
            positive("preload", "Preload of the pair without outside force.", "kN", "F_0"),
            Param(
                "axial_force",
                "Outside axial force on the shaft, towards bearing A.",
                unit="kN",
                symbol="F_a",
                default=0.0,
                default_reason="preload alone",
                hard_min=0.0,
            ),
            Param(
                "preload_type",
                "rigid: rings clamped at a fixed distance; spring: a soft spring presses bearing B.",
                kind="choice",
                choices=("rigid", "spring"),
                default="rigid",
                default_reason="usual for spindles",
            ),
        ),
        outputs=(
            Output("shaft_shift", "Axial shift of the shaft by the outside force.", "um", "s_a"),
            Output("bearing_a_load", "Axial load of bearing A.", "kN", "F_A"),
            Output("bearing_b_load", "Axial load of bearing B.", "kN", "F_B"),
            Output("lift_off_force", "Outside force at which bearing B gets free.", "kN", "F_L"),
            Output("needed_preload", "Smallest preload that keeps bearing B loaded at this force.", "kN", "F_0m"),
            Output("preloaded_stiffness", "Axial stiffness around the preload.", "N/um", "c_a"),
            Output("shift_without_preload", "Shift of bearing A alone, without preload.", "um", "s_0"),
            Output("shift_ratio", "Shift with preload over shift without.", "1", "r_s"),
            Output(
                "preload_offset",
                "Deflection of both bearings by the preload, the gap to grind off or to clamp.",
                "um",
                "δ_0",
            ),
        ),
        formulas=(
            "k_A = F_1/δ_1^m, k_B = F_2/δ_2^m, m = 3/2 (ball) or 1 (roller)",
            "δ_A = (F_0/k_A)^(1/m), δ_B = (F_0/k_B)^(1/m), δ_0 = δ_A + δ_B",
            "rigid: F_A = k_A·(δ_A + s_a)^m, F_B = k_B·(δ_B − s_a)^m, F_A − F_B = F_a",
            "rigid: F_L = k_A·δ_0^m, F_0m = F_0·F_a/F_L, c_a = m·F_0·(1/δ_A + 1/δ_B)",
            "spring: F_A = F_0 + F_a, F_B = F_0, s_a = (F_A/k_A)^(1/m) − δ_A, c_a = m·F_0/δ_A",
            "s_0 = (F_a/k_A)^(1/m), r_s = s_a/s_0",
        ),
        assumptions=(
            "Shaft, housing and spacers are stiff against the bearings.",
            "The preload is the one in running condition, after fits, heat and speed.",
            "The spring of a spring preload is much softer than the bearings.",
        ),
        limitations=(
            "Heat of the shaft and centrifugal force can raise a rigid preload several times.",
            "Radial loads change the axial deflection and are not counted.",
            "The contact angle grows with the load, so real ball bearings stiffen a little more than shown.",
        ),
        sources=(PAIR,),
        related=("mechanical/M-3011", "mechanical/M-3117", "mechanical/M-3106"),
        formula=_formula,
    )
)
