"""mechanical/M-2316 — torque through a square, hexagon, two-flat or D-shaped shaft end."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-2316"
FACES = {"d_shape": 1, "two_flats": 2, "square": 4, "hexagon": 6}
FLATS = Source(
    title="Flat faces that turn a hub",
    license_status="own_derivation",
    note="When the shaft turns a little in the hub, each flat presses only with its leading half, and the pressure grows in a line from "
    "zero in the middle to its largest value at the edge. Over the face width w and the length L this gives the force p·w·L/4 at the lever w/3, "
    "so each face carries p·w²·L/12.",
)


def _face(shape: str, flats: float, across: float | None) -> float:
    count = FACES[shape]
    if count > 2:
        full = flats * math.tan(math.pi / count)
        corner = flats / math.cos(math.pi / count)
        if across is None or across >= corner * (1.0 - 1e-12):
            return full
    elif across is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: corner_diameter is needed for this shape.",
            hint="Give the diameter of the round shaft that the flats are cut into.",
        )
    half = flats / 2.0 if count > 1 else flats - across / 2.0  # from the axis to the flat
    if across / 2.0 <= half or half < 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a round shaft of {across:g} mm has no flats at {flats:g} mm.",
            hint="width_across has to be below corner_diameter; for a D shape it is measured from the flat to the round side and is more than half.",
        )
    return math.sqrt(across**2 - 4.0 * half**2)


def _formula(v, ctx):
    count = FACES[v["shape"]]
    width = _face(v["shape"], v["width_across"], v["corner_diameter"])
    torque, length = v["torque"] * 1e3, v["length"]
    limit = v["allowable_pressure"]
    if length is None and limit is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: neither length nor allowable_pressure is given.",
            hint="Give the length for the pressure, the allowable pressure for the length, or both for a check.",
        )
    unit = count * width**2 / 12.0  # torque per pressure and length
    out = {"face_width": width}
    if limit is not None:
        out["needed_length"] = torque / (unit * limit)
    used = out["needed_length"] if length is None else length
    out["edge_pressure"] = torque / (unit * used)
    out["face_force"] = torque / (count * width / 3.0) / 1e3
    if limit is not None:
        out["torque_capacity"] = unit * used * limit / 1e3
        out["utilization"] = 100.0 * out["edge_pressure"] / limit
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "pressure_too_high", "The edges of the flats are pressed too hard. Use a longer or a larger profile."
            )
    if count == 1:
        out["shaft_side_force"] = out["face_force"]
        ctx.warn("side_force", "A single flat pushes the shaft sideways against the bore with the force of the face.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Square, hexagon, two-flat and D-shaped shaft ends: torque and pressure",
        version="1.0.0",
        summary="Edge pressure on the flats of a square, hexagonal, double-flat or D-shaped shaft end, the torque it carries and the length it needs.",
        keywords=(
            "square shaft torque",
            "hexagon shaft",
            "d-shaped shaft",
            "double d shaft",
            "shaft with flats",
            "valve stem square",
            "方轴",
            "扁轴",
            "D 形轴",
            "六角轴",
            "型面连接",
            "方榫",
            "传扭",
        ),
        inputs=(
            Param("shape", "Shape of the shaft end.", kind="choice", symbol="shape", choices=tuple(FACES)),
            positive("torque", "Torque.", "N*m", "T"),
            positive(
                "width_across",
                "Width across the flats. For a D shape: from the flat to the round side opposite.",
                "mm",
                "s",
            ),
            optional(
                "corner_diameter",
                "Diameter over the corners if they are turned off. For two flats and a D shape: diameter of the round shaft.",
                "mm",
                "e",
            ),
            optional("length", "Length over which shaft and hub touch.", "mm", "L"),
            optional("allowable_pressure", "Allowable pressure of the weaker part.", "MPa", "p_zul"),
        ),
        outputs=(
            Output("edge_pressure", "Largest pressure, at the edge of a flat.", "MPa", "p"),
            Output("torque_capacity", "Torque at the allowable pressure.", "N*m", "T_zul"),
            Output("needed_length", "Length for the allowable pressure.", "mm", "L_req"),
            Output("utilization", "Pressure over allowable pressure.", "percent", "U"),
            Output("face_width", "Width of a flat.", "mm", "w"),
            Output("face_force", "Force of each flat.", "kN", "N_f"),
            Output("shaft_side_force", "Side force of a single flat on the bore.", "kN", "F_s"),
        ),
        formulas=(
            "square and hexagon: w = s·tan(π/n), n = number of flats",
            "turned corners and two flats: w = √(e² − s²)",
            "D shape: w = √(e² − (2·s − e)²)",
            "p = 12·T/(n·w²·L), T_zul = n·w²·L·p_zul/12",
            "L_req = 12·T/(n·w²·p_zul), N_f = 3·T/(n·w), F_s = N_f for a D shape",
        ),
        assumptions=(
            "The hub fits with a small clearance and all flats press equally.",
            "The pressure is the same along the length and friction is left out.",
        ),
        limitations=(
            "Long profiles press harder at the side where the torque comes in; do not count on more than about one and a half widths.",
            "The torsion stress of the shaft is in mechanical/M-1502. Sharp corners in the hub are notches.",
        ),
        sources=(FLATS,),
        related=("mechanical/M-1502", "mechanical/M-2205", "mechanical/M-2307"),
        formula=_formula,
    )
)
