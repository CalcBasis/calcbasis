"""mechanical/K-7101 — safety of a rail crane against being moved by the wind (IS 807)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import INDIAN, is807, optional_zero, positive

CALC_ID = "mechanical/K-7101"
ROLLING = {"antifriction": 0.010, "bushed": 0.015}


def _formula(v, ctx):
    push = 1.1 * v["wind_force"]
    braked = v["brake_friction"] * v["braked_load"]
    rolling = ROLLING[v["bearings"]] * v["free_load"]
    hold = braked + rolling
    if hold <= 0.0 and v["clamps"] == 0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: nothing holds the crane.", hint="Give braked_load, free_load or clamps."
        )
    missing = max(push - hold, 0.0)
    clamps = v["clamps"]
    clamp_hold = 0.0
    result = {
        "wind_push": push,
        "brake_hold": braked,
        "rolling_hold": rolling,
        "missing_force": missing,
        "free_wind_force": hold / 1.1,
    }
    if clamps > 0:
        result["needed_clamp_force"] = missing / (2.0 * v["clamp_friction"] * clamps)
        if v["clamp_force"] is not None:
            clamp_hold = 2.0 * v["clamp_friction"] * clamps * v["clamp_force"]
            result["clamp_hold"] = clamp_hold
    elif v["clamp_force"] is not None:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: clamp_force needs the number of clamps.", hint="Give clamps of 1 or more."
        )
    use = push / (hold + clamp_hold) if hold + clamp_hold > 0.0 else None
    if use is not None:
        result["utilization"] = 100.0 * use
    if use is None or use > 1.0 + 1e-9:
        ctx.warn("crane_drifts", "Brakes, rolling resistance and the given clamps do not hold the crane in this wind.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Rail crane held against the wind: brakes and rail clamps",
        version="1.0.0",
        summary="Checks if braked wheels and rolling resistance hold a parked rail crane in the largest wind with a 10 % margin, and the jaw force that rail clamps need, by IS 807.",
        keywords=(
            "crane drift wind",
            "rail clamp force",
            "gantry crane blown along rails",
            "crane storm brake",
            "safety against movement by wind",
            "IS 807",
            "起重机防风抗滑",
            "夹轨器夹紧力",
        ),
        inputs=(
            positive("wind_force", "Largest wind force along the rails.", "kN", "F_w"),
            optional_zero("braked_load", "Sum of the loads of all braked wheels.", "kN", "R_b", "no braked wheels"),
            optional_zero(
                "free_load", "Sum of the loads of all wheels without brake.", "kN", "R_f", "all wheels braked"
            ),
            Param(
                "bearings",
                "Bearings of the wheels without brake.",
                kind="choice",
                choices=tuple(ROLLING),
                default="antifriction",
                default_reason="rolling bearings",
            ),
            Param(
                "brake_friction",
                "Friction between braked wheel and rail.",
                symbol="μ",
                default=0.14,
                default_reason="IS 807, 10.2",
                hard_min=0.01,
                hard_max=0.5,
            ),
            Param(
                "clamps",
                "Rail clamps with two jaws each.",
                symbol="n",
                default=0,
                default_reason="no clamps",
                hard_min=0,
                hard_max=100,
                whole=True,
            ),
            positive("clamp_force", "Force of each jaw, for a check.", "kN", "N", required=False),
            Param(
                "clamp_friction",
                "Friction between jaw and rail.",
                symbol="μ_c",
                default=0.25,
                default_reason="IS 807, 10.2",
                hard_min=0.05,
                hard_max=0.6,
            ),
        ),
        outputs=(
            Output("utilization", "Push over holding force.", "percent", "η"),
            Output("wind_push", "Wind force with its margin of 10 %.", "kN", "F_d"),
            Output("brake_hold", "Force that the braked wheels hold.", "kN", "H_b"),
            Output("rolling_hold", "Rolling resistance of the other wheels.", "kN", "H_f"),
            Output("missing_force", "Force left for clamps, chains or pins.", "kN", "H_c"),
            Output("needed_clamp_force", "Force that each jaw needs.", "kN", "N_req"),
            Output("clamp_hold", "Force that the given clamps hold.", "kN", "H_n"),
            Output("free_wind_force", "Largest wind force without clamps.", "kN", "F_0"),
        ),
        formulas=(
            "F_d = 1.1·F_w",
            "H_b = μ·R_b, H_f = 0.010·R_f with rolling bearings, 0.015·R_f with bushes",
            "H_c = max(F_d − H_b − H_f, 0), N_req = H_c/(2·μ_c·n)",
            "H_n = 2·μ_c·n·N, η = F_d/(H_b + H_f + H_n)",
            "F_0 = (H_b + H_f)/1.1",
        ),
        assumptions=(
            "The brakes are strong enough to block their wheels, so the wheels slide before the brakes slip.",
            "The track is level. For a slope add the downhill force of the crane to the wind force.",
        ),
        limitations=(
            INDIAN,
            "The wind lifts the wheels on the windward side. Use the wheel loads in the storm, without the load on the hook.",
            "Wet, icy or oily rails hold less. Many operators need pins or tie-downs for storms, whatever this result says.",
            "The clamp, the rail and its fastening need their own strength check.",
        ),
        sources=(is807("clause 10.2", "Margin on the wind, friction and rolling resistance."),),
        related=("mechanical/K-1402", "mechanical/K-3305", "mechanical/K-7002"),
        formula=_formula,
    )
)
