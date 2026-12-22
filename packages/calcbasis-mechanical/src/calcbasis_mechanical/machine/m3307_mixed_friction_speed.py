"""mechanical/M-3307 — transition speed of a journal bearing from full film to mixed friction."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._film import BORE, CLEARANCE, REYNOLDS, WIDTH, JournalFilm, journal_eccentricity, rp1255, viscosity
from ._strength import need, optional

CALC_ID = "mechanical/M-3307"
TOUCH = Source(
    title="Speed at which the smallest film equals the limit film",
    license_status="own_derivation",
    note="At the transition the eccentricity is 1 − h_lim/c. The film force at this eccentricity goes with speed times "
    "viscosity, so the speed follows directly from the load. With roughness values the limit film is Λ·√(R_q1² + R_q2²).",
)


def _limit(v) -> float:
    rough = [v["roughness_shaft"], v["roughness_bearing"]]
    if v["limit_film"] is not None:
        if any(r is not None for r in rough):
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: both limit_film and a roughness are given.",
                hint="Give the limit film, or the two roughness values.",
            )
        return v["limit_film"]
    need(CALC_ID, v, "the limit film", "roughness_shaft", "roughness_bearing")
    return v["film_ratio"] * math.hypot(*rough) + v["shaft_sag"]


def _formula(v, ctx):
    radius, width, gap = v["diameter"] / 2e3, v["width"] / 1e3, v["radial_clearance"] / 1e6
    eta, load = v["viscosity"] / 1e3, v["load"] * 1e3
    ratio = v["width"] / v["diameter"]
    if not 0.1 <= ratio <= 4.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: width over diameter is {ratio:.3g}.",
            hint="The film solution covers B/D from 0.1 to 4. Common bearings have 0.3 to 1.",
        )
    limit = _limit(v)
    eccentricity = 1.0 - limit / v["radial_clearance"]
    if not 0.005 <= eccentricity <= 0.98:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a limit film of {limit:.3g} µm in a clearance of {v['radial_clearance']:g} µm is not covered.",
            hint="The limit film has to lie between 2 % and 99.5 % of the radial clearance.",
        )
    unit = eta * radius * width * (radius / gap) ** 2
    turn = load / (unit * JournalFilm(eccentricity, ratio).force)
    speed = turn * 30.0 / math.pi
    out = {
        "transition_speed": speed,
        "limit_film_result": limit,
        "transition_eccentricity": eccentricity,
        "surface_speed": turn * radius,
        "mean_pressure": load / (2.0 * radius * width) / 1e6,
    }
    if v["speed"] is not None:
        out["speed_ratio"] = v["speed"] / speed
        # the load that the film carries at the working speed when it has shrunk to the limit
        out["load_at_transition"] = v["load"] * out["speed_ratio"]
        if out["speed_ratio"] >= 1.0:
            work = v["speed"] * math.pi / 30.0
            place = journal_eccentricity(CALC_ID, load / (unit * work), ratio, lambda e: JournalFilm(e, ratio).force)
            out["film_thickness"] = (1.0 - place) * v["radial_clearance"]
        else:
            ctx.warn("mixed_friction", "At the working speed the shaft touches the bearing. It wears and gets hot.")
        if 1.0 <= out["speed_ratio"] < 1.5:
            ctx.warn("close_to_transition", "The working speed is less than 1.5 times the transition speed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Transition speed to mixed friction in a journal bearing",
        version="1.0.0",
        summary="Speed below which the oil film of a plain journal bearing is too thin to part shaft and bearing, from load, viscosity, "
        "clearance and roughness, with the distance of the working speed from it.",
        keywords=(
            "transition speed journal bearing",
            "mixed friction speed",
            "lift-off speed plain bearing",
            "minimum speed hydrodynamic bearing",
            "Stribeck transition",
            "slow running journal bearing",
            "混合摩擦过渡转速",
            "滑动轴承最低转速",
            "离地转速",
            "起浮转速",
            "滑动轴承启动磨损",
        ),
        inputs=(
            positive("load", "Steady radial load on the bearing.", "kN", "F"),
            BORE,
            WIDTH,
            CLEARANCE,
            viscosity(),
            optional("limit_film", "Film at which the surfaces start to touch.", "um", "h_lim"),
            optional(
                "roughness_shaft", "Root mean square roughness of the shaft, instead of the limit film.", "um", "R_q1"
            ),
            optional("roughness_bearing", "Root mean square roughness of the bearing after running in.", "um", "R_q2"),
            Param(
                "film_ratio",
                "Film over combined roughness at the transition.",
                symbol="Λ",
                default=3.0,
                default_reason="usual start of full film lubrication",
                hard_min=1.0,
                hard_max=10.0,
            ),
            Param(
                "shaft_sag",
                "Slant of the shaft over half the width of the bearing, added to the roughness.",
                unit="um",
                symbol="s",
                default=0.0,
                default_reason="shaft parallel to the bore",
                hard_min=0.0,
            ),
            optional("speed", "Working speed.", "rpm", "n"),
        ),
        outputs=(
            Output("transition_speed", "Speed at the transition.", "rpm", "n_tr"),
            Output("limit_film_result", "Film at the transition.", "um", "h_lim,u"),
            Output("transition_eccentricity", "Eccentricity ratio at the transition.", "1", "ε_tr"),
            Output("surface_speed", "Sliding speed at the transition.", "m/s", "u_tr"),
            Output("mean_pressure", "Load over projected area.", "MPa", "p_m"),
            Output("speed_ratio", "Working speed over transition speed.", "1", "n/n_tr"),
            Output("load_at_transition", "Load at which the working speed becomes the transition speed.", "kN", "F_tr"),
            Output("film_thickness", "Smallest film at the working speed.", "um", "h_min"),
        ),
        formulas=(
            "h_lim = Λ·√(R_q1² + R_q2²) + s",
            "ε_tr = 1 − h_lim/c",
            "ω_tr = F/[μ·(D/2)·B·(D/(2·c))²·F*(ε_tr, B/D)], n_tr = 30·ω_tr/π",
            "u_tr = ω_tr·D/2, p_m = F/(B·D), F_tr = F·n/n_tr",
            "F* = film force from the Reynolds equation, as in mechanical/M-3301",
        ),
        assumptions=(
            "Steady load, full round bearing, one viscosity in the whole film.",
            "The viscosity is that at the temperature of the bearing at low speed, which is colder than in full service.",
            "Shaft and bearing stay round; the shaft is parallel to the bore apart from the slant s.",
        ),
        limitations=(
            "At each start and stop the bearing passes through mixed friction. Limit the mean pressure for this, or lift the shaft with "
            "pressure oil.",
            "Running in smooths the surfaces and lowers the transition speed.",
        ),
        sources=(
            TOUCH,
            REYNOLDS,
            rp1255("chapters 10 and 11", "Read for the Reynolds equation of the finite bearing."),
        ),
        related=("mechanical/M-3301", "mechanical/M-3306", "mechanical/M-1417"),
        formula=_formula,
    )
)
