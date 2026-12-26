"""mechanical/J-7208 — screws in timber: withdrawal, pull-through and combined load (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, GAMMA_JOINT, K_MOD, RHO_K, en1995, missing, scope_error

CALC_ID = "mechanical/J-7208"


def _formula(v, ctx):
    diameter, length = v["diameter"], v["thread_length"]
    if length < 6.0 * diameter * (1.0 - 1e-9):
        raise scope_error(CALC_ID, "the thread must reach at least 6 diameters into the timber.", "Use a longer screw.")
    count = v["screws"] ** 0.9
    turn = math.radians(v["angle"])
    slope = 1.2 * math.cos(turn) ** 2 + math.sin(turn) ** 2
    denser = (v["density"] / v["reference_density"]) ** 0.8
    if v["withdrawal_strength"] is None:
        if not (6.0 <= diameter <= 12.0 and 0.6 <= v["root_diameter"] / diameter <= 0.75):
            raise scope_error(
                CALC_ID,
                "equation 8.39 is for screws of 6 to 12 mm with a root of 0.6 to 0.75 diameters.",
                "Give withdrawal_strength from the maker of the screw.",
            )
        strength = 0.52 * diameter**-0.5 * length**-0.1 * v["density"] ** 0.8
        pull = strength * min(diameter / 8.0, 1.0)
    else:
        strength = pull = v["withdrawal_strength"] * denser
    pull = count * pull * diameter * length / slope / 1000.0
    timber = v["modification_factor"] / v["material_factor"]
    limits = [timber * pull]
    if v["head_diameter"] is not None:
        if v["head_strength"] is None:
            raise missing(CALC_ID, "the head needs head_strength.", "Take it from the maker of the screw.")
        limits.append(timber * count * v["head_strength"] * v["head_diameter"] ** 2 * denser / 1000.0)
    if v["tension_capacity"] is not None:
        limits.append(count * v["tension_capacity"] / v["steel_factor"])
    design, lateral = min(limits), 0.0
    if v["lateral_force"] > 0.0:
        if v["lateral_capacity"] is None:
            raise missing(CALC_ID, "a shear force needs lateral_capacity.", "Take it from mechanical/J-7201 or J-7202.")
        lateral = v["lateral_force"] / v["lateral_capacity"]
    use = (v["axial_force"] / design) ** 2 + lateral**2
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The screws are not strong enough.")
    return {
        "design_capacity": design,
        "withdrawal": pull,
        "effective_number": count,
        "strength_used": strength,
        "shear_diameter": 1.1 * v["root_diameter"],
        "utilization": use,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Screws in timber: withdrawal, pull-through and combined load (Eurocode 5)",
        version="1.0.0",
        summary="Axial capacity of a group of wood screws from withdrawal, head pull-through and steel tension, the effective diameter for shear, and pull with shear.",
        keywords=(
            "screw",
            "withdrawal",
            "pull-through",
            "tensile capacity",
            "effective diameter",
            "combined load",
            "木螺钉",
            "抗拔",
            "拉穿",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "diameter",
                "Outer diameter of the thread.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "root_diameter",
                "Inner diameter of the thread.",
                unit="mm",
                symbol="d_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thread_length",
                "Length of the thread in the member at the point.",
                unit="mm",
                symbol="l_ef",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            RHO_K,
            Param(
                "angle",
                "Angle between the axis of the screw and the grain.",
                unit="deg",
                symbol="α",
                hard_min=30.0,
                hard_max=90.0,
                required=False,
                default=90.0,
                default_reason="screws at right angles to the grain",
            ),
            Param(
                "screws",
                "Screws that act together.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one screw",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "withdrawal_strength",
                "Withdrawal parameter of the product, for its density. Without it equation 8.39 is used.",
                unit="MPa",
                symbol="f_ax",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reference_density",
                "Density that belongs to the product values.",
                unit="kg/m**3",
                symbol="ρ_a",
                required=False,
                default=350.0,
                default_reason="usual reference",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head_diameter",
                "Diameter of the head. Leave out if a steel plate holds it.",
                unit="mm",
                symbol="d_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head_strength",
                "Pull-through parameter of the product. Needed with head_diameter.",
                unit="MPa",
                symbol="f_head",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tension_capacity",
                "Characteristic tensile capacity of one screw, from its maker.",
                unit="kN",
                symbol="f_tens",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            K_MOD,
            GAMMA_JOINT,
            Param(
                "steel_factor",
                "Partial factor for the steel of the screw.",
                symbol="γ_M2",
                required=False,
                default=1.25,
                default_reason="usual value of EN 1993 for tension",
                hard_min=1.0,
            ),
            Param(
                "axial_force",
                "Design pull on the group.",
                unit="kN",
                symbol="F_ax,E",
                required=False,
                default=0.0,
                default_reason="no pull",
                hard_min=0.0,
            ),
            Param(
                "lateral_force",
                "Design shear force on the group.",
                unit="kN",
                symbol="F_v,E",
                required=False,
                default=0.0,
                default_reason="no shear",
                hard_min=0.0,
            ),
            Param(
                "lateral_capacity",
                "Design shear capacity of the group. Needed with a shear force.",
                unit="kN",
                symbol="F_v,d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("design_capacity", "Design axial capacity of the group.", "kN", "F_ax,d"),
            Output("withdrawal", "Characteristic withdrawal capacity of the group.", "kN", "F_ax,k"),
            Output("effective_number", "Effective number of screws.", "1", "n_ef"),
            Output("strength_used", "Withdrawal strength at right angles to the grain.", "MPa", "f"),
            Output(
                "shear_diameter", "Effective diameter for shear if the thread reaches the shear plane.", "mm", "d_ef"
            ),
            Output("utilization", "Utilization for pull and shear together.", "1", "U"),
        ),
        formulas=(
            "f = 0.52·d^-0.5·l_ef^-0.1·ρ_k^0.8, k_d = min(d/8, 1)",
            "F_ax,k = n_ef·f·d·l_ef·k_d/(1.2·cos²α + sin²α), n_ef = n^0.9",
            "product: F_ax,k = n_ef·f_ax·d·l_ef/(1.2·cos²α + sin²α)·(ρ_k/ρ_a)^0.8",
            "head: n_ef·f_head·d_h²·(ρ_k/ρ_a)^0.8, steel: n_ef·f_tens",
            "(F_ax,E/F_ax,d)² + (F_v,E/F_v,d)² ≤ 1, d_ef = 1.1·d_1",
        ),
        assumptions=("Every screw takes the same share of the force along its axis.",),
        limitations=(
            EC5_SCOPE,
            "Without head_diameter the head counts as held by steel; without tension_capacity the steel is not checked.",
            "Screws in compression can buckle; that is not covered.",
            "A smooth shank that reaches at least 4 diameters into the member at the point may count with its own diameter in shear.",
            "The timber must be at least 12 diameters thick.",
        ),
        sources=(en1995("8.7.1, 8.7.2, 8.7.3", "Equations 8.38 to 8.41 and 8.28."),),
        related=(
            "mechanical/J-7201",
            "mechanical/J-7202",
            "mechanical/J-7204",
            "mechanical/J-7212",
        ),
        formula=_formula,
    )
)
