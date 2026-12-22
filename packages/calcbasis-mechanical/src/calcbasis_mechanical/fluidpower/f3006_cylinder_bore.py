"""mechanical/F-3006 — bore and rod diameter of a hydraulic cylinder for a load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS, NPTEL, efficiency, pressure
from ._oil import positive

CALC_ID = "mechanical/F-3006"

NPTEL_CIRCUITS = Source(
    title="NPTEL lecture notes on hydraulics and pneumatics (course 112106175), Module 3, Lecture 26 (hydraulic circuits)",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Examples 1.20 (counterbalance valve) and 1.21 (meter-in circuit)",
    url=NPTEL + "Module%203/Lecture%2026.pdf",
    note="Read for the worked numbers; the relations are restated in our own words.",
)


def _formula(v, ctx):
    phi, back = v["area_ratio"], v["back_pressure"]
    p, extend = v["working_pressure"], v["direction"] == "extend"
    net = p - back / phi if extend else p - back * phi
    if net <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the back pressure ({back:g} bar) balances the working pressure ({p:g} bar) at the area ratio "
            f"{phi:g}; no bore moves the load. No result is returned.",
            hint="On the rod side the back pressure counts with the area ratio when the cylinder retracts.",
        )
    force = 100.0 * v["load"] / v["cylinder_efficiency"]
    driven = force / net
    piston = driven if extend else driven * phi
    out = {
        "bore": math.sqrt(400.0 * piston / math.pi),
        "piston_area": piston,
    }
    out["rod"] = out["bore"] * math.sqrt(1.0 - 1.0 / phi)
    chosen = v["chosen_bore"]
    if chosen is not None:
        a1 = math.pi * chosen**2 / 400.0
        needed = force / a1 + back / phi if extend else force * phi / a1 + back * phi
        out["pressure_with_chosen_bore"] = needed
        if chosen < out["bore"] * (1.0 - 1e-9):
            ctx.warn(
                "bore_too_small",
                f"The chosen bore needs {needed:.4g} bar for the load, more than the {p:.4g} bar given.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic cylinder bore for a load and pressure",
        version="1.0.0",
        summary=(
            "Smallest bore of a single-rod hydraulic cylinder that moves a load at a given pressure, pushing or "
            "pulling, with back pressure and friction, and the rod diameter that belongs to the area ratio. With the "
            "next larger standard bore it returns the pressure really needed."
        ),
        keywords=(
            "cylinder bore",
            "cylinder sizing",
            "bore size",
            "cylinder selection",
            "rod diameter",
            "area ratio",
            "press cylinder",
            "液压缸缸径",
            "缸径选择",
            "油缸选型",
            "缸径计算",
            "活塞杆直径",
        ),
        inputs=(
            positive("load", "Force the cylinder has to give: weight, friction and process force.", "kN", "F"),
            pressure("working_pressure", "Gauge pressure available on the driving side.", "p"),
            Param(
                "area_ratio",
                "Piston area over annulus area of the cylinder series, usually 1.25 to 2 (2 for equal speeds in a "
                "regenerative circuit).",
                symbol="φ",
                hard_min=1.0,
                hard_min_exclusive=True,
                soft_min=1.05,
                soft_max=5.0,
                range_reason="cylinder series are built with ratios of about 1.25 to 2.5",
            ),
            Param(
                "direction",
                "extend: the pressure acts on the piston side; retract: on the rod side.",
                kind="choice",
                choices=("extend", "retract"),
                required=False,
                default="extend",
                default_reason="a cylinder that pushes the load",
            ),
            pressure(
                "back_pressure",
                "Gauge pressure on the outlet side.",
                "p_b",
                required=False,
                default=0.0,
                default_reason="outlet side open to the tank",
            ),
            efficiency(
                "cylinder_efficiency",
                "Hydromechanical efficiency of the cylinder.",
                "η",
                required=False,
                default=1.0,
                default_reason="theoretical force without seal friction; the NPTEL notes use 0.9 for a moving cylinder",
            ),
            positive(
                "chosen_bore",
                "Bore taken from the catalogue, to get the pressure it needs.",
                "mm",
                "D_c",
                required=False,
            ),
        ),
        outputs=(
            Output("bore", "Smallest bore.", "mm", "D"),
            Output("rod", "Rod diameter that gives the area ratio with that bore.", "mm", "d"),
            Output("pressure_with_chosen_bore", "Pressure the load needs with the chosen bore.", "bar", "p_c"),
            Output("piston_area", "Piston area of the smallest bore.", "cm**2", "A_1", intermediate=True),
        ),
        formulas=(
            "A_1 = F/(η·(p − p_b/φ)) extending",
            "A_1 = φ·F/(η·(p − φ·p_b)) retracting",
            "D = √(4·A_1/π)",
            "d = D·√(1 − 1/φ)",
            "p_c: the same relations solved for p with the area of D_c",
        ),
        assumptions=("The chosen cylinder has the same area ratio.",),
        limitations=(
            "The pressure is the one at the cylinder: take off the losses of valves and lines first.",
            "Buckling of the rod can call for a thicker rod: check it with mechanical/F-3202.",
            "The standard sizes are not listed; take the next larger bore of the maker.",
        ),
        sources=(NPTEL_CIRCUITS, MECHANICS),
        related=("mechanical/F-3002", "mechanical/F-3001", "mechanical/F-3202"),
        formula=_formula,
    )
)
