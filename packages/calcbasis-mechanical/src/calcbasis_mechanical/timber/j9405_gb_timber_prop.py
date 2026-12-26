"""mechanical/J-9405 — timber prop under formwork or a slab (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import F_CK, GB_E_K, GB_SCOPE, GB_WOOD, gb50005, gb_column_factor, missing, scope_error

CALC_ID = "mechanical/J-9405"


def _formula(v, ctx):
    size = v["size"]
    if v["shape"] == "round":
        area, slender = math.pi * size**2 / 4.0, 4000.0 * v["free_length"] / size
    else:
        other = v["other_side"] or size
        if other < size:
            raise scope_error(CALC_ID, "other_side is below size.", "Give the smaller side as size.")
        area, slender = size * other, math.sqrt(12.0) * 1000.0 * v["free_length"] / size
    if slender > 150.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the slenderness is above 150.", "Add bracing or use thicker props.")
    load = v["area_load"] * v["spacing_x"] * v["spacing_y"]
    factor = gb_column_factor(CALC_ID, v, slender)
    capacity = factor * v["compressive_strength"] * area / 1000.0
    head = v["head_strength"] * area / 1000.0
    out = {
        "load": load,
        "capacity": capacity,
        "factor": factor,
        "slenderness": slender,
        "head_use": load / head,
        "largest_area": min(capacity, head) / v["area_load"],
    }
    uses = [load / capacity, out["head_use"]]
    if (v["sole_area"] is None) != (v["ground_pressure"] is None):
        raise missing(CALC_ID, "the foot needs both sole_area and ground_pressure.", "Give both or none.")
    if v["sole_area"] is not None:
        out["sole_use"] = load * 1e6 / v["sole_area"] / v["ground_pressure"]
        uses.append(out["sole_use"])
    out["utilization"] = max(uses)
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The prop, its head or its foot is overloaded.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Timber prop under formwork or a slab (GB 50005)",
        version="1.0.0",
        summary="Load on a timber prop from the area that it carries, its buckling between bracings, and the bearing at its head and foot.",
        keywords=(
            "prop",
            "shore",
            "shoring",
            "falsework",
            "formwork support",
            "scaffold post",
            "木支撑",
            "木顶撑",
            "立杆稳定",
            "模板支架",
            "脚手架",
            "timber",
            "木结构",
            "GB 50005",
        ),
        inputs=(
            Param(
                "area_load",
                "Design load for each square metre that the props carry.",
                unit="kPa",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spacing_x",
                "Distance of the props in one direction.",
                unit="m",
                symbol="s_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spacing_y",
                "Distance of the props in the other direction.",
                unit="m",
                symbol="s_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shape",
                "Section of the prop.",
                kind="choice",
                choices=("round", "rectangle"),
                required=False,
                default="round",
                default_reason="usual",
            ),
            Param(
                "size",
                "Diameter at the middle, or the smaller side.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "other_side",
                "Larger side of a rectangle.",
                unit="mm",
                symbol="b_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "free_length",
                "Distance between bracings, or the whole height without bracing.",
                unit="m",
                symbol="l_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength",
                "Design compressive strength, with the factors of the code for short use and the open air.",
                unit="MPa",
                symbol="f_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GB_WOOD,
            GB_E_K,
            F_CK,
            Param(
                "head_strength",
                "Design bearing strength across the grain of the beam on the prop.",
                unit="MPa",
                symbol="f_c90",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sole_area",
                "Area of the plate below the foot.",
                unit="mm**2",
                symbol="A_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ground_pressure",
                "Pressure that the ground or slab may carry.",
                unit="kPa",
                symbol="p_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization, the largest of the checks. Safe up to 1.", "1", "u"),
            Output("load", "Load on a prop.", "kN", "N"),
            Output("capacity", "Load that a prop carries by buckling.", "kN", "N_u"),
            Output("factor", "Stability factor.", "1", "φ"),
            Output("slenderness", "Slenderness. The code allows 150 at most for such members.", "1", "λ"),
            Output("head_use", "Utilization of the bearing at the head.", "1", "u_h"),
            Output("sole_use", "Utilization of the pressure below the foot.", "1", "u_s"),
            Output(
                "largest_area",
                "Largest area that one prop may carry, by buckling and by the bearing at the head.",
                "m**2",
                "A_max",
            ),
        ),
        formulas=(
            "N = q·s_x·s_y ≤ φ·f_c·A",
            "λ = 4·l_0/d (round), √12·l_0/d (rectangle), λ ≤ 150",
            "N/A ≤ f_c90, N/A_s ≤ p_a",
        ),
        assumptions=(
            "The load stands on the axis of the prop, and the bracings hold it in both directions.",
            "The beam presses on the whole end of the prop.",
        ),
        limitations=(
            GB_SCOPE,
            "The limit 150 is that of the code for main compression members of small structures. Rules for formwork and scaffolds of your country may be stricter and ask for bracing, sway loads and a load factor for uneven props.",
            "Props that are spliced or stand on wedges need care. The pressure below the foot uses a load with factors, so compare it with a design value.",
        ),
        sources=(
            gb50005("5.1.2 to 5.1.4, 4.3.17", "Strength and stability of columns, and the limits of slenderness."),
        ),
        related=(
            "mechanical/J-6002",
            "mechanical/J-6003",
            "mechanical/J-6007",
            "mechanical/J-5001",
        ),
        formula=_formula,
    )
)
