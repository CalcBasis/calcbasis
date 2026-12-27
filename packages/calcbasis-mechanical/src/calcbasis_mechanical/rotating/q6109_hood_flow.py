"""mechanical/Q-6109 — air flow and entry loss of an exhaust hood."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import EPA_DUCTS, circle

CALC_ID = "mechanical/Q-6109"


HOODS = {  # needed sizes, loss factor
    "round_opening": (("distance",), 0.93),
    "flanged_round_opening": (("distance",), 0.50),
    "free_slot": (("distance", "slot_length"), 1.78),
    "slot_with_sides_and_back": (("distance", "slot_length"), 1.78),
    "canopy": (("distance", "source_perimeter"), 0.25),
    "canopy_with_insert": (("distance", "source_perimeter"), 1.0),
    "booth": (("face_area",), 0.25),
}


def _formula(v, ctx):
    kind = v["hood_type"]
    needs, factor = HOODS[kind]
    for name in ("distance", "slot_length", "source_perimeter", "face_area"):
        if (v[name] is None) == (name in needs):
            raise CalcError(
                "missing_input" if name in needs else "invalid_value",
                f"{CALC_ID}: a hood of the type {kind} is sized with {' and '.join(needs)}.",
                hint=f"{'Give' if name in needs else 'Leave out'} {name}.",
            )
    x, u = v["distance"], v["design_velocity"]
    if kind == "booth":
        area = v["face_area"]
    elif kind == "round_opening":
        area = 4.0 * math.pi * x * x
    elif kind == "flanged_round_opening":
        area = 2.0 * math.pi * x * x
    elif kind == "free_slot":
        area = 2.0 * math.pi * x * v["slot_length"]
    elif kind == "slot_with_sides_and_back":
        area = 0.5 * math.pi * x * v["slot_length"]
    else:
        area = 1.4 * v["source_perimeter"] * x
    if v["loss_factor"] is not None:
        factor = v["loss_factor"]
    flow = area * u  # m³/s
    if u < 0.25:
        ctx.warn("drafts", "Drafts in a workshop reach about 0.25 m/s, so a lower velocity captures little.")
    out = {
        "flow": 3600.0 * flow,
        "loss_factor_used": factor,
        "entry_coefficient": 1.0 / math.sqrt(1.0 + factor),
    }
    if v["duct_diameter"] is not None:
        if kind.endswith("round_opening") and x < v["duct_diameter"] / 1000.0:
            ctx.warn(
                "close_source",
                "The source is nearer than one diameter: the opening is no longer a point and the flow is too large.",
            )
        speed = flow / circle(v["duct_diameter"])
        pressure = 0.5 * v["density"] * speed**2
        out |= {
            "duct_velocity": speed,
            "velocity_pressure": pressure,
            "hood_static_pressure": (1.0 + factor) * pressure,
            "entry_loss": factor * pressure,
        }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air flow and entry loss of an exhaust hood",
        version="1.0.1",
        summary="Air flow that a hood needs to capture dust or fumes at a distance from its opening, for plain and flanged openings, slots, canopies and booths, with the static pressure in the duct behind it.",
        keywords=(
            "exhaust hood flow",
            "capture velocity",
            "canopy hood",
            "slot hood",
            "hood entry loss",
            "吸尘罩风量",
            "排风罩",
            "控制风速",
            "伞形罩",
            "罩口阻力",
        ),
        inputs=(
            Param(
                "hood_type",
                "Shape of the hood.",
                kind="choice",
                choices=(
                    "round_opening",
                    "flanged_round_opening",
                    "free_slot",
                    "slot_with_sides_and_back",
                    "canopy",
                    "canopy_with_insert",
                    "booth",
                ),
            ),
            Param(
                "design_velocity",
                "Velocity that the air needs at the source; for a booth the velocity in the open face.",
                unit="m/s",
                symbol="u_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "distance",
                "Distance from the opening to the source. Not for a booth.",
                unit="m",
                symbol="x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slot_length",
                "Length of the slot.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "source_perimeter",
                "Perimeter of the tank or source below a canopy.",
                unit="m",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "face_area",
                "Open area of a booth.",
                unit="m**2",
                symbol="A_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "duct_diameter",
                "Diameter of the duct behind the hood, for the pressure.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1.2,
                default_reason="air at 20 °C and 101.325 kPa",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loss_factor",
                "Loss of the hood over the velocity pressure in the duct, in place of the value in the table.",
                symbol="k_h",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("flow", "Air flow of the hood.", "m**3/h", "Q"),
            Output("loss_factor_used", "Loss of the hood over the velocity pressure in the duct.", "1", "k_h"),
            Output("entry_coefficient", "Coefficient of entry.", "1", "C_e"),
            Output("duct_velocity", "Velocity in the duct.", "m/s", "u_t"),
            Output("velocity_pressure", "Velocity pressure in the duct.", "Pa", "p_v"),
            Output("hood_static_pressure", "Static pressure in the duct behind the hood, below the room.", "Pa", "p_h"),
            Output("entry_loss", "Total pressure lost at the hood.", "Pa", "Δp_h"),
        ),
        formulas=(
            "opening: Q = 4·π·x²·u_c, with flange Q = 2·π·x²·u_c",
            "slot: Q = 2·π·x·L·u_c, with sides and back Q = 0.5·π·x·L·u_c",
            "canopy: Q = 1.4·P·x·u_c, booth: Q = A_h·u_c",
            "Δp_h = k_h·p_v, p_h = (1 + k_h)·p_v, C_e = 1/√(1 + k_h)",
        ),
        assumptions=(
            "The air of the room is still and flows freely to the hood.",
            "Loss factors hold for round ducts and a taper of 45 degrees.",
        ),
        limitations=(
            "The surface around the source counts in full. A large duct takes a part of it away, so the flow is then a little too high, which is safe.",
            "Hot sources drive their own plume, which can carry more air than the hood takes here.",
            "Cross drafts, moving parts and toxic substances need more flow; follow the rules for the workplace.",
        ),
        sources=(EPA_DUCTS,),
        related=(
            "mechanical/Q-6110",
            "mechanical/Q-6104",
            "mechanical/Q-6105",
        ),
        formula=_formula,
    )
)
