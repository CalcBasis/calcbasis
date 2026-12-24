"""mechanical/C-9511 — Lowering the ground water for a pit: inflow and number of wells (JGJ 120)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj120, positive

CALC_ID = "mechanical/C-9511"
SCOPE = "Follows JGJ 120-2012, Annex E, for even ground. Pumping tests on site must confirm permeability and reach."
PARTIAL = ("free_partial", "confined_partial")


def _formula(v, ctx):
    kind, k, thick = v["aquifer"], v["permeability"], v["aquifer_thickness"]
    low, confined = v["drawdown"], v["aquifer"] != "free_full" and v["aquifer"] != "free_partial"
    head, screen = v["initial_head"], v["screen_length"]
    if (kind == "confined_to_free") != (head is not None):
        raise CalcError(
            "missing_input" if head is None else "invalid_value",
            f"{CALC_ID}: initial_head belongs to confined_to_free.",
            hint="It is the height of the water level above the bottom of the aquifer before pumping.",
        )
    if screen is None and (kind in PARTIAL or v["well_yield"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: screen_length is missing.",
            hint="Partial wells need it, and the yield of a well too unless well_yield is given.",
        )
    if screen is not None and screen > thick * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the screen is longer than the aquifer is thick.",
            hint="Count only the length inside the aquifer.",
        )
    start = head if head is not None else thick
    left = start - low
    if not confined or kind == "confined_to_free":
        if left < 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the wells would have to lower the water below the bottom of the aquifer.",
                hint="Use a cut-off wall or drains.",
            )
    if kind == "confined_to_free" and (head <= thick or left > thick * (1.0 + 1e-9)):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the water does not fall from above the aquifer into it.",
            hint="Use confined_full when the level stays above the aquifer, and free_full when it starts inside.",
        )
    r0 = math.sqrt(v["pit_area"] / math.pi)
    reach = v["influence_radius"]
    in_well = v["well_drawdown"] if v["well_drawdown"] is not None else low
    if in_well < low * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the level in the wells must be at least as low as in the pit.",
            hint="Compare well_drawdown with drawdown.",
        )
    if reach is None:
        counted = max(in_well, 10.0)
        reach = 10.0 * counted * math.sqrt(k) if confined else 2.0 * counted * math.sqrt(k * thick)
    way = math.log(1.0 + reach / r0)
    if kind == "free_full":
        inflow = math.pi * k * (2.0 * thick - low) * low / way
    elif kind == "free_partial":
        mean = (thick + left) / 2.0
        if screen > mean:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the screen is longer than the mean height of the water of {mean:.4g} m.",
                hint="Such a well counts as a full well: use free_full.",
            )
        inflow = math.pi * k * (thick**2 - left**2) / (way + (mean - screen) / screen * math.log(1.0 + 0.2 * mean / r0))
    elif kind == "confined_full":
        inflow = 2.0 * math.pi * k * thick * low / way
    elif kind == "confined_partial":
        inflow = 2.0 * math.pi * k * thick * low / (way + (thick - screen) / screen * math.log(1.0 + 0.2 * thick / r0))
    else:
        inflow = math.pi * k * ((2.0 * head - thick) * thick - left**2) / way
    result = {"inflow": inflow, "influence_radius_used": reach, "equivalent_radius": r0}
    each = v["well_yield"]
    if each is None:
        if v["screen_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the yield of a well needs screen_diameter.",
                hint="Or give well_yield from a pumping test.",
            )
        each = 120.0 * math.pi * v["screen_diameter"] / 2000.0 * screen * k ** (1.0 / 3.0)
    needed = max(math.ceil(1.1 * inflow / each - 1e-9), 1)
    count = v["well_count"] if v["well_count"] is not None else needed
    flow = 1.1 * inflow / count
    result |= {
        "well_yield_used": each,
        "wells_needed": float(needed),
        "flow_per_well": flow,
        "utilization": 100.0 * flow / each,
    }
    if count < needed:
        ctx.warn("too_few_wells", f"The inflow needs {needed} wells.")
    if v["well_line_length"] is not None:
        result["well_spacing"] = v["well_line_length"] / count
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Lowering the ground water for a pit: inflow and number of wells (JGJ 120)",
        version="1.0.0",
        summary="Inflow of ground water to a pit that is treated as one large well, for a free or a confined aquifer and for full or partial wells, the reach of the lowering, and the number of tube wells, to JGJ 120-2012, 7.3 and Annex E.",
        keywords=(
            "dewatering",
            "ground water lowering",
            "well",
            "inflow",
            "excavation",
            "pumping",
            "aquifer",
            "permeability",
            "radius of influence",
            "降水",
            "基坑降水",
            "涌水量",
            "大井法",
            "降水井",
            "影响半径",
            "渗透系数",
            "单井出水能力",
            "承压水",
            "潜水",
            "JGJ 120",
        ),
        inputs=(
            Param(
                "aquifer",
                "free_full: free water level, wells down to the tight layer. free_partial: wells that end above it. confined_full, confined_partial: water under pressure whose level stays above the aquifer. confined_to_free: water under pressure whose level falls into the aquifer.",
                kind="choice",
                choices=("free_full", "free_partial", "confined_full", "confined_partial", "confined_to_free"),
            ),
            positive("permeability", "Permeability of the aquifer.", "m/day", "k"),
            positive(
                "aquifer_thickness",
                "Thickness of the aquifer: H from the water level down for free water, M for confined water.",
                "m",
                "H_a",
            ),
            positive(
                "drawdown",
                "Lowering of the water level in the pit. The water must end at least 0.5 m below the bottom of the pit.",
                "m",
                "s_d",
            ),
            positive("pit_area", "Area inside the wells.", "m**2", "A"),
            positive(
                "initial_head",
                "Water level before pumping above the bottom of the aquifer, for confined_to_free.",
                "m",
                "H_0",
                False,
            ),
            positive("screen_length", "Length of the screen inside the aquifer.", "m", "l", False),
            positive("screen_diameter", "Outer diameter of the screen.", "mm", "d_s", False),
            positive(
                "well_drawdown",
                "Lowering in the wells themselves. Without it the lowering in the pit counts for the reach.",
                "m",
                "s_w",
                False,
            ),
            positive(
                "influence_radius",
                "Reach of the lowering from a pumping test. Without it the formula of 7.3.11 counts.",
                "m",
                "R",
                False,
            ),
            positive(
                "well_yield",
                "Largest flow of one well from a pumping test. Without it the formula of 7.3.16 for tube wells counts.",
                "m**3/day",
                "q_w",
                False,
            ),
            Param(
                "well_count",
                "Number of wells that you plan.",
                unit="1",
                symbol="n_w",
                whole=True,
                hard_min=1.0,
                required=False,
            ),
            positive(
                "well_line_length", "Length of the line of wells around the pit, for their spacing.", "m", "u", False
            ),
        ),
        outputs=(
            Output("inflow", "Inflow of ground water to the pit.", "m**3/day", "Q"),
            Output("influence_radius_used", "Reach of the lowering.", "m", "R_u"),
            Output("equivalent_radius", "Radius of a round pit of the same area.", "m", "r_0"),
            Output("well_yield_used", "Largest flow of one well.", "m**3/day", "q_0"),
            Output("wells_needed", "Number of wells that the inflow needs, with 1.1.", "1", "n"),
            Output("flow_per_well", "Design flow of one well, with 1.1.", "m**3/day", "q"),
            Output("utilization", "Design flow over the largest flow of a well.", "percent", "η"),
            Output("well_spacing", "Spacing of the wells.", "m", "a_w"),
        ),
        formulas=(
            "r_0 = √(A/π), W = ln(1 + R_u/r_0)",
            "R_u = 2·s·√(k·H_a), free; R_u = 10·s·√k, confined; s = max(s_w, 10 m)",
            "free_full: Q = π·k·(2·H_a − s_d)·s_d/W",
            "free_partial: Q = π·k·(H_a² − h²)/(W + (h_m − l)/l·ln(1 + 0.2·h_m/r_0)), h = H_a − s_d, h_m = (H_a + h)/2",
            "confined_full: Q = 2·π·k·H_a·s_d/W",
            "confined_partial: Q = 2·π·k·H_a·s_d/(W + (H_a − l)/l·ln(1 + 0.2·H_a/r_0))",
            "confined_to_free: Q = π·k·((2·H_0 − H_a)·H_a − (H_0 − s_d)²)/W",
            "q_0 = 120·π·(d_s/2)·l·∛k",
            "n = 1.1·Q/q_0, rounded up; q = 1.1·Q/n_w, η = q/q_0",
            "a_w = u/n_w",
        ),
        assumptions=(
            "The aquifer is even and level, without a river or a tight wall near by.",
            "The flow has settled to a steady state.",
        ),
        limitations=(
            SCOPE,
            "The level at each point inside the wells needs its own check (7.3.5 to 7.3.10).",
            "Lowering the ground water makes the ground around the pit settle.",
            "The formula for the yield is for tube wells. Vacuum well points give 36 to 60 m³/day (7.3.16).",
            "A long, narrow pit is far from a round well.",
        ),
        sources=(jgj120("7.3.11, 7.3.15, 7.3.16 and Annex E", "Reach, flow of a well and inflow to the pit."),),
        related=(
            "mechanical/C-9512",
            "mechanical/C-2412",
            "mechanical/C-9510",
        ),
        formula=_formula,
    )
)
