"""mechanical/M-7111 — electromagnetic clutch or brake: pull of the coil, torque and switching time."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-7111"
MU_0 = 4e-7 * math.pi
MAGNET = Source(
    title="Pull of a pot magnet with two ring poles",
    license_status="own_derivation",
    note="The ampere turns drive the flux through both gaps in a row; the iron takes a share that is given as a longer gap. Each pole pulls with Φ²/(2·μ_0·A). The flux cannot grow beyond the saturation of the "
    "smaller pole or of the core.",
)
SWITCHING = Source(
    title="Growth of the current in a coil",
    license_status="own_derivation",
    note="The current follows i = I·(1 − e^(−t/τ)) with the time constant τ = L/R, L = N·Φ/I at the open gap. The armature starts to move when the pull passes the return spring.",
)


def _formula(v, ctx):
    d1, d2, d3, d4 = v["inner_pole_inside"], v["inner_pole_outside"], v["outer_pole_inside"], v["outer_pole_outside"]
    if not d1 < d2 < d3 < d4:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pole diameters do not get larger from the inside to the outside.",
            hint="Give inner_pole_inside < inner_pole_outside < outer_pole_inside < outer_pole_outside.",
        )
    inner, outer = math.pi / 4e6 * (d2**2 - d1**2), math.pi / 4e6 * (d4**2 - d3**2)  # m²
    drive = v["coil_turns"] * v["current"]
    top = v["saturation"] * min(inner, outer)

    def flux(gap: float, turns: float = drive) -> float:
        way = (gap + v["iron_gap"]) / 1e3
        return MU_0 * turns / (way * (1.0 / inner + 1.0 / outer))

    def pull(phi: float) -> tuple[float, float]:
        return phi**2 / (2.0 * MU_0 * inner), phi**2 / (2.0 * MU_0 * outer)

    closed, opened = min(flux(v["closed_gap"]), top), min(flux(v["open_gap"]), top)
    if v["open_gap"] <= v["closed_gap"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the open gap is not larger than the closed one.",
            hint="open_gap is that of the released clutch, closed_gap what remains between the iron faces when it holds.",
        )
    in_closed, out_closed = pull(closed)
    hold, start = in_closed + out_closed, sum(pull(opened))
    spring = v["spring_force"]
    out = {
        "holding_force": hold,
        "starting_pull": start,
        "ampere_turns": drive,
        "flux_density_inner": closed / inner,
        "flux_density_outer": closed / outer,
        "start_flux_density": opened / min(inner, outer),
    }
    if spring > 0.0:
        out["pull_reserve"] = start / spring
    if start <= spring:
        ctx.warn(
            "does_not_pull_in",
            "The coil cannot overcome the return spring at the open gap. Take a smaller gap or more ampere turns.",
        )

    def middle(a: float, b: float) -> float:
        return (b**3 - a**3) / (b**2 - a**2) / 3.0  # friction radius of a ring with even pressure

    net = max(hold - v["closed_spring_force"], 0.0)
    if v["friction_inside"] is not None or v["friction_outside"] is not None:
        need(CALC_ID, v, "a separate friction ring", "friction_inside", "friction_outside")
        if v["friction_inside"] >= v["friction_outside"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the friction ring is not wider outside than inside.",
                hint="Give friction_inside < friction_outside.",
            )
        radius = middle(v["friction_inside"], v["friction_outside"])
    else:
        radius = (in_closed * middle(d1, d2) + out_closed * middle(d3, d4)) / hold
    torque = v["friction_coefficient"] * net * radius * v["friction_faces"] / 1e3
    out["friction_radius"], out["torque"] = radius, torque
    if v["required_torque"] is not None:
        out["torque_safety"] = torque / v["required_torque"]
        if out["torque_safety"] < 1.0:
            ctx.warn("clutch_slips", "The clutch slips at the needed torque.")
    if closed >= top * (1.0 - 1e-12):
        ctx.warn("saturated", "The iron is saturated in the closed clutch. More current brings no more force.")
    if v["voltage"] is not None:
        resistance = v["voltage"] / v["current"]
        inductance = v["coil_turns"] * flux(v["open_gap"]) / v["current"]
        tau = inductance / resistance
        out.update(
            coil_power=v["voltage"] * v["current"],
            resistance=resistance,
            inductance=1e3 * inductance,
            time_constant=1e3 * tau,
        )
        if spring > 0.0 and start > spring:
            share = math.sqrt(
                spring / sum(pull(flux(v["open_gap"])))
            )  # current at the start of the motion over final current
            out["response_time"] = -1e3 * tau * math.log(1.0 - share)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Electromagnetic clutch: pull, torque and response time",
        version="1.0.1",
        summary="Magnetic pull of an electromagnetic clutch or brake from ampere turns, gap and pole rings, its torque, the reserve against the return spring and the response time.",
        keywords=(
            "electromagnetic clutch",
            "electromagnetic brake",
            "magnet coil pull force",
            "pot magnet holding force",
            "ampere turns clutch",
            "clutch response time",
            "电磁离合器",
            "电磁制动器",
            "电磁吸力",
            "线圈安匝数",
            "衔铁吸合时间",
        ),
        inputs=(
            Param("coil_turns", "Turns of the coil.", symbol="N", whole=True, required=True, hard_min=1),
            positive("current", "Current in the warm coil.", "A", "I"),
            optional("voltage", "Voltage at the coil, for power and response time.", "V", "U"),
            positive("inner_pole_inside", "Inner diameter of the inner pole.", "mm", "d_1"),
            positive("inner_pole_outside", "Outer diameter of the inner pole.", "mm", "d_2"),
            positive("outer_pole_inside", "Inner diameter of the outer pole.", "mm", "d_3"),
            positive("outer_pole_outside", "Outer diameter of the outer pole.", "mm", "d_4"),
            positive("open_gap", "Gap of the released clutch at each pole.", "mm", "g_0"),
            Param(
                "closed_gap",
                "Gap that remains at each pole when the clutch holds.",
                unit="mm",
                symbol="g_c",
                default=0.05,
                default_reason="faces that touch with their roughness",
                hard_min=0.0,
            ),
            Param(
                "iron_gap",
                "Longer gap at each pole that stands for the iron.",
                unit="mm",
                symbol="g_i",
                default=0.05,
                default_reason="mild steel below saturation",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "saturation",
                "Largest flux density of the iron.",
                unit="T",
                symbol="B_s",
                default=1.6,
                default_reason="mild steel",
                hard_min=0.1,
                hard_max=2.4,
            ),
            Param(
                "spring_force",
                "Force of the return spring at the open gap.",
                unit="N",
                symbol="F_s",
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "closed_spring_force",
                "Force of the return spring when the clutch holds.",
                unit="N",
                symbol="F_sc",
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "friction_coefficient",
                "Friction coefficient of the faces.",
                symbol="μ",
                default=0.15,
                default_reason="steel on steel, dry",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "friction_faces",
                "Friction faces that the same force presses.",
                symbol="z",
                whole=True,
                default=1,
                default_reason="single face",
                hard_min=1,
                hard_max=60,
            ),
            optional(
                "friction_inside", "Inner diameter of a separate friction ring. Left out, the poles rub.", "mm", "d_i"
            ),
            optional("friction_outside", "Outer diameter of this ring.", "mm", "d_a"),
            optional("required_torque", "Torque to be carried.", "N*m", "T_req"),
        ),
        outputs=(
            Output("holding_force", "Pull of the closed clutch.", "N", "F_c"),
            Output("starting_pull", "Pull at the open gap.", "N", "F_o"),
            Output("pull_reserve", "Pull at the open gap over the spring force.", "1", "S_p"),
            Output("torque", "Torque at which the clutch slips.", "N*m", "T"),
            Output("torque_safety", "This torque over the needed one.", "1", "S_T"),
            Output("friction_radius", "Mean friction radius.", "mm", "r_m"),
            Output("ampere_turns", "Ampere turns.", "A", "Θ"),
            Output("flux_density_inner", "Flux density at the inner pole, closed.", "T", "B_i"),
            Output("flux_density_outer", "Flux density at the outer pole, closed.", "T", "B_a"),
            Output("start_flux_density", "Flux density at the smaller pole, open.", "T", "B_o"),
            Output("coil_power", "Heat of the coil.", "W", "P"),
            Output("resistance", "Resistance of the coil.", "ohm", "R"),
            Output("inductance", "Inductance at the open gap, before the iron saturates.", "mH", "L"),
            Output("time_constant", "Time constant of the current, before the iron saturates.", "ms", "τ"),
            Output("response_time", "Time until the armature starts to move.", "ms", "t_1"),
        ),
        formulas=(
            "A_i = π/4·(d_2² − d_1²), A_a = π/4·(d_4² − d_3²), Θ = N·I",
            "Φ(g) = min{μ_0·Θ/[(g + g_i)·(1/A_i + 1/A_a)], B_s·min(A_i, A_a)}",
            "F(g) = Φ²/(2·μ_0)·(1/A_i + 1/A_a), F_c = F(g_c), F_o = F(g_0)",
            "T = μ·z·(F_c − F_sc)·r_m, r_m = (d_a³ − d_i³)/[3·(d_a² − d_i²)] for each ring",
            "R = U/I, L = N·Φ_0/I with Φ_0 = Φ(g_0) without saturation, τ = L/R, P = U·I",
            "t_1 = −τ·ln[1 − √(F_s/F_o')] with F_o' = F(g_0) without saturation",
        ),
        assumptions=(
            "The whole flux crosses both gaps; none leaks past them.",
            "The pressure is even on each pole ring.",
            "The coil sits still, and eddy currents in the solid iron are left out.",
        ),
        limitations=(
            "Part of the flux leaks past open gaps, more so with a large gap. Use a safety factor or measure.",
            "Eddy currents make the response slower. The time for the way of the armature and for the slip comes on top.",
            "The current falls as the coil gets warm. Use the value of the warm coil.",
        ),
        sources=(MAGNET, SWITCHING),
        related=("mechanical/M-7101", "mechanical/M-7104", "mechanical/M-7208"),
        formula=_formula,
    )
)
