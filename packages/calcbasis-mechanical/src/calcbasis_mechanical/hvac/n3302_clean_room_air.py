"""mechanical/N-3302 — air of a clean room."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own, scope_error, share

CALC_ID = "mechanical/N-3302"


def _formula(v, ctx):
    area = v["floor_area"]
    volume = area * v["room_height"]
    if v["flow"] == "unidirectional":
        if v["velocity"] is None:
            raise missing(CALC_ID, "unidirectional flow needs its velocity.", "Give velocity.")
        flow = 3600.0 * v["velocity"] * (v["face_area"] or area)
        return {"air_changes": flow / volume, "supply_flow": flow, "fresh_flow": v["fresh_share"] * flow}
    allowed = v["allowed"]
    if allowed is None:
        raise missing(CALC_ID, "mixed flow needs the allowed number of particles.", "Give allowed.")
    source = (v["persons"] * v["person_emission"] + v["surface_emission"] * area) / volume
    if source <= 0.0:
        raise missing(CALC_ID, "no source of particles is given.", "Give the particles of persons or surfaces.")
    passed = (1.0 - v["final_efficiency"]) * (1.0 - v["prefilter_efficiency"])
    x = v["fresh_share"]
    supplied = passed * (x * v["outdoor_particles"] + (1.0 - x) * allowed)
    if supplied >= allowed:
        raise scope_error(CALC_ID, "the supply air is not cleaner than the room may be.", "Use better filters.")
    changes = 60.0 * v["unevenness"] * source / (allowed - supplied)
    if changes > 100.0:
        ctx.warn("many_changes", "More than 100 air changes per hour: compare with unidirectional flow.")
    return {
        "air_changes": changes,
        "supply_flow": changes * volume,
        "fresh_flow": x * changes * volume,
        "supply_particles": supplied,
        "generation": source,
        "recovery_time": 60.0 * math.log(100.0) / changes,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Clean room: air changes from the particle balance, and unidirectional flow",
        version="1.0.0",
        summary=(
            "Supply air of a clean room with mixed flow, from the particles that persons and surfaces set free, "
            "the filters and the outdoor air; the time to recover after a disturbance; or the flow of a room with "
            "unidirectional flow from its velocity."
        ),
        keywords=(
            "clean room air changes",
            "particle balance clean room",
            "non-unidirectional flow",
            "unidirectional flow clean room",
            "recovery time clean room",
            "HEPA filter supply",
            "洁净室换气次数",
            "非单向流",
            "单向流洁净室送风量",
            "自净时间",
            "粒子平衡",
        ),
        inputs=(
            Param(
                "flow",
                "mixed: supply through filters in the ceiling, air mixes in the room. unidirectional: air moves through the room like a piston.",
                kind="choice",
                choices=("mixed", "unidirectional"),
                default="mixed",
                default_reason="rooms of ISO class 6 and higher numbers",
            ),
            Param(
                "floor_area",
                "Floor area of the clean room.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "room_height",
                "Height of the clean room.",
                unit="m",
                symbol="H_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "velocity",
                "Mean velocity of unidirectional flow.",
                unit="m/s",
                symbol="v_u",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "face_area",
                "Area through which unidirectional air is supplied; the floor area if left out.",
                unit="m**2",
                symbol="A_u",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "allowed",
                "Particles allowed in the air during work, of the size of the class.",
                unit="1/m**3",
                symbol="N_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "persons",
                "Number of persons.",
                unit="1",
                symbol="n_p",
                hard_min=0.0,
                default=0.0,
                default_reason="room at rest",
            ),
            Param(
                "person_emission",
                "Particles of this size that one person sets free.",
                unit="1/min",
                symbol="g_p",
                hard_min=0.0,
                default=0.0,
                default_reason="no persons",
            ),
            Param(
                "surface_emission",
                "Particles of this size that one square metre of floor area sets free, with the equipment.",
                unit="1/(m**2*min)",
                symbol="g_s",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            share(
                "fresh_share",
                "Share of fresh air in the supply air.",
                "x_o",
                default=0.2,
                default_reason="example value; take that of your room",
            ),
            Param(
                "outdoor_particles",
                "Particles of this size in the fresh air.",
                unit="1/m**3",
                symbol="N_o",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            share(
                "prefilter_efficiency",
                "Efficiency of the filters before the last one, for this size.",
                "η_v",
                default=0.0,
                default_reason="no filter",
            ),
            share(
                "final_efficiency",
                "Efficiency of the last filter, for this size.",
                "η_h",
                default=0.9995,
                default_reason="filter of 99.95 %",
            ),
            Param(
                "unevenness",
                "Factor for uneven mixing: 1 for perfect mixing, more when persons stand in zones with less air.",
                symbol="ψ",
                hard_min=0.3,
                hard_max=5.0,
                default=1.0,
                default_reason="perfect mixing",
            ),
        ),
        outputs=(
            Output("air_changes", "Air changes per hour.", "1/h", "n_a"),
            Output("supply_flow", "Supply air.", "m**3/h", "L_s"),
            Output("fresh_flow", "Fresh air in it.", "m**3/h", "L_f"),
            Output("supply_particles", "Particles in the supply air.", "1/m**3", "N_s"),
            Output("generation", "Particles set free in the room per volume and time.", "1/(m**3*min)", "G_v"),
            Output("recovery_time", "Time in which the particles fall to a hundredth without sources.", "min", "t_100"),
        ),
        formulas=(
            "G_v = (n_p·g_p + g_s·A_f)/(A_f·H_r)",
            "N_s = (1 − η_h)·(1 − η_v)·[x_o·N_o + (1 − x_o)·N_a]",
            "n_a = 60·ψ·G_v/(N_a − N_s)",
            "L_s = n_a·A_f·H_r (mixed)",
            "L_s = 3600·v_u·A_u, n_a = L_s/(A_f·H_r) (unidirectional)",
            "L_f = x_o·L_s, t_100 = 60·ln(100)/n_a",
        ),
        assumptions=(
            "Mixed flow: steady state, one concentration in the room, no particles settle.",
            "The return air has the concentration of the room.",
        ),
        limitations=(
            (
                "The particles of persons depend on clothing and movement and differ by a factor of ten. Take data "
                "for your clothing system."
            ),
            "Codes give least air changes for each class. The larger value counts.",
            "Fresh air must also cover the persons, the exhaust and the overpressure, see mechanical/N-1201.",
            "The recovery time holds for mixed flow only.",
        ),
        sources=(
            own(
                "Particle balance of a clean room",
                "Conservation of the number of particles in a mixed room with filtered fresh and return air.",
            ),
        ),
        related=(
            "mechanical/N-1204",
            "mechanical/N-5110",
            "mechanical/N-1201",
        ),
        formula=_formula,
    )
)
