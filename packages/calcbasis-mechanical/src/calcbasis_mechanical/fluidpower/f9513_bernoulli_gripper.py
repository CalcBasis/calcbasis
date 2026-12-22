"""mechanical/F-9513 — suction force of a contact-free (Bernoulli) gripper."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._air import GAS_CONSTANT, KELVIN, M_AIR
from ._lines import IOWA_BLASIUS
from ._oil import ATMOSPHERE, positive
from .f9201_pneumatic_valve_flow import T_REF
from .f9509_vacuum_line_loss import AIR_BETA, AIR_S
from .f9512_altitude_pneumatics import ATMOSPHERE_1976

CALC_ID = "mechanical/F-9513"

RADIAL_GAP = Source(
    title="CalcBasis derivation: air flowing outwards in the gap between two discs",
    license_status="own_derivation",
    note="The air slows down on its way out, so its pressure rises towards the edge and lies below that of the atmosphere "
    "further in. Friction in the thin gap works against it. The equation of motion is followed from the edge inwards.",
)
G = 9.80665
STEPS = 100
Flow = tuple[float, float, float]  # force N, pressure at the inlet Pa, velocity there m/s


def _gap_flow(mass_flow, gap, outer, inner, patm, gas, viscosity) -> Flow | None:
    """Follow the pressure from the edge to the inlet; None when the air would reach its limiting speed."""
    flux = mass_flow / (2.0 * math.pi * gap)  # kg/(s·m), equal to ρ·v·r

    def slope(log_r: float, p: float) -> float:
        r = math.exp(log_r)
        velocity = flux * gas / (p * r)
        reynolds = 2.0 * flux * gap / (r * viscosity)
        friction = max(96.0 / reynolds, 0.316 / reynolds**0.25)
        return flux * velocity / r * (1.0 - friction * r / (4.0 * gap)) / (1.0 - velocity**2 / gas)

    p, log_r = patm, math.log(outer)
    step = (math.log(inner) - log_r) / STEPS
    force = 0.0
    for _ in range(STEPS):
        limit = 1.05 * flux * math.sqrt(gas) / math.exp(log_r + step)
        if p <= limit:
            return None
        k1 = slope(log_r, p)
        if p + step / 2.0 * k1 <= limit:
            return None
        k2 = slope(log_r + step / 2.0, p + step / 2.0 * k1)
        if p + step / 2.0 * k2 <= limit:
            return None
        k3 = slope(log_r + step / 2.0, p + step / 2.0 * k2)
        middle = p + step / 2.0 * k3
        if min(middle, p + step * k3) <= limit:
            return None
        k4 = slope(log_r + step, p + step * k3)
        after = p + step / 6.0 * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        middle = (p + after) / 2.0 + step / 8.0 * (k1 - k4)
        parts = (patm - p) * math.exp(2.0 * log_r)
        parts += 4.0 * (patm - middle) * math.exp(2.0 * log_r + step)
        parts += (patm - after) * math.exp(2.0 * (log_r + step))
        force -= 2.0 * math.pi * step / 6.0 * parts
        p, log_r = after, log_r + step
    if p <= 1.05 * flux * math.sqrt(gas) / inner:
        return None
    return force, p, flux * gas / (p * inner)


def _formula(v, ctx):
    patm = v["atmospheric_pressure"] * 1e5
    kelvin = v["air_temperature"] + KELVIN
    gas = GAS_CONSTANT * kelvin / M_AIR  # p/ρ, m²/s²
    viscosity = AIR_BETA * kelvin**1.5 / (kelvin + AIR_S)
    outer, inner = v["outer_diameter"] / 2000.0, v["inner_diameter"] / 2000.0  # m
    mass_flow = v["flow"] / 6e4 * 101325.0 * M_AIR / (GAS_CONSTANT * T_REF)
    jet = mass_flow**2 * gas / (patm * math.pi * inner**2) if v["nozzle"] == "straight" else 0.0  # N

    def at(gap: float) -> Flow | None:
        return _gap_flow(mass_flow, gap, outer, inner, patm, gas, viscosity)

    gap = v["gap"] / 1000.0
    now = at(gap)
    if now is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the air in the gap would have to flow at about the speed of sound. No result is returned.",
            hint="Enter a smaller flow, a wider gap or a larger inner diameter.",
        )
    pull, low, velocity = now
    value = pull - jet

    # narrowest gap that passes the flow, then the gap with the largest force
    small, wide = 0.0, gap
    for _ in range(60):
        middle = (small + wide) / 2.0
        if at(middle) is None:
            small = middle
        else:
            wide = middle
    least = wide

    def net(x: float) -> float:
        state = at(x)
        return -math.inf if state is None else state[0] - jet

    grid = [least * 1.1**i for i in range(80)]
    top = max(range(len(grid)), key=lambda i: net(grid[i]))
    a, z = grid[max(top - 1, 0)], grid[min(top + 1, len(grid) - 1)]
    golden = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(50):
        x1, x2 = z - golden * (z - a), a + golden * (z - a)
        if net(x1) < net(x2):
            a = x1
        else:
            z = x2
    best = (a + z) / 2.0
    out = {
        "suction_force": value,
        "pressure_below_atmosphere": (patm - low) / 100.0,
        "inlet_velocity": velocity,
        "best_gap": 1000.0 * best,
        "largest_force": net(best),
        "reynolds_number": mass_flow / (math.pi * inner * viscosity),
    }
    if value <= 0.0:
        ctx.warn("no_suction", "At this gap the part is pushed away: friction or the jet is stronger than the suction.")
    if v["mass"] is not None:
        weight = v["mass"] * G
        out["safety"] = value / weight
        if net(best) < weight:
            ctx.warn("part_falls", "Even at the best gap the gripper does not hold the weight of the part.")
        elif net(least) < weight:
            a, z = least, best
            for _ in range(60):
                middle = (a + z) / 2.0
                if net(middle) < weight:
                    a = middle
                else:
                    z = middle
            out["hover_gap"] = 1000.0 * (a + z) / 2.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bernoulli gripper: suction force without contact",
        version="1.0.0",
        summary=(
            "Force with which a Bernoulli gripper holds a flat part without touching it, from the air flow, the "
            "gap and the diameters, with the gap of the largest force and the gap at which a part of a given mass "
            "hovers."
        ),
        keywords=(
            "Bernoulli gripper",
            "contact-free gripper force",
            "non-contact suction cup",
            "levitation gripper air flow",
            "radial flow gripper",
            "伯努利吸盘",
            "非接触吸盘",
            "非接触式吸盘 吸力",
            "悬浮吸盘",
            "硅片 无接触 吸取",
        ),
        inputs=(
            positive(
                "outer_diameter", "Outer diameter of the gripper face, or of the part if that is smaller.", "mm", "D"
            ),
            positive("inner_diameter", "Diameter at which the air enters the gap.", "mm", "d"),
            positive("gap", "Gap between gripper and part.", "mm", "h"),
            positive("flow", "Air flow, as free air at 20 °C and 1013 mbar.", "L/min", "Q_N"),
            Param(
                "nozzle",
                "deflected: the air already flows outwards when it enters the gap. straight: the jet hits the part "
                "head-on and pushes it away.",
                kind="choice",
                choices=("deflected", "straight"),
                required=False,
                default="deflected",
                default_reason="usual design of Bernoulli grippers",
            ),
            positive(
                "mass", "Mass of the part, for the safety and the gap at which it hovers.", "kg", "m", required=False
            ),
            Param(
                "air_temperature",
                "Temperature of the air.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="room temperature",
                hard_min=-80.0,
                hard_max=200.0,
            ),
            ATMOSPHERE,
        ),
        checks=(
            Check(
                "ring_is_open",
                "hard",
                "The inner diameter must be smaller than the outer one.",
                lambda v: v["inner_diameter"] < v["outer_diameter"],
                hint="Check that the diameters were not swapped.",
            ),
        ),
        outputs=(
            Output("suction_force", "Force that pulls the part to the gripper.", "N", "F"),
            Output("pressure_below_atmosphere", "Vacuum where the air enters the gap.", "mbar", "Δp_i"),
            Output("inlet_velocity", "Velocity of the air where it enters the gap.", "m/s", "v_i"),
            Output("best_gap", "Gap with the largest force at this flow.", "mm", "h_o"),
            Output("largest_force", "Force at that gap.", "N", "F_max"),
            Output("reynolds_number", "Reynolds number at the inlet of the gap.", "1", "Re_i"),
            Output("safety", "Suction force over the weight of the part.", "1", "S"),
            Output("hover_gap", "Gap at which the part hovers under the gripper.", "mm", "h_s"),
        ),
        formulas=(
            "q_m = Q_N·ρ_N, B = R·T/M, G_r = q_m/(2π·h), v = G_r·B/(p·r)",
            "Re = 2·G_r·h/(r·μ), f = max(96/Re, 0.316/Re^0.25)",
            "dp/dr = (G_r·v/r²)·[1 − f·r/(4·h)]/(1 − v²/B), p(D/2) = p_atm",
            "F = 2π·∫ (p_atm − p)·r dr from d/2 to D/2, less F_J",
            "F_J = 4·q_m²·B/(p_atm·π·d²) for a straight nozzle, else 0",
            "Δp_i = p_atm − p(d/2), v_i = v(d/2), Re_i = Re(d/2)",
            "F_max = max F(h) = F(h_o), F(h_s) = m·g with h_s < h_o",
        ),
        assumptions=(
            ("The part is flat, stiff and as large as the face; the flow is even all around."),
            ("The air keeps its temperature; the friction is that of a flat gap, laminar or turbulent."),
            ("The area inside the inlet diameter is taken at atmospheric pressure."),
        ),
        limitations=(
            (
                "The result is an estimate: the shape of the nozzle and swirl have a strong influence. Test the "
                "gripper with the part."
            ),
            ("There is no force along the face: the part needs stops at its edge."),
            ("Close to the speed of sound no result is given."),
        ),
        sources=(
            RADIAL_GAP,
            IOWA_BLASIUS,
            ATMOSPHERE_1976,
        ),
        related=(
            "mechanical/F-9502",
            "mechanical/F-9504",
            "mechanical/F-9209",
        ),
        formula=_formula,
    )
)
