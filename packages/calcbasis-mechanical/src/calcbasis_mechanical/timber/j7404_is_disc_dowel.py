"""mechanical/J-7404 — wooden disc dowel in a timber joint (SP 33)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import is883, sp33

CALC_ID = "mechanical/J-7404"


def _formula(v, ctx):
    wide, thick = v["disc_diameter"], v["disc_thickness"]
    pressure = v["disc_strength"] if v["member_strength"] is None else min(v["disc_strength"], v["member_strength"])
    shear = math.pi * wide**2 / 4.0 * v["shear_strength"] / 1000.0
    bearing = thick / 2.0 * wide * pressure / 1000.0
    counted = min(v["discs"], 3) + max(v["discs"] - 3, 0) / 3.0
    capacity = v["faces"] * counted * min(shear, bearing)
    if v["force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The force is above the permissible load of the discs.")
    return {
        "disc_load": min(shear, bearing),
        "utilization": v["force"] / capacity,
        "capacity": capacity,
        "shear_load": shear,
        "bearing_load": bearing,
        "balanced_thickness": math.pi * wide * v["shear_strength"] / (2.0 * pressure),
        "counted_discs": counted,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wooden disc dowel in a timber joint (SP 33)",
        version="1.0.0",
        summary="Permissible load of round hardwood discs set half in each member, from shear of the disc and pressure on its rim, and the thickness that balances both.",
        keywords=(
            "disc dowel",
            "wooden connector",
            "shear connector",
            "hardwood disc",
            "圆盘销",
            "木键",
            "木圆盘连接件",
            "SP 33",
            "timber",
            "India",
            "Indian standard",
            "木结构",
            "印度规范",
        ),
        inputs=(
            Param(
                "disc_diameter",
                "Diameter of the disc at mid-thickness.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "disc_thickness", "Thickness of the disc.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "shear_strength",
                "Permissible shear along the grain of the disc.",
                unit="MPa",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "disc_strength",
                "Permissible compression along the grain of the disc.",
                unit="MPa",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "member_strength",
                "Permissible compression of the members at the angle of the force, if it is below that of the disc.",
                unit="MPa",
                symbol="c_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "faces",
                "Contact faces: 2 for a member between two others.",
                symbol="n_s",
                required=False,
                default=2.0,
                default_reason="a member between two others",
                hard_min=1.0,
                hard_max=10.0,
                whole=True,
            ),
            Param(
                "discs",
                "Discs on each contact face.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one disc on each face",
                hard_min=1.0,
                hard_max=20.0,
                whole=True,
            ),
            Param(
                "force",
                "Force at the joint. Brings the utilization.",
                unit="kN",
                symbol="F",
                required=False,
                default=0.0,
                default_reason="only the strength is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("disc_load", "Permissible load of one disc.", "kN", "P_1"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("capacity", "Permissible load of the joint.", "kN", "P"),
            Output("shear_load", "Load of one disc from shear.", "kN", "P_s"),
            Output("bearing_load", "Load of one disc from pressure on its rim.", "kN", "P_c"),
            Output("balanced_thickness", "Thickness at which both are equal.", "mm", "t_b"),
            Output("counted_discs", "Discs that count on each face.", "1", "n_e"),
        ),
        formulas=(
            "P_s = π·d²·s/4",
            "P_c = t·c·d/2",
            "P_1 = min(P_s, P_c)",
            "t_b = π·d·s/(2·c)",
            "n_e = n up to 3, a third for each more",
            "P = n_s·n_e·P_1",
        ),
        assumptions=(
            "The grain of the disc runs with the force.",
            "The disc fits tightly, half in each member, and a bolt holds the members together. The bolt adds no strength.",
            "More than three discs on a face count as SP 33 says for metal connectors: a third of the load for each further one.",
        ),
        limitations=(
            "A code of permissible stresses: forces are working values, without load factors.",
            "SP 33 has no end or edge distances for discs. Check shear in the member between the disc and its end, and the net section.",
            "SP 33 notes no Indian standard for metal rings; for split rings see mechanical/J-7505.",
        ),
        sources=(
            sp33("6.3.4.2, 6.3.4.3, Appendix K, example 9", "Wooden disc dowels, and the rule for several connectors."),
            is883("6", "Permissible stresses."),
        ),
        related=(
            "mechanical/J-7403",
            "mechanical/J-7505",
            "mechanical/J-5201",
            "mechanical/J-5303",
        ),
        formula=_formula,
    )
)
