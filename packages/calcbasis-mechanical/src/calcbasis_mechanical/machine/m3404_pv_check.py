"""mechanical/M-3404 — pressure, sliding speed and pv of a plain bearing without a full oil film."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive

CALC_ID = "mechanical/M-3404"
MECHANICS = Source(
    title="Mean pressure, sliding speed and friction power of plain bearings",
    license_status="own_derivation",
    note="Load over projected area, circumference times speed, and p·v as the friction power per area divided by the "
    "friction coefficient. A swinging shaft slides four times the angle β on each side per full cycle.",
)


def _need(v, *names: str) -> None:
    for name in names:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {name} is needed for this bearing.",
                hint=f"Give {' and '.join(names)}.",
            )


def _formula(v, ctx):
    load, inner = v["load"] * 1e3, v["diameter"]
    if v["bearing"] == "journal":
        _need(v, "width")
        area, track = inner * v["width"], inner
    else:
        _need(v, "outer_diameter")
        if v["outer_diameter"] <= inner:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the outside of the washer is not larger than its bore.",
                hint="Give outer_diameter above diameter.",
            )
        area = math.pi / 4.0 * (v["outer_diameter"] ** 2 - inner**2)
        track = (v["outer_diameter"] + inner) / 2.0
    swing = (v["swing_angle"], v["swing_frequency"])
    if (v["speed"] is None) == (swing == (None, None)) or (None in swing and swing != (None, None)):
        raise CalcError(
            "conflicting_inputs" if v["speed"] is not None else "missing_input",
            f"{CALC_ID}: the motion is not clear.",
            hint="Give speed for a turning shaft, or both swing_angle and swing_frequency for a swinging one.",
        )
    if v["speed"] is not None:
        turns = v["speed"] / 60.0
    else:
        turns = 4.0 * swing[0] / 360.0 * swing[1]
    speed = math.pi * track / 1e3 * turns
    pressure = load / area
    out = {"pressure": pressure, "sliding_speed": speed, "pv": pressure * speed}
    if v["friction_coefficient"] is not None:
        out["friction_torque"] = v["friction_coefficient"] * load * track / 2e3
        out["friction_power"] = v["friction_coefficient"] * load * speed
    for name, limit, what in (
        ("pressure", "allowed_pressure", "pressure"),
        ("sliding_speed", "allowed_speed", "sliding speed"),
        ("pv", "allowed_pv", "pv value"),
    ):
        if v[limit] is not None:
            use = out[f"{name}_utilization"] = out[name] / v[limit]
            if use > 1.0 + 1e-9:
                ctx.warn(f"{name}_exceeded", f"The {what} is above its limit.")
    if v["bearing"] == "journal" and (v["allowed_pressure"] is not None or v["allowed_pv"] is not None):
        needs = []
        if v["allowed_pressure"] is not None:
            needs.append(load / (v["allowed_pressure"] * inner))
        if v["allowed_pv"] is not None:
            needs.append(load * speed / (v["allowed_pv"] * inner))
        out["required_width"] = max(needs)
    return out


def _limit(name: str, text: str, unit: str, symbol: str) -> Param:
    return positive(name, text, unit, symbol, required=False)


register(
    Calculation(
        id=CALC_ID,
        name="Plain bearing check of p, v and pv",
        version="1.0.0",
        summary="Mean pressure, sliding speed and pv value of bushes and thrust washers that run dry, greased or with little oil, "
        "for turning and swinging shafts, against the limits of the material.",
        keywords=(
            "pv value",
            "pv factor",
            "bushing pressure velocity",
            "boundary lubricated bearing",
            "dry bushing",
            "pv 校核",
            "轴承 pv 值",
            "非液体摩擦滑动轴承",
            "滑动轴承比压",
        ),
        inputs=(
            Param(
                "bearing",
                "Bush for a radial load, or washer for an axial load.",
                kind="choice",
                choices=("journal", "thrust"),
                default="journal",
                default_reason="the most common plain bearing",
            ),
            positive("load", "Load on the bearing.", "kN", "F"),
            positive("diameter", "Bore of the bush or of the thrust washer.", "mm", "d"),
            _limit("width", "Width of the bush that carries.", "mm", "B"),
            _limit("outer_diameter", "Outside diameter of the thrust washer.", "mm", "D"),
            _limit("speed", "Speed of a turning shaft.", "rpm", "n"),
            _limit("swing_angle", "Angle that a swinging shaft moves to each side of the middle.", "deg", "β"),
            _limit("swing_frequency", "Full cycles to and fro per time.", "Hz", "f_s"),
            _limit("friction_coefficient", "Friction coefficient, for torque and heat.", "1", "μ"),
            _limit("allowed_pressure", "Highest mean pressure of the material.", "MPa", "p_zul"),
            _limit("allowed_speed", "Highest sliding speed of the material.", "m/s", "v_zul"),
            _limit("allowed_pv", "Highest pv value of the material.", "MPa*m/s", "pv_zul"),
        ),
        outputs=(
            Output("pressure", "Mean pressure.", "MPa", "p"),
            Output("sliding_speed", "Sliding speed, for a washer at its mean diameter.", "m/s", "v"),
            Output("pv", "Pressure times sliding speed.", "MPa*m/s", "pv"),
            Output("pressure_utilization", "Pressure over its limit.", "1", "u_p"),
            Output("sliding_speed_utilization", "Sliding speed over its limit.", "1", "u_v"),
            Output("pv_utilization", "pv value over its limit.", "1", "u_pv"),
            Output("required_width", "Smallest width of the bush for the limits of p and pv.", "mm", "B_req"),
            Output("friction_torque", "Friction torque.", "N*m", "T_f"),
            Output("friction_power", "Friction heat.", "W", "P_f"),
        ),
        formulas=(
            "bush: p = F/(d·B), d_m = d",
            "thrust washer: p = 4·F/(π·(D² − d²)), d_m = (D + d)/2",
            "turning: v = π·d_m·n/60; swinging: v = π·d_m·4·β/360·f_s",
            "u_p = p/p_zul, u_v = v/v_zul, u_pv = p·v/pv_zul",
            "B_req = max(F/(d·p_zul), F·v/(d·pv_zul))",
            "T_f = μ·F·d_m/2, P_f = μ·F·v",
        ),
        assumptions=(
            "The load is spread evenly over the projected area of the bush or over the face of the washer.",
            "Mean sliding speed over time for a swinging shaft.",
        ),
        limitations=(
            "Take the limits from the data sheet of the material. They depend on lubrication, temperature and shaft surface.",
            "Swinging shafts wear differently from turning ones; some makers give separate limits.",
            "Edge pressure from bent or tilted shafts is not included. Keep the width below about the diameter.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/M-3409", "mechanical/M-3301"),
        formula=_formula,
    )
)
