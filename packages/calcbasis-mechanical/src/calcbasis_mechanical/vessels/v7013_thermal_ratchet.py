"""mechanical/V-7013 — thermal stress ratchet limit (Bree diagram)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-7013"
PROFILES = ("linear", "parabolic")

BREE = Source(
    title="Bree, J., Elastic-plastic behaviour of thin tubes subjected to internal pressure and intermittent "
    "high-heat fluxes, J. Strain Analysis 2 (1967), 226-238; limits as given in ASME Section VIII Division 2, "
    "5.5.6.3, and Section III, NB-3222.5",
    license_status="method_cited",
    note="With X = primary membrane stress over yield strength, the largest cyclic secondary thermal stress "
    "range without ratcheting is S_Q = Y·S_y: for a linear temperature variation through the wall Y = 1/X for "
    "X below 0.5 and 4·(1 − X) from 0.5 to 1; for a parabolic variation Y = 1/(0.1224 + 0.9944·X²) for X below "
    "0.615 and 5.2·(1 − X) from 0.615 to 1. First restated from memory; checked on 2026-12-22 against the text of "
    "NB-3222.5(a) quoted in Sandia report SAND94-0187 (1994, section 2.4; OSTI 10180104): linear case 1/X and "
    "4·(1 − X), parabolic case 5.2·(1 − X) above 0.615 and the values 4.65, 3.55 and 2.70 at X = 0.3, 0.4 and "
    "0.5 below it. The formula 1/(0.1224 + 0.9944·X²) is our own fit through those values (within 1.5 %); the "
    "code gives only the three values. The linear boundaries also agree with Table 1 of Chen et al., The Bree "
    "problem with different yield stresses on-load and off-load (2014). The paper and the current code were "
    "not read.",
)


def limit_factor(x: float, profile: str) -> float:
    """Y = allowable thermal stress range over yield strength."""
    if profile == "linear":
        return 1.0 / x if x < 0.5 else 4.0 * (1.0 - x)
    return 1.0 / (0.1224 + 0.9944 * x * x) if x < 0.615 else 5.2 * (1.0 - x)


def _formula(v, ctx):
    x = v["primary_membrane_stress"] / v["yield_strength"]
    if x > 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the primary membrane stress exceeds the yield strength "
            f"(X = {x:.3f}).",
            hint="The primary membrane stress must first meet its own limit.",
        )
    y = limit_factor(x, v["profile"])
    allowable = y * v["yield_strength"]
    out = {"allowable_thermal_range": allowable, "stress_ratio": x, "limit_factor": y}
    if v["thermal_stress_range"] is not None:
        if allowable > 0.0:
            out["utilisation"] = v["thermal_stress_range"] / allowable
        if v["thermal_stress_range"] > allowable:
            ctx.warn(
                "ratcheting_possible",
                f"The thermal stress range ({v['thermal_stress_range']:g} MPa) exceeds the limit "
                f"({allowable:.1f} MPa): strain can grow with every cycle.",
            )
    if x == 1.0:
        ctx.warn("no_thermal_capacity", "At X = 1 no cyclic thermal stress is allowed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal stress ratchet limit (Bree diagram)",
        version="1.0.0",
        summary=(
            "Largest cyclic thermal stress range through the wall that a shell under steady pressure stress "
            "can take without ratcheting, for a linear or parabolic temperature variation, with the "
            "utilisation of a given thermal stress range."
        ),
        keywords=(
            "thermal ratcheting",
            "Bree diagram",
            "ratchet limit",
            "thermal stress range",
            "shakedown",
            "progressive distortion",
            "热应力棘轮",
            "Bree 图",
            "棘轮效应",
            "安定",
            "热应力范围",
        ),
        inputs=(
            Param(
                "primary_membrane_stress",
                "General primary membrane stress from pressure (and other sustained loads).",
                unit="MPa",
                symbol="P_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength at the average temperature of the cycle.",
                unit="MPa",
                symbol="S_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "profile",
                "Temperature variation through the wall: linear, or parabolic (monotonic rise or fall).",
                kind="choice",
                choices=PROFILES,
            ),
            Param(
                "thermal_stress_range",
                "Range of the secondary equivalent thermal stress over the cycle, on an elastic basis "
                "(optional; mechanical/V-2016).",
                unit="MPa",
                symbol="ΔQ",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("allowable_thermal_range", "Limit on the thermal stress range.", "MPa", "S_Q"),
            Output("utilisation", "Thermal stress range over the limit (with the range).", "1", "ΔQ/S_Q"),
            Output("stress_ratio", "Primary membrane stress over yield strength.", "1", "X", intermediate=True),
            Output("limit_factor", "Limit over yield strength.", "1", "Y", intermediate=True),
        ),
        formulas=(
            "X = P_m/S_y, S_Q = Y·S_y",
            "linear:  Y = 1/X  (X < 0.5);  Y = 4·(1 − X)  (0.5 ≤ X ≤ 1)",
            "parabolic:  Y = 1/(0.1224 + 0.9944·X²)  (X < 0.615);  Y = 5.2·(1 − X)  (0.615 ≤ X ≤ 1)",
        ),
        assumptions=(
            "Axisymmetric shell under steady pressure with a cyclic temperature difference through the wall; "
            "elastic, perfectly plastic material.",
        ),
        limitations=(
            "A ratchet check only: the range of primary plus secondary stress and fatigue are separate checks.",
            "Not for thermal stress along the shell, for discontinuities or for creep temperatures.",
        ),
        sources=(BREE,),
        related=("mechanical/V-2016", "mechanical/V-7015", "mechanical/V-7103"),
        formula=_formula,
    )
)
