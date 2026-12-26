"""mechanical/Y-7007 — choke area and gating ratio."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, HYDRAULICS, NPTEL_CAST, scope_error

CALC_ID = "mechanical/Y-7007"


def _formula(v, ctx):
    head, tall, above = v["sprue_head"], v["casting_height"], v["height_above_gate"]
    if above > tall * (1.0 + 1e-12):
        raise scope_error(CALC_ID, "more height over the gate than the casting has.", "Check height_above_gate.")
    if above > head:
        raise scope_error(CALC_ID, "the casting is higher than the metal in the basin.", "Raise the basin.")
    # filling time of a casting with even section, relative to a constant head
    root = (1.0 - above / tall) / math.sqrt(head) + 2.0 * (math.sqrt(head) - math.sqrt(head - above)) / tall
    effective = root**-2
    flow = v["poured_mass"] / v["metal_density"] / v["pouring_time"]
    choke = 1e6 * flow / (v["discharge_factor"] * math.sqrt(2.0 * GRAVITY * effective / 1000.0))
    parts = [v["sprue_ratio"], v["runner_ratio"], v["gate_ratio"]]
    sprue, runner, gate = (choke * part / min(parts) for part in parts)
    if above > 0.9 * head:
        ctx.warn("little_head", "Little head is left at the end; the casting may not fill at the top.")
    return {
        "choke_area": choke,
        "effective_head": effective,
        "sprue_area": sprue,
        "runner_area": runner,
        "gate_area": gate,
        "one_gate": gate / v["gates"],
        "gate_speed": 1e6 * flow / gate,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Choke area and gating ratio",
        version="1.0.0",
        summary="Smallest area of the gating system from pouring time and effective head for top, parting line and bottom gates, and the areas of sprue, runner and gates from the gating ratio.",
        keywords=(
            "choke area",
            "gating ratio",
            "effective head",
            "ingate",
            "runner area",
            "阻流截面",
            "浇口比",
            "内浇道",
            "横浇道",
            "有效压头",
        ),
        inputs=(
            Param(
                "poured_mass",
                "Mass that passes the choke.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("pouring_time", "Time to fill.", unit="s", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "metal_density",
                "Density of the liquid metal.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sprue_head",
                "Height from the level in the basin to the gate.",
                unit="mm",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "casting_height",
                "Height of the casting.",
                unit="mm",
                symbol="c_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height_above_gate",
                "Height of the casting over the gate: 0 for a top gate, all of it for a bottom gate.",
                unit="mm",
                symbol="p",
                hard_min=0.0,
            ),
            Param(
                "discharge_factor",
                "Real speed over speed without losses.",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "sprue_ratio",
                "Part of the sprue in the gating ratio.",
                symbol="r_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("runner_ratio", "Part of the runners.", symbol="r_r", hard_min=0.0, hard_min_exclusive=True),
            Param("gate_ratio", "Part of the gates.", symbol="r_g", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "gates",
                "Number of gates.",
                symbol="n",
                required=False,
                default=1,
                default_reason="one gate",
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("choke_area", "Smallest area.", "mm**2", "A_c"),
            Output("effective_head", "Constant head that fills in the same time.", "mm", "H_e"),
            Output("sprue_area", "Area at the foot of the sprue.", "mm**2", "A_s"),
            Output("runner_area", "Area of all runners.", "mm**2", "A_r"),
            Output("gate_area", "Area of all gates.", "mm**2", "A_g"),
            Output("one_gate", "Area of one gate.", "mm**2", "A_1"),
            Output("gate_speed", "Mean speed in the gates.", "m/s", "v_g"),
        ),
        formulas=(
            "1/√H_e = (1 − p/c_h)/√H + 2·(√H − √(H − p))/c_h",
            "A_c = m/(ρ·t·c·√(2·g·H_e))",
            "A_i = A_c·r_i/min(r_s, r_r, r_g)",
        ),
        assumptions=(
            "The casting has the same horizontal section over its height.",
            "The basin is kept full; the metal over the gate acts as counter-pressure.",
        ),
        limitations=(
            "The often printed formula H − p²/(2·c_h) is an approximation of the head used here; it gives a little more.",
            "Pouring time, loss factor and gating ratio come from experience with metal and wall thickness.",
            "Filters add a loss that must be put into the discharge factor.",
        ),
        sources=(
            HYDRAULICS,
            NPTEL_CAST,
        ),
        related=(
            "mechanical/Y-7006",
            "mechanical/Y-7012",
        ),
        formula=_formula,
    )
)
