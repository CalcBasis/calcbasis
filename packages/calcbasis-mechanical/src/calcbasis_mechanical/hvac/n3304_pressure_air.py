"""mechanical/N-3304 — air flow for room pressure of clean rooms."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50073, missing, scope_error

CALC_ID = "mechanical/N-3304"


def _formula(v, ctx):
    pressure, out = v["pressure"], {}
    least = 10.0 if v["neighbour"] == "outdoors" else 5.0
    out["least_pressure"] = least
    if pressure < least:
        ctx.warn("pressure_too_low", f"The code asks for at least {least:.0f} Pa here.")
    if pressure > 50.0:
        ctx.warn("doors", "Above 50 Pa doors are hard to open.")
    if (v["air_changes"] is not None) and v["room_volume"] is None:
        raise missing(CALC_ID, "the air changes need the volume of the room.", "Give room_volume.")
    if v["air_changes"] is not None:
        changes = v["air_changes"]
        out["change_flow"] = changes * v["room_volume"]
        usual = {5.0: (1.0, 2.0), 10.0: (2.0, 4.0)}.get(pressure)
        if usual and not usual[0] <= changes <= usual[1]:
            ctx.warn(
                "unusual_changes", f"At {pressure:.0f} Pa {usual[0]:.0f} to {usual[1]:.0f} changes per hour are usual."
            )
    if v["gaps"]:
        out["gap_flow"] = v["safety"] * sum(g["length"] * g["leakage"] for g in v["gaps"])
        if out["gap_flow"] <= 0.0:
            raise scope_error(CALC_ID, "the gaps let no air through.", "Give length and leakage of the gaps.")
    flow = out.get("gap_flow", out.get("change_flow"))
    if flow is None:
        raise missing(CALC_ID, "there is no way to find the air flow.", "Give gaps, or room_volume and air_changes.")
    out["pressure_flow"] = flow
    out["fresh_flow"] = flow + v["exhaust"]
    if v["room_volume"] is not None:
        out["equivalent_changes"] = flow / v["room_volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Clean room: air flow that keeps the room under pressure (GB 50073-2013)",
        version="1.0.0",
        summary=(
            "Air flow that a clean room must get above its exhaust to stay under pressure, by the gaps of doors "
            "and windows and by air changes after GB 50073-2013, with the check of the pressure steps."
        ),
        keywords=(
            "clean room pressurization",
            "positive pressure air",
            "gap method",
            "air change method",
            "pressure difference between rooms",
            "leakage air of clean rooms",
            "洁净室压差",
            "压差风量",
            "缝隙法",
            "换气次数法",
            "正压风量",
            "静压差",
        ),
        inputs=(
            Param(
                "pressure",
                "Pressure of the room above its neighbour.",
                unit="Pa",
                symbol="Δp",
                hard_min=1.0,
                hard_max=100.0,
            ),
            Param(
                "neighbour",
                "Room next to it: another class of cleanliness, a room that is not clean, or outdoors.",
                kind="choice",
                choices=("other_class", "not_clean", "outdoors"),
                default="not_clean",
                default_reason="usual case",
            ),
            Param(
                "gaps",
                "Gaps of doors, windows, hatches and panels.",
                kind="table",
                min_rows=1,
                max_rows=30,
                required=False,
                fields=(
                    Param("length", "Length of the gaps of this kind.", unit="m", symbol="L_i", hard_min=0.0),
                    Param(
                        "leakage",
                        "Leakage per metre of gap at this pressure.",
                        unit="m**3/(h*m)",
                        symbol="q_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "safety",
                "Safety factor of the gap method.",
                symbol="a",
                hard_min=1.0,
                hard_max=2.0,
                soft_min=1.1,
                soft_max=1.2,
                range_reason="GB 50073-2013 gives 1.1 to 1.2",
                default=1.2,
                default_reason="upper value of GB 50073-2013",
            ),
            Param(
                "room_volume",
                "Volume of the room, for the method of air changes.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "air_changes",
                "Air changes for the pressure.",
                unit="1/h",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "exhaust",
                "Exhaust air of the room.",
                unit="m**3/h",
                symbol="V_e",
                hard_min=0.0,
                default=0.0,
                default_reason="no exhaust",
            ),
        ),
        outputs=(
            Output("pressure_flow", "Air flow that keeps the pressure.", "m**3/h", "Q"),
            Output("fresh_flow", "Fresh air for pressure and exhaust.", "m**3/h", "V_f"),
            Output("gap_flow", "Air flow by the gap method.", "m**3/h", "Q_g"),
            Output("change_flow", "Air flow by air changes.", "m**3/h", "Q_n"),
            Output("least_pressure", "Least pressure of the code.", "Pa", "Δp_r"),
            Output("equivalent_changes", "Air changes that belong to the air flow.", "1/h", "n_e"),
        ),
        formulas=(
            "Q_g = a·Σ q_i·L_i",
            "Q_n = n·V",
            "Q = Q_g, or Q_n if there are no gaps",
            "V_f = Q + V_e",
            "Δp_r = 5 Pa (other class, not clean), 10 Pa (outdoors)",
            "n_e = Q/V",
        ),
        assumptions=(
            "The leakage per metre belongs to this pressure.",
            "All air for the pressure leaves through the gaps and is made up by fresh air.",
        ),
        limitations=(
            "The code prefers the gap method. Its table of leakage by kind of door and window is not given here.",
            "Usual air changes are 1 to 2 per hour at 5 Pa and 2 to 4 per hour at 10 Pa.",
            "Above 50 Pa doors are hard to open or whistle.",
            "The fresh air must also be enough for the persons: 40 m³/h each. See mechanical/N-3302.",
            "Rooms with dangerous substances are kept below the pressure of their neighbours.",
        ),
        sources=(GB_50073,),
        related=(
            "mechanical/N-3301",
            "mechanical/N-3302",
        ),
        formula=_formula,
    )
)
