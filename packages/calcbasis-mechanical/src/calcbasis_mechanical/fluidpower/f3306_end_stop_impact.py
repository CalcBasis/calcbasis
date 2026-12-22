"""mechanical/F-3306 — cylinder that hits its end without cushioning."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-3306"

SPRING_STOP = Source(
    title="CalcBasis derivation: mass on a spring with a steady push",
    license_status="own_derivation",
    note="Energy of motion plus the work of the push go into the spring of the stop; no energy is lost.",
)


def _formula(v, ctx):
    mass, speed, push = v["mass"], v["speed"], 1000.0 * v["driving_force"]
    energy = mass * speed**2 / 2.0
    out = {"kinetic_energy": energy}
    if v["stop_stiffness"] is None and v["stopping_distance"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give stop_stiffness or stopping_distance.",
            hint="Stiffness of the parts that take the impact, or the way over which a pad or damper stops the mass.",
        )
    if v["stop_stiffness"] is not None:
        k = 1e6 * v["stop_stiffness"]  # N/m
        root = math.sqrt(push**2 + 2.0 * k * energy)
        peak = push + root
        omega = math.sqrt(k / mass)
        out["peak_force"] = peak / 1000.0
        out["compression"] = 1000.0 * peak / k
        out["peak_deceleration"] = root / mass
        out["stopping_time"] = 1000.0 * (math.pi / 2.0 + math.atan2(push, speed * math.sqrt(k * mass))) / omega
        if push > 0.0:
            out["force_ratio"] = peak / push
    if v["stopping_distance"] is not None:
        way = v["stopping_distance"] / 1000.0
        out["mean_force"] = (energy / way + push) / 1000.0
        out["mean_deceleration"] = energy / way / mass
    if v["allowed_force"] is not None and v["stop_stiffness"] is not None:
        room = 1000.0 * v["allowed_force"] - push
        # peak = F + √(F² + k·m·v²) = F_zul
        if room > push:
            out["allowed_speed"] = math.sqrt((room**2 - push**2) / (1e6 * v["stop_stiffness"] * mass))
        else:
            out["allowed_speed"] = 0.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Impact force when a cylinder hits its end stop",
        version="1.0.0",
        summary=(
            "Force on the end cover, bolts or stop when a moving mass is not cushioned: peak force from the "
            "stiffness of the parts, mean force over a stopping distance, and the speed that is still allowed."
        ),
        keywords=(
            "end stop impact",
            "cylinder hits end cap",
            "no cushioning impact",
            "impact force from stiffness",
            "hard stop force",
            "行程末端冲击",
            "撞缸",
            "无缓冲冲击力",
            "油缸撞端盖",
            "硬限位冲击",
        ),
        inputs=(
            positive("mass", "Moving mass with piston and rod.", "kg", "m"),
            positive("speed", "Speed at the impact.", "m/s", "v"),
            Param(
                "driving_force",
                "Force that still pushes towards the stop: pressure force, or weight.",
                unit="kN",
                symbol="F",
                required=False,
                default=0.0,
                default_reason="mass runs freely",
                hard_min=0.0,
            ),
            positive(
                "stop_stiffness",
                "Stiffness of all parts that take the impact, in series.",
                "kN/mm",
                "c",
                required=False,
            ),
            positive(
                "stopping_distance",
                "Way over which a pad or shock absorber stops the mass.",
                "mm",
                "s_a",
                required=False,
            ),
            positive(
                "allowed_force",
                "Force the end cover or stop can take, to get the allowed speed.",
                "kN",
                "F_all",
                required=False,
            ),
        ),
        outputs=(
            Output("peak_force", "Largest force on the stop.", "kN", "F_max"),
            Output("mean_force", "Mean force over the stopping distance.", "kN", "F_m"),
            Output("allowed_speed", "Speed at which the peak reaches the allowed force.", "m/s", "v_all"),
            Output("force_ratio", "Peak over the driving force.", "1", "f_F"),
            Output("compression", "Way the stop gives.", "mm", "x"),
            Output("stopping_time", "Time from the touch to the standstill.", "ms", "t_a"),
            Output("peak_deceleration", "Largest deceleration.", "m/s**2", "a_max"),
            Output("mean_deceleration", "Mean deceleration over the stopping distance.", "m/s**2", "a_m"),
            Output("kinetic_energy", "Energy of the moving mass.", "J", "E_k"),
        ),
        formulas=(
            "E_k = m·v²/2",
            "F_max = F + √(F² + c·m·v²), x = F_max/c, f_F = F_max/F",
            "a_max = √(F² + c·m·v²)/m",
            "t_a = √(m/c)·{π/2 + arctan[F/(v·√(c·m))]}",
            "F_m = F + E_k/s_a, a_m = v²/(2·s_a)",
            "v_all = √[F_all·(F_all − 2·F)/(c·m)], or 0 for F_all ≤ 2·F",
        ),
        assumptions=(
            ("The stop is a linear spring and nothing yields."),
            ("The driving force stays the same during the impact."),
        ),
        limitations=(
            ("The peak depends on the stiffness, which is hard to know: work with a low and a high value."),
            ("Even at no speed a push that is applied at once gives twice its force."),
            ("For cushioned ends use mechanical/F-3301."),
        ),
        sources=(SPRING_STOP,),
        related=(
            "mechanical/F-3301",
            "mechanical/F-9104",
            "mechanical/F-3009",
            "mechanical/F-8203",
        ),
        formula=_formula,
    )
)
