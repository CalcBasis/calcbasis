"""mechanical/J-1109 — permissible tension and shear of masonry (IS 1905)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_MORTAR, IS_SCOPE, IS_UNIT_STRENGTH, is1905, is_tension, nbc_masonry

CALC_ID = "mechanical/J-1109"


def _formula(v, ctx):
    mortar, strong = v["mortar"], v["mortar"] in ("H1", "H2", "M1")
    across = along = shear = 0.0
    if v["wall_use"] != "water_or_earth":
        across = is_tension(mortar, v["wall_use"] == "boundary")
        if across > 0.0:
            if v["unit_strength"] >= (10.0 if strong else 7.5):
                along = 0.14 if strong else 0.10
            else:
                ctx.warn(
                    "weak_units",
                    "No tension along the bed joints: the code asks for units of 10 MPa with M1 mortar or better, and "
                    "of 7.5 MPa with M2.",
                )
    if strong:
        shear = min(0.1 + v["dead_load_stress"] / 6.0, 0.5)
    else:
        ctx.warn("no_shear_value", "The code gives a shear stress only for mortar M1 or better, so it is set to 0.")
    return {"tension_across": across, "tension_along": along, "shear_stress": shear}


register(
    Calculation(
        id=CALC_ID,
        name="Permissible tension and shear of masonry (IS 1905)",
        version="1.0.0",
        summary="Permissible flexural tension of unreinforced masonry across and along the bed joints, and permissible shear stress under dead load.",
        keywords=(
            "permissible tensile stress",
            "permissible shear stress",
            "flexural tension",
            "bed joint",
            "boundary wall",
            "容许拉应力",
            "容许剪应力",
            "IS 1905",
            "Indian Standard",
            "印度标准砌体",
        ),
        inputs=(
            IS_MORTAR,
            IS_UNIT_STRENGTH,
            Param(
                "dead_load_stress", "Compressive stress from dead load alone.", unit="MPa", symbol="f_d", hard_min=0.0
            ),
            Param(
                "wall_use",
                "general; boundary: compound or boundary wall, where the designer may allow more; water_or_earth: wall that holds back water or earth.",
                kind="choice",
                choices=("general", "boundary", "water_or_earth"),
                required=False,
                default="general",
                default_reason="an ordinary wall",
            ),
        ),
        outputs=(
            Output("tension_across", "Permissible tension across the bed joints (wall spans upright).", "MPa", "f_t1"),
            Output("tension_along", "Permissible tension along the bed joints (wall spans sideways).", "MPa", "f_t2"),
            Output("shear_stress", "Permissible shear stress on the bed joints.", "MPa", "f_s"),
        ),
        formulas=(
            "f_s = 0.1 + f_d/6 ≤ 0.5 MPa (M1 or better)",
            "M1 or better: f_t1 = 0.07 MPa, f_t2 = 0.14 MPa (units of 10 MPa or more)",
            "M2: f_t1 = 0.05 MPa, f_t2 = 0.10 MPa (units of 7.5 MPa or more)",
            "boundary walls: f_t1 = 0.10 MPa (M1), 0.07 MPa (M2)",
        ),
        assumptions=(
            "H1 and H2 count as better than M1.",
            "A stress of 0 means that the code allows none.",
        ),
        limitations=(
            IS_SCOPE,
            "The tension holds only for bending from loads across the wall, as in panels, partitions and free-standing walls.",
            "Leave out the cracked part of a section when you work out the shear stress.",
            "A retaining wall that holds dry material may be designed with tension, if the designer decides so; that is not covered.",
        ),
        sources=(
            is1905("5.4.2, 5.4.3", "Permissible tension with its notes, and shear."),
            nbc_masonry("5.4.2, 5.4.3", "Second print of the same clauses."),
        ),
        related=(
            "mechanical/J-2503",
            "mechanical/J-1108",
            "mechanical/J-1103",
            "mechanical/J-1104",
        ),
        formula=_formula,
    )
)
