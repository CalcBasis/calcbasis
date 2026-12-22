"""mechanical/M-6011 — round belt: cut length, tension and pull it can transmit."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import BELT_MASS, EYTELWEIN, GEOMETRY, check_apart, length, positive, wraps
from ._strength import optional

CALC_ID = "mechanical/M-6011"
CORD = Source(
    title="Elastic round belt stretched around two pulleys",
    license_status="own_derivation",
    note="The belt is cut shorter by its stretch ε and pulls with E_ε·ε·π·d²/4. With fixed centres the sum of the two tensions stays twice that at "
    "rest. Bent around a pulley, its outer fibre is stretched by d over the pitch diameter more than its centre.",
)


def _formula(v, ctx):
    d = v["belt_diameter"]
    drive, driven, centre = v["drive_diameter"], v["driven_diameter"], v["centre_distance"]
    small, large = sorted((drive, driven))
    crossed = v["layout"] == "crossed"
    if crossed and centre <= (small + large) / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pulleys overlap.",
            hint="The centre distance has to be larger than half the sum of the two diameters.",
        )
    check_apart(CALC_ID, small, large, centre)
    path = length(small, large, centre, crossed)
    arc_small, arc_large = wraps(small, large, centre, crossed)
    strain = v["stretch"] / 100.0
    area = math.pi * d**2 / 4.0
    rest = v["tension_modulus"] * strain * area
    friction = v["friction_coefficient"]
    if v["groove_angle"] is not None:
        friction /= math.sin(math.radians(v["groove_angle"]) / 2.0)
    grip = math.exp(friction * min(arc_small, arc_large))
    speed = math.pi * drive * v["drive_speed"] / 60e3
    flung = v["mass_per_length"] * speed**2
    pull = max(0.0, 2.0 * (rest - flung) * (grip - 1.0) / (grip + 1.0))
    out = {
        "cut_length": path / (1.0 + strain),
        "path_length": path,
        "rest_tension": rest,
        "largest_pull": pull,
        "largest_drive_torque": pull * drive / 2e3,
        "largest_power": pull * speed / 1e3,
        "shaft_load": 2.0 * rest * math.sin(arc_small / 2.0),
        "belt_speed": speed,
        "wrap_small": math.degrees(arc_small),
        "bending_strain": 100.0 * d / small,
        "total_strain": v["stretch"] + 100.0 * d / small,
    }
    if v["power"] is not None:
        needed = 1e3 * v["power"] / speed
        out["effective_pull"] = needed
        out["slip_safety"] = pull / needed
        out["tight_side_tension"] = rest + needed / 2.0
        if pull < needed * (1.0 - 1e-9):
            ctx.warn("belt_slips", f"The belt slips: it can pull {pull:.4g} N, less than the {needed:.4g} N needed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Round belt drive",
        version="1.0.0",
        summary="Cut length, tension, largest pull, torque and power and shaft load of an elastic round belt around two pulleys, open or crossed, "
        "from the stretch at which it is fitted.",
        keywords=(
            "round belt",
            "polyurethane round belt",
            "polycord",
            "O-ring belt",
            "round belt cut length",
            "圆带",
            "圆带传动",
            "聚氨酯圆带",
            "圆皮带",
            "圆带下料长度",
        ),
        inputs=(
            positive("belt_diameter", "Diameter of the belt.", "mm", "d"),
            positive("drive_diameter", "Pitch diameter of the driving pulley, to the centre of the belt.", "mm", "D_1"),
            positive("driven_diameter", "Pitch diameter of the driven pulley, to the centre of the belt.", "mm", "D_2"),
            positive("centre_distance", "Distance between the shafts.", "mm", "C"),
            Param(
                "layout",
                "open: both shafts turn the same way. crossed: the belt is crossed and reverses the direction.",
                kind="choice",
                choices=("open", "crossed"),
                default="open",
                default_reason="usual layout",
            ),
            positive("stretch", "Stretch at which the belt is fitted.", "percent", "ε"),
            positive(
                "tension_modulus",
                "Pull over section and stretch at this stretch, after the belt has settled, from the belt maker.",
                "MPa",
                "E_ε",
            ),
            positive("friction_coefficient", "Friction coefficient between belt and pulley.", None, "μ"),
            Param(
                "groove_angle",
                "Included angle of a V-groove in which the belt wedges. Leave out for a round groove.",
                unit="deg",
                symbol="φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=180.0,
            ),
            positive("drive_speed", "Speed of the driving pulley.", "rpm", "n_1"),
            BELT_MASS,
            optional("power", "Power to transmit.", "kW", "P"),
        ),
        outputs=(
            Output("cut_length", "Length of the belt before it is stretched.", "mm", "L_0"),
            Output("rest_tension", "Pull in the belt at rest.", "N", "F_0"),
            Output("largest_pull", "Largest pull at the rim before the belt slips.", "N", "F_max"),
            Output("largest_drive_torque", "The same as torque of the driving pulley.", "N*m", "T_max"),
            Output("largest_power", "The same as power.", "kW", "P_max"),
            Output("slip_safety", "Largest over needed pull.", "1", "S"),
            Output("shaft_load", "Load on each shaft at rest.", "N", "F_s"),
            Output("effective_pull", "Pull needed for the power.", "N", "F_u"),
            Output("tight_side_tension", "Pull on the tight side.", "N", "F_1"),
            Output("belt_speed", "Speed of the belt.", "m/s", "v"),
            Output("path_length", "Length around the pulleys.", "mm", "L"),
            Output("wrap_small", "Arc of contact on the small pulley.", "deg", "β"),
            Output("bending_strain", "Extra stretch of the outer fibre on the small pulley.", "percent", "ε_b"),
            Output("total_strain", "Largest stretch in the belt at rest.", "percent", "ε_t"),
        ),
        formulas=(
            "sin γ = |D_2 − D_1|/(2·C), crossed: (D_1 + D_2)/(2·C)",
            "open: L = 2·C·cos γ + π·(D_1 + D_2)/2 + γ·|D_2 − D_1|, β = π − 2·γ",
            "crossed: L = 2·C·cos γ + (π + 2·γ)·(D_1 + D_2)/2, β = π + 2·γ",
            "L_0 = L/(1 + ε), F_0 = E_ε·ε·π·d²/4, F_s = 2·F_0·sin(β/2)",
            "v = π·D_1·n_1/60, μ' = μ/sin(φ/2) in a V-groove, m = e^(μ'·β)",
            "F_max = 2·(F_0 − q·v²)·(m − 1)/(m + 1), T_max = F_max·D_1/2, P_max = F_max·v",
            "F_u = P/v, S = F_max/F_u, F_1 = F_0 + F_u/2",
            "ε_b = d/min(D_1, D_2), ε_t = ε + ε_b",
        ),
        assumptions=(
            "Fixed centres, so that the sum of the two tensions does not change with the load.",
            "Welded endless belt without a cord; a hook joint is weaker and stiffer.",
        ),
        limitations=(
            "Plastic belts lose tension in the first hours; use the value after settling.",
            "The belt maker gives the smallest pulley and the largest stretch; compare them with the results.",
            "A crossed round belt rubs at the crossing and wears.",
        ),
        sources=(CORD, GEOMETRY, EYTELWEIN),
        related=("mechanical/M-6001", "mechanical/M-6003", "mechanical/M-6005"),
        formula=_formula,
    )
)
