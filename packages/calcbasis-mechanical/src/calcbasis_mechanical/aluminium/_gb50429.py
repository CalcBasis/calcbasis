"""Shared parts of the aluminium calculations to GB 50429-2007. The tables below were read from the formula and table
images of a public online copy of the code."""

from __future__ import annotations

from calcbasis import CalcError, Param, Source

# Column and beam curves, plate and tube limits are shared with the beam-column check, so that both stay the same.
from ..steel.g7407_gb_aluminium_member import (  # noqa: F401  (re-exported)
    BEAM,
    COLUMN,
    INTERNAL,
    OUTSTAND,
    TUBE,
    perry,
    weld_factor,
)

YOUNG, SHEAR, POISSON = 70000.0, 27000.0, 0.3  # table 4.3.7, MPa
GAMMA, GAMMA_LOCAL = 1.2, 1.3  # 4.3.2
EPS = 1.0e-9

GB_NOTE = (
    "GB 50429-2007 is the first edition of the code. Check whether a newer edition applies to your project, and use "
    "the strengths of your own material certificate or of tables 4.3.4 to 4.3.6."
)


def gb50429(section: str, note: str) -> Source:
    return Source(
        title="GB 50429-2007, Code for design of aluminium structures (铝合金结构设计规范)",
        publisher="Ministry of Construction of the PRC",
        license_status="method_cited",
        section=section,
        note=note
        + " Method cited; text not reproduced. Read from a public online copy with the formula images on 2026-12-23.",
    )


def positive(name, description, unit, symbol, **extra) -> Param:
    return Param(name, description, unit=unit, symbol=symbol, **{"hard_min": 0.0, "hard_min_exclusive": True, **extra})


def load(name, description, unit, symbol, **extra) -> Param:
    return Param(name, description, unit=unit, symbol=symbol, hard_min=0.0, **extra)


def choice(name, description, *choices, **extra) -> Param:
    return Param(name, description, kind="choice", choices=choices, **extra)


HARDENING = choice(
    "hardening", "Weak hardening for alloys in temper T6, strong for all other tempers.", "weak", "strong"
)
PROOF = positive("proof_strength", "0.2 % proof strength, characteristic value.", "MPa", "f_02")
STRENGTH = positive("design_strength", "Design strength of the alloy, such as f_02/1.2.", "MPa", "f")
HAZ_FACTOR = positive(
    "haz_factor", "Strength factor of the heat-affected zone, table 3.3.1 (A-1201).", "1", "ρ_haz", hard_max=1.0
)

BOLTED = (
    choice(
        "connection",
        "friction for high-strength bolts that carry by friction, otherwise other.",
        "other",
        "friction",
        default="other",
        default_reason="The whole force passes the net section.",
    ),
    positive("bolt_count", "Bolts at one end of the member, friction type.", "1", "n", whole=True, required=False),
    positive("row_bolts", "Bolts in the first row, friction type.", "1", "n_1", whole=True, required=False),
)


def need(v, name, why, hint=None):
    if v[name] is None:
        raise CalcError("missing_input", f"{why} needs {name}.", hint=hint or f"Enter {name}.")
    return v[name]


def bad(message, hint):
    return CalcError("invalid_value", message, hint=hint)


def outside(calc_id, message, hint):
    return CalcError("out_of_scope", f"{calc_id}: {message} No result is returned.", hint=hint)


def check_strength(v, calc_id):
    """The design strength may not be above the proof strength."""
    if v["design_strength"] > v["proof_strength"] * (1.0 + EPS):
        raise bad(
            f"{calc_id}: the design strength is above the 0.2 % proof strength.",
            "The design strength is the proof strength divided by 1.2.",
        )


def passes(ctx, use, what):
    if use > 1.0 + EPS:
        ctx.warn("limit_exceeded", f"{what} does not pass: utilization {use:.2f}.")
