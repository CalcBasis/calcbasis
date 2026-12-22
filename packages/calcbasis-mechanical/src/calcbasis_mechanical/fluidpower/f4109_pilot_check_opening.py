"""mechanical/F-4109 — pilot pressure that opens a pilot-operated check valve under a load."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS, pressure
from ._oil import positive

CALC_ID = "mechanical/F-4109"

BOSCH_CHECK = Source(
    title="Compact hydraulics catalogue: pilot operated check valves",
    publisher="Bosch Rexroth",
    license_status="method_cited",
    url="https://apps.boschrexroth.com/products/compact-hydraulics/CH-Catalog/pdf/Pilot_Operated_Check.pdf",
    note="Read for the pilot ratio (pilot piston area over seat area) and the advice to keep it well above the area "
    "ratio of the cylinder when the rod side is held.",
)
MATHWORKS_CHECK = Source(
    title="Pilot-Operated Check Valve block, reference page (R2021a)",
    publisher="MathWorks",
    license_status="method_cited",
    url="https://www.mathworks.com/help//releases/R2021a/physmod/hydro/ref/pilotoperatedcheckvalve.html",
    note="Read for the balance of forces with the pilot ratio and the cracking pressure (0.3 bar there). The block "
    "leaves out the back pressure behind the pilot piston, which is added here.",
)


def _formula(v, ctx):
    ratio, phi = v["pilot_ratio"], v["area_ratio"]
    held, supply = v["held_side"], v["pilot_supply"]
    if supply == "separate":
        transfer = 0.0
    else:
        transfer = 1.0 / phi if held == "piston_side" else phi
    if ratio <= transfer:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: with the pilot ratio {ratio:g} the valve never opens: the pilot pressure also acts on the "
            f"other side of the piston and raises the locked pressure {transfer:.3g} times as fast. No result is "
            "returned.",
            hint=f"Use a valve with a pilot ratio well above {transfer:.3g}, or a separate pilot supply.",
        )
    back = v["back_pressure"]
    pilot = (v["load_pressure"] + v["cracking_pressure"] + (ratio - 1.0) * back) / (ratio - transfer)
    locked = v["load_pressure"] + transfer * pilot
    available = v["available_pressure"]
    if available is not None and pilot > available:
        ctx.warn(
            "pilot_pressure_not_reached",
            f"The valve needs {pilot:.4g} bar to open, more than the {available:.4g} bar available; the load stays "
            "locked.",
        )
    return {"pilot_pressure": pilot, "locked_pressure": locked, "smallest_pilot_ratio": transfer}


register(
    Calculation(
        id=CALC_ID,
        name="Pilot pressure to open a pilot-operated check valve",
        version="1.0.0",
        summary=(
            "Pilot pressure that opens a pilot-operated check valve holding a loaded cylinder, from the load "
            "pressure, the pilot ratio and the area ratio of the cylinder. It counts the pressure that the pilot "
            "line adds to the locked side through the piston, and the back pressure in the return."
        ),
        keywords=(
            "pilot operated check valve",
            "pilot pressure",
            "pilot ratio",
            "load holding",
            "locked cylinder",
            "double pilot check",
            "opening pressure",
            "液控单向阀",
            "开启压力",
            "控制压力",
            "液压锁",
            "先导比",
            "保持负载",
        ),
        inputs=(
            pressure("load_pressure", "Pressure of the load in the locked side, without pilot pressure.", "p_L"),
            positive(
                "pilot_ratio", "Pilot ratio of the valve: area of the pilot piston over the area of the seat.", "1", "R"
            ),
            Param(
                "area_ratio",
                "Area ratio of the cylinder: piston area over annulus area.",
                symbol="φ",
                hard_min=1.0,
            ),
            Param(
                "held_side",
                "Side of the cylinder that the valve locks: piston_side or rod_side.",
                kind="choice",
                choices=("piston_side", "rod_side"),
            ),
            Param(
                "pilot_supply",
                "other_side: the pilot line is connected to the opposite side of the cylinder, the usual circuit. "
                "separate: the pilot pressure comes from elsewhere and does not press on the piston.",
                kind="choice",
                choices=("other_side", "separate"),
                required=False,
                default="other_side",
                default_reason="usual circuit; also the less favourable one",
            ),
            pressure(
                "back_pressure",
                "Pressure in the return line behind the valve; it also acts on the back of an undrained pilot piston.",
                "p_b",
                required=False,
                default=0.0,
                default_reason="return line without resistance",
            ),
            pressure(
                "cracking_pressure",
                "Cracking pressure of the valve (its spring).",
                "p_c",
                required=False,
                default=0.3,
                default_reason="value of the MathWorks valve model; take it from the data sheet",
            ),
            pressure("available_pressure", "Pilot pressure available, for a check.", "p_av", required=False),
        ),
        outputs=(
            Output("pilot_pressure", "Pilot pressure that starts to open the valve.", "bar", "p_x"),
            Output("locked_pressure", "Pressure in the locked side at that moment.", "bar", "p_2"),
            Output("smallest_pilot_ratio", "Pilot ratio below which the valve never opens.", "1", "ψ"),
        ),
        formulas=(
            "ψ = 1/φ (piston side held), φ (rod side held) or 0 (separate pilot supply)",
            "p_x = (p_L + p_c + (R − 1)·p_b)/(R − ψ)",
            "p_2 = p_L + ψ·p_x",
        ),
        assumptions=(
            "The pilot piston is not drained to the outside, so the back pressure acts on its rear side. With a "
            "drained valve the pilot pressure is lower.",
            "The cylinder does not move and has no friction until the valve opens.",
        ),
        limitations=(
            "This is the pressure at which the valve starts to open; full opening takes more, see the data sheet.",
            "Whether a falling load then runs smoothly or hammers is not checked; a counterbalance valve is made for it.",
        ),
        sources=(MECHANICS, BOSCH_CHECK, MATHWORKS_CHECK),
        related=("mechanical/F-3001", "mechanical/F-4110", "mechanical/F-3002"),
        formula=_formula,
    )
)
