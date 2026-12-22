"""mechanical/M-5109 — stress wave in a spring that is struck at one end."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import positive
from ._spring import IS_7906_1, SHEAR_MODULUS

CALC_ID = "mechanical/M-5109"


def _formula(v, ctx):
    wave = math.sqrt(2.0 * v["density"] * v["shear_modulus"] * 1e6)  # Pa per m/s
    added = v["impact_speed"] * wave / 1e6
    before = v["initial_stress"]
    total = before + added
    result = {"stress_increase": added, "total_stress": total, "stress_per_speed": wave / 1e6}
    limit = v["allowable_stress"]
    if limit is not None:
        if limit <= before:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the spring already has {before:g} MPa before the blow, not less than the allowable {limit:g} MPa.",
                hint="Give a lower initial_stress or a higher allowable_stress.",
            )
        result["highest_speed"] = (limit - before) * 1e6 / wave
        result["utilization"] = 100.0 * total / limit
        if total > limit * (1.0 + 1e-9):
            ctx.warn(
                "impact_too_fast",
                f"The blow raises the stress to {total:.4g} MPa, above the allowable {limit:g} MPa. A thicker wire does not "
                "help; only a lower speed or a lower initial stress does.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Impact stress in a coil spring",
        version="1.0.0",
        summary=(
            "Shear stress that a sudden blow adds to a helical spring, and the highest speed at the end of the spring that the "
            "wire can take."
        ),
        keywords=(
            "spring impact",
            "shock on a spring",
            "impact velocity",
            "stress wave in a spring",
            "弹簧冲击",
            "冲击载荷",
            "冲击速度",
        ),
        inputs=(
            positive("impact_speed", "Speed to which the end of the spring is suddenly brought.", "m/s", "v"),
            Param(
                "initial_stress",
                "Shear stress in the wire before the blow, for example from the preload.",
                unit="MPa",
                symbol="τ_1",
                default=0.0,
                default_reason="spring without load",
                hard_min=0.0,
            ),
            positive("allowable_stress", "Allowable shear stress of the wire.", "MPa", "τ_zul", required=False),
            SHEAR_MODULUS,
            positive(
                "density",
                "Density of the wire.",
                "kg/m**3",
                "ρ",
                required=False,
                default=7850.0,
                default_reason="spring steel",
            ),
        ),
        outputs=(
            Output("stress_increase", "Shear stress added by the blow.", "MPa", "τ_st"),
            Output("total_stress", "Stress before the blow plus the added one.", "MPa", "τ"),
            Output("stress_per_speed", "Added stress for each m/s.", "MPa/(m/s)", "τ_v"),
            Output("highest_speed", "Speed that just reaches the allowable stress.", "m/s", "v_max"),
            Output("utilization", "Total stress over the allowable one.", "percent", "U"),
        ),
        formulas=(
            "τ_st = v·√(2·ρ·G)",
            "τ = τ_1 + τ_st",
            "v_max = (τ_zul − τ_1)/√(2·ρ·G)",
        ),
        assumptions=(
            "The end of the spring takes the speed at once; the wave has not come back from the other end yet.",
        ),
        limitations=(
            "Waves that are thrown back at the ends add up and can double the stress; coils that strike each other are not covered.",
            "The stress is without the correction for the curvature of the wire.",
        ),
        sources=(IS_7906_1,),
        related=("mechanical/M-5101", "mechanical/M-5107"),
        formula=_formula,
    )
)
