"""mechanical/G-9504 — change of cable tension with load, temperature and support movement."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9504"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

STATE = Source(
    title="Change-of-state equation of a shallow elastic cable (Irvine, Cable Structures; standard in overhead "
    "line and cable roof design)",
    license_status="public_domain",
    note="The unstressed length of the cable is the same in both states: span + w²·L³/(24·H²) − H·L/(E·A) − "
    "α·ΔT·L is conserved. This gives a cubic in the new horizontal tension.",
)


def new_tension(h1: float, w1: float, w2: float, span: float, ea: float, thermal_strain: float, movement: float):
    """Horizontal tension in state 2 (consistent units), from H²·(H − K) = E·A·w2²·L²/24."""
    k = h1 - ea * w1**2 * span**2 / (24.0 * h1**2) - ea * thermal_strain + ea * movement / span
    c = ea * w2**2 * span**2 / 24.0
    low = max(k, 0.0)
    high = max(k, 0.0) + c ** (1.0 / 3.0) + 1.0
    while high**2 * (high - k) < c:
        high *= 2.0
    for _ in range(200):
        mid = 0.5 * (low + high)
        if mid**2 * (mid - k) < c:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


def _formula(v, ctx):
    span = v["span"] * 1e3
    area, modulus = v["area"], v["elastic_modulus"]
    h1 = v["initial_tension"] * 1e3
    w1 = v["initial_load"]  # kN/m = N/mm
    w2 = v["final_load"] if v["final_load"] is not None else w1
    dt = v["temperature_change"]
    movement = v["span_change"]
    if w2 == w1 and dt == 0.0 and movement == 0.0:
        raise CalcError(
            "invalid_value",
            "Nothing changes between the two states.",
            hint="Give a final_load different from initial_load, a temperature_change or a span_change.",
        )
    ea = modulus * area
    h2 = new_tension(h1, w1, w2, span, ea, v["expansion_coefficient"] * dt, movement)
    sag1 = w1 * span**2 / (8.0 * h1)
    sag2 = w2 * span**2 / (8.0 * h2)
    if max(sag1, sag2) > span / 8.0:
        ctx.warn(
            "deep_cable",
            "The sag exceeds 1/8 of the span in one of the states. The change-of-state equation assumes a "
            "shallow cable and is inaccurate here.",
        )
    return {
        "final_tension": h2 * 1e-3,
        "tension_change": (h2 - h1) * 1e-3,
        "tension_ratio": h2 / h1,
        "final_sag": sag2,
        "initial_sag": sag1,
        "sag_change": sag2 - sag1,
        "final_stress": h2 / area,
        "initial_stress": h1 / area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cable tension change with load, temperature and support movement",
        version="1.0.0",
        summary=(
            "New horizontal tension and sag of a shallow elastic cable or pretensioned rod when the load, "
            "the temperature or the distance between its anchorages changes, from the change-of-state "
            "equation. Use it to find how much pretension is lost on a warm day, how tension rises under "
            "added load, or the effect of an anchorage that moves."
        ),
        keywords=(
            "cable change of state",
            "cable pretension loss",
            "temperature effect on cable tension",
            "cable tension under added load",
            "support movement cable",
            "索预张力",
            "索状态方程",
            "温度对索力的影响",
            "支座位移",
            "预应力损失",
        ),
        inputs=(
            Param(
                "span", "Horizontal distance between the anchorages in the initial state.", unit="m", symbol="L", **_POS
            ),
            Param("area", "Metallic cross-sectional area of the cable or rod.", unit="mm**2", symbol="A", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the cable or rod. No default: it differs between rods, strands and ropes.",
                unit="MPa",
                symbol="E",
                **_POS,
            ),
            Param("initial_tension", "Horizontal tension in the initial state.", unit="kN", symbol="H_1", **_POS),
            Param(
                "initial_load",
                "Uniform load per metre of span in the initial state.",
                unit="kN/m",
                symbol="w_1",
                **_POS,
            ),
            Param(
                "final_load",
                "Uniform load per metre of span in the final state. Taken equal to the initial load when left out.",
                unit="kN/m",
                symbol="w_2",
                required=False,
                **_POS,
            ),
            Param(
                "temperature_change",
                "Final minus initial temperature of the cable.",
                unit="delta_degC",
                symbol="ΔT",
                default=0.0,
                default_reason="No temperature change unless one is given.",
            ),
            Param(
                "expansion_coefficient",
                "Coefficient of linear thermal expansion.",
                unit="1/K",
                symbol="α",
                hard_min=0.0,
                default=1.2e-5,
                default_reason="12 × 10⁻⁶ per kelvin, the usual value for structural steel.",
            ),
            Param(
                "span_change",
                "Increase of the distance between the anchorages (negative if they move together).",
                unit="mm",
                symbol="ΔL",
                default=0.0,
                default_reason="The anchorages do not move unless a value is given.",
            ),
        ),
        outputs=(
            Output("final_tension", "Horizontal tension in the final state.", "kN", "H_2"),
            Output("tension_change", "Final minus initial horizontal tension.", "kN", "ΔH"),
            Output("tension_ratio", "Final divided by initial horizontal tension.", "1", "H_2/H_1"),
            Output("final_sag", "Sag in the final state.", "mm", "f_2"),
            Output("initial_sag", "Sag in the initial state.", "mm", "f_1"),
            Output("sag_change", "Final minus initial sag.", "mm", "Δf"),
            Output("final_stress", "Stress from the horizontal tension in the final state.", "MPa", "σ_2"),
            Output(
                "initial_stress",
                "Stress from the horizontal tension in the initial state.",
                "MPa",
                "σ_1",
                intermediate=True,
            ),
        ),
        formulas=(
            "H_2²·(H_2 − K) = E·A·w_2²·L²/24",
            "K = H_1 − E·A·w_1²·L²/(24·H_1²) − E·A·α·ΔT + E·A·ΔL/L",
            "f = w·L²/(8·H)",
        ),
        assumptions=(
            "The cable is shallow (sag below about 1/8 of the span), so its profile is a parabola and the "
            "tension is nearly constant along it.",
            "The material is linear elastic with a constant modulus, and the anchorages are at the same level.",
            "The load is uniform along the span in both states.",
        ),
        limitations=(
            "Deep cables, inclined cables, point loads and the construction stretch of new ropes are not covered.",
            "A cable needs some load: for a weightless tie the change is simply E·A·(ΔL/L − α·ΔT).",
        ),
        sources=(STATE,),
        related=("mechanical/G-9502", "mechanical/G-2006"),
        formula=_formula,
    )
)
