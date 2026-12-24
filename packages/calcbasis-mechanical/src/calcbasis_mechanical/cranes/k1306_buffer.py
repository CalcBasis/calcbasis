"""mechanical/K-1306 — buffer force, stroke and energy of a crane or trolley."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-1306"
IS3177 = Source(
    title="IS 3177:2020, Electric overhead travelling crane and gantry crane for all applications: Code of practice (third revision)",
    publisher="Bureau of Indian Standards",
    license_status="method_cited",
    year=2020,
    section="13.2, 13.3, 13.5",
    url="https://archive.org/details/gov.in.is.3177.2020",
    note="Half of the rated speed at contact and a deceleration of at most 5 m/s² against an end stop; 70 % for two cranes that meet, or the full speed of one of them if that gives more energy.",
)


def _formula(v, ctx):
    mass = v["moving_mass"] * 1000.0
    speed = v["rated_speed"] * v["speed_factor"]
    number = v["buffers"]
    fill = v["shape_factor"]
    force = v["driving_force"] * 1000.0  # N, on the whole crane
    limit = v["allowed_deceleration"]
    if v["stroke"] is not None and v["stiffness"] is not None:
        raise CalcError("invalid_value", f"{CALC_ID}: give stroke or stiffness, not both.", hint="Leave one empty.")
    kinetic = 0.5 * mass * speed**2
    # peak force on all buffers at the allowed deceleration: F - T = m a
    allowed_force = mass * limit + force
    if fill * allowed_force <= force:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the drive is stronger than the buffer force that the deceleration allows.",
            hint="Switch the drive off before contact, or check driving_force.",
        )
    least = kinetic / (fill * allowed_force - force)
    if v["stiffness"] is not None:
        if abs(fill - 0.5) > 1e-9:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a buffer with a stiffness is a spring, so shape_factor is 0.5.",
                hint="Leave shape_factor empty.",
            )
        spring = number * v["stiffness"] * 1000.0  # N/m
        stroke = (force + math.sqrt(force**2 + 2.0 * spring * kinetic)) / spring
    else:
        stroke = v["stroke"] if v["stroke"] is not None else least
    energy = kinetic + force * stroke
    total = energy / (fill * stroke)
    slowing = (total - force) / mass
    if slowing > limit * (1.0 + 1e-9):
        ctx.warn("hard_stop", f"The deceleration of {slowing:.3g} m/s² is above the limit of {limit:.3g} m/s².")
    return {
        "buffer_force": total / number / 1000.0,
        "total_force": total / 1000.0,
        "stroke_used": stroke,
        "least_stroke": least,
        "energy_per_buffer": energy / number / 1000.0,
        "kinetic_energy": kinetic / 1000.0,
        "contact_speed": speed,
        "deceleration": slowing,
        "utilization": 100.0 * slowing / limit,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Buffer force, stroke and energy of cranes and trolleys",
        version="1.1.0",
        summary="Energy that the end buffers of a crane or trolley take, the smallest stroke for a limit on the deceleration, and the buffer force, for spring, rubber and hydraulic buffers.",
        keywords=(
            "crane buffer force",
            "crane end stop impact",
            "buffer stroke energy",
            "trolley bumper",
            "end truck bumper energy",
            "起重机缓冲器",
            "缓冲碰撞力",
            "缓冲行程",
        ),
        inputs=(
            positive("moving_mass", "Mass that the buffers stop.", "t", "m"),
            positive("rated_speed", "Rated travel speed.", "m/s", "v_r", hard_max=20.0),
            Param(
                "speed_factor",
                "Speed at contact over rated speed: 0.5 against an end stop, 0.7 if the customer asks for it.",
                symbol="f_v",
                default=0.5,
                default_reason="IS 3177, 13.2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "buffers",
                "Buffers that hit at the same time.",
                symbol="n",
                default=2,
                default_reason="one buffer on each rail",
                hard_min=1,
                hard_max=20,
                whole=True,
            ),
            positive(
                "stroke", "Stroke that the buffer uses. Empty: the smallest allowed stroke.", "m", "s", required=False
            ),
            positive(
                "stiffness", "Stiffness of one spring buffer, instead of the stroke.", "kN/m", "c", required=False
            ),
            Param(
                "shape_factor",
                "Mean over largest buffer force: 0.5 for a spring, near 1 for a hydraulic buffer.",
                symbol="ξ",
                default=0.5,
                default_reason="linear spring",
                hard_min=0.1,
                hard_max=1.0,
            ),
            optional_zero(
                "driving_force", "Force of a drive or wind that still pushes.", "kN", "T", "drive is switched off"
            ),
            positive(
                "allowed_deceleration",
                "Largest deceleration.",
                "m/s**2",
                "a_all",
                required=False,
                default=5.0,
                default_reason="IS 3177, 13.2",
            ),
        ),
        outputs=(
            Output("buffer_force", "Largest force of one buffer.", "kN", "F"),
            Output("total_force", "Largest force of all buffers.", "kN", "F_t"),
            Output("stroke_used", "Stroke for these results.", "m", "s_u"),
            Output("least_stroke", "Smallest stroke for the allowed deceleration.", "m", "s_min"),
            Output("energy_per_buffer", "Energy that one buffer takes.", "kJ", "E_1"),
            Output("kinetic_energy", "Energy of the moving mass.", "kJ", "E_k"),
            Output("contact_speed", "Speed at contact.", "m/s", "v"),
            Output("deceleration", "Largest deceleration.", "m/s**2", "a"),
            Output("utilization", "Largest over allowed deceleration.", "percent", "η"),
        ),
        formulas=(
            "v = f_v·v_r, E_k = m·v²/2",
            "s_min = E_k/(ξ·(m·a_all + T) − T)",
            "s_u = s, or s_min, or for a spring (T + √(T² + 2·n·c·E_k))/(n·c)",
            "E_1 = (E_k + T·s_u)/n, F_t = n·E_1/(ξ·s_u), F = F_t/n",
            "a = (F_t − T)/m, η = a/a_all",
        ),
        assumptions=(
            "The crane is rigid, all buffers hit together and share the force equally.",
            "The end stop does not move.",
        ),
        limitations=(
            "A load that can swing on its ropes is not stopped by the buffer, so leave it out of the mass. Count it when a rigid mast guides it.",
            "The structure and the end stop see more than this force, because the crane vibrates. Design codes add a factor.",
            "When the trolley stands near one rail, the buffer on that side takes more than half. Check it with buffers = 1 and its share of the mass.",
            "Two cranes or trolleys on one track can meet. Their buffers must then take the energy of both at 70 % of the rated speed, or of either one at full speed, whichever is more (IS 3177, 13.3). This calculation covers one crane against a fixed stop.",
            "Rubber and hydraulic buffers get harder with speed. Take the shape factor from the maker.",
        ),
        sources=(STATICS, IS3177),
        related=("mechanical/K-3305", "mechanical/K-7101"),
        formula=_formula,
    )
)
